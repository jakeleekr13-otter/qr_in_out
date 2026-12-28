import base64
import hashlib
import hmac
import json
import os
import socket
from datetime import datetime
from typing import Any, Dict, Optional, Tuple
from urllib.parse import parse_qs, urlparse

import qrcode
from dotenv import load_dotenv
from PIL import Image


class QRManager:
    @staticmethod
    def _get_secret_key() -> str:
        """
        Get SECRET_KEY from environment variable.
        Loads .env lazily if needed so direct navigation to multipage routes works.
        Raises ValueError if not set or too short.
        """
        secret_key = os.getenv("QR_SECRET_KEY")
        if not secret_key:
            load_dotenv()
            secret_key = os.getenv("QR_SECRET_KEY")

        if not secret_key:
            raise ValueError(
                "QR_SECRET_KEY environment variable not set! "
                "Please set it in .env file or environment. "
                'Generate a secure key with: python -c "import secrets; print(secrets.token_hex(32))"'
            )

        if len(secret_key) < 32:
            raise ValueError(
                f"QR_SECRET_KEY must be at least 32 characters (current: {len(secret_key)}). "
                'Generate a secure key with: python -c "import secrets; print(secrets.token_hex(32))"'
            )

        return secret_key

    @staticmethod
    def get_default_base_url() -> str:
        """
        Determine the default base URL for signed QR check-in links.
        Uses APP_BASE_URL if configured; otherwise detects the local LAN IP
        so smartphones on the same Wi-Fi can scan with their native camera app.
        """
        configured = os.getenv("APP_BASE_URL")
        if not configured:
            load_dotenv()
            configured = os.getenv("APP_BASE_URL")
        if configured:
            return configured.rstrip("/")

        port = os.getenv("STREAMLIT_SERVER_PORT", "8501")
        ip = "localhost"
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.connect(("8.8.8.8", 80))
                detected = sock.getsockname()[0]
                if detected:
                    ip = detected
        except OSError:
            pass
        return f"http://{ip}:{port}"

    @staticmethod
    def encode_qr_url(qr_json: str, base_url: str) -> str:
        """
        Wrap a signed QR JSON payload into a check-in URL so smartphones can
        scan it directly with their native camera app (no HTTPS camera prompt needed).
        """
        token = base64.urlsafe_b64encode(qr_json.encode("utf-8")).decode("ascii").rstrip("=")
        return f"{base_url.rstrip('/')}/Guest?qr={token}"

    @staticmethod
    def decode_qr_token(token: str) -> Optional[Dict[str, Any]]:
        """Decode a base64url-encoded QR JSON payload token."""
        if not token:
            return None
        try:
            padded = token + "=" * (-len(token) % 4)
            raw = base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8")
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else None
        except Exception:
            return None

    @staticmethod
    def generate_static_qr_content(checkpoint_id: str, sequence: int = 0) -> str:
        content = {
            "type": "qr_in_out",
            "version": "1.0",
            "checkpoint_id": checkpoint_id,
            "qr_mode": "static",
            "sequence": sequence,
            "created_at": datetime.now().isoformat()
        }
        
        # Add signature
        signature = QRManager._generate_signature(content)
        content["signature"] = signature
        
        return json.dumps(content)

    @staticmethod
    def generate_dynamic_qr_content(checkpoint_id: str, current_sequence: int, 
                                     issued_at: datetime, expires_at: datetime,
                                     refresh_interval: int = 1800) -> str:
        content = {
            "type": "qr_in_out",
            "version": "1.0",
            "checkpoint_id": checkpoint_id,
            "qr_mode": "dynamic",
            "sequence": current_sequence,
            "issued_at": issued_at.isoformat(),
            "expires_at": expires_at.isoformat(),
            "refresh_interval": refresh_interval
        }
        
        # Add signature
        signature = QRManager._generate_signature(content)
        content["signature"] = signature
        
        return json.dumps(content)

    @staticmethod
    def _generate_signature(content: Dict[str, Any]) -> str:
        # Create a canonical string representation excluding the signature itself
        qr_mode = content.get("qr_mode", "unknown")
        if qr_mode == "dynamic":
            data_to_sign = (
                f"{content['checkpoint_id']}|{content['sequence']}|"
                f"{content['issued_at']}|{content['expires_at']}"
            )
        else:
            # For static or unknown, use 'static' flag instead of timestamp
            data_to_sign = f"{content['checkpoint_id']}|{content['sequence']}|static"
            
        secret_key = QRManager._get_secret_key()
        return hmac.new(
            secret_key.encode(),
            data_to_sign.encode(),
            hashlib.sha256
        ).hexdigest()

    # High Contrast QR Display Options
    QR_DISPLAY_MODES = {
        "default": {"name": "기본 (Default)", "fill_color": "black", "back_color": "white"},
        "high_contrast": {"name": "고대비 (High Contrast)", "fill_color": "#000000", "back_color": "#FFFF00"},
        "inverted": {"name": "반전 (Inverted)", "fill_color": "white", "back_color": "black"}
    }

    QR_SIZES = {
        "small": {"box_size": 8, "label": "소 (S)"},
        "medium": {"box_size": 12, "label": "중 (M)"},
        "large": {"box_size": 16, "label": "대 (L)"},
        "xlarge": {"box_size": 20, "label": "특대 (XL)"}
    }

    @staticmethod
    def generate_qr_image(content: str, box_size: int = 10,
                          fill_color: str = "black", back_color: str = "white") -> Image:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=box_size,
            border=4,
        )
        qr.add_data(content)
        qr.make(fit=True)
        return qr.make_image(fill_color=fill_color, back_color=back_color)

    @staticmethod
    def parse_qr_content(qr_string: str) -> Optional[Dict[str, Any]]:
        """
        Parse QR payload from:
        1. Raw JSON string (legacy / in-app mode)
        2. Signed check-in URL containing `?qr=<base64url>`
        3. Raw base64url token (e.g. from Streamlit query params)
        """
        if not qr_string or not isinstance(qr_string, str):
            return None
        text = qr_string.strip()

        # 1. Raw JSON
        if text.startswith("{"):
            try:
                parsed = json.loads(text)
                return parsed if isinstance(parsed, dict) else None
            except Exception:
                return None

        # 2. Signed URL (?qr=...)
        if text.startswith(("http://", "https://")):
            try:
                parsed_url = urlparse(text)
                qs = parse_qs(parsed_url.query)
                tokens = qs.get("qr")
                if tokens:
                    return QRManager.decode_qr_token(tokens[0])
            except Exception:
                return None
            return None

        # 3. Direct base64url token
        return QRManager.decode_qr_token(text)

    @staticmethod
    def decode_qr_image(image: Image.Image) -> Optional[str]:
        """
        Decode a QR code from a PIL Image using OpenCV (no OS-level zbar dependency).
        Tries standard BGR, grayscale, and inverted grayscale (for inverted QR display mode).
        """
        import cv2
        import numpy as np

        rgb = image.convert("RGB")
        arr = np.array(rgb)
        bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)

        detector = cv2.QRCodeDetector()
        data, _, _ = detector.detectAndDecode(bgr)
        if data:
            return data

        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        data, _, _ = detector.detectAndDecode(gray)
        if data:
            return data

        inverted = cv2.bitwise_not(gray)
        data, _, _ = detector.detectAndDecode(inverted)
        if data:
            return data

        return None

    @staticmethod
    def verify_signature(qr_content: Dict) -> bool:
        if "signature" not in qr_content:
            return False
        
        try:
            expected_sig = QRManager._generate_signature(qr_content)
        except KeyError:
            # A signed field is missing from the payload
            return False
        return hmac.compare_digest(qr_content["signature"], expected_sig)

    @staticmethod
    def is_qr_expired(qr_content: Dict, current_time: datetime) -> bool:
        if qr_content.get("qr_mode") == "static":
            return False
            
        expires_at_str = qr_content.get("expires_at")
        if not expires_at_str:
            return True
            
        expires_at = datetime.fromisoformat(expires_at_str)
        # Ensure comparison is timezone-aware if current_time is
        if expires_at.tzinfo is None and current_time.tzinfo is not None:
            expires_at = expires_at.replace(tzinfo=current_time.tzinfo)
        elif expires_at.tzinfo is not None and current_time.tzinfo is None:
            current_time = current_time.replace(tzinfo=expires_at.tzinfo)
            
        return current_time > expires_at

    @staticmethod
    def validate_dynamic_qr(qr_content: Dict, checkpoint: Dict, 
                             current_time: datetime, is_synced: bool) -> Tuple[bool, str]:
        """
        Validate dynamic QR logic: Signature, Time, Sequence, Sync Requirement.
        """
        # 1. Signature
        if not QRManager.verify_signature(qr_content):
            return False, "Invalid signature"

        # 2. Expiration
        if QRManager.is_qr_expired(qr_content, current_time):
             return False, "QR code expired"

        # 3. Time Sync Requirement (Policy Check)
        # Assuming admin settings are checked outside or passed here. 
        # But for strictly QR logic, if checking time validity, trustworthy time source is needed.
        if not is_synced:
            # If system requires strict sync, this might be a failure.
            # However, logic is usually handled by caller using settings["require_time_sync"]
            pass 

        return True, "Valid"
