import streamlit as st
import time as time_module
from datetime import datetime, timedelta, date
from PIL import Image
import pytz

from core.storage import JSONStorage
from core.models import ActivityLog
from core.qr_manager import QRManager
from core.time_service import TimeService
from core.time_validator import TimeValidator
from core.connection_health import ConnectionHealthCheck
from utils.helpers import get_checkpoint_name

# Initialize storage
storage = JSONStorage()

# Page Config
st.set_page_config(page_title="Guest - QR In/Out", page_icon="👋", layout="wide")

# Custom CSS for Mobile Optimization
st.markdown("""
<style>
    /* Mobile-friendly buttons */
    .stButton > button {
        width: 100%;
        min-height: 50px;
        font-size: 1.1rem;
        border-radius: 8px;
    }

    /* Tabs buttons */
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        font-size: 1rem;
    }

    /* Input fields */
    .stTextInput > div > div > input {
        font-size: 1rem;
        padding: 10px;
    }
    
    /* Camera Input container customization (limited support via CSS) */
    [data-testid="stCameraInput"] {
        border-radius: 12px;
        overflow: hidden;
        border: 2px solid #ddd;
    }
</style>
""", unsafe_allow_html=True)


# --- Helper Functions ---

def verify_guest(name: str, email: str):
    """
    Verify guest credentials case-insensitively.
    Returns None if guest not found or has been deleted.
    """
    name_clean = name.strip().lower()
    email_clean = email.strip().lower()

    guests = storage.get_active_guests()  # Already filters out deleted guests
    for g in guests:
        if g["name"].strip().lower() == name_clean and g["email"].strip().lower() == email_clean:
            # Double-check that guest is not deleted (defensive programming)
            if g.get("deleted_at") is not None:
                return None  # Guest has been deleted
            return g
    return None

def get_last_activity(guest_id: str, checkpoint_id: str):
    """Get the last successful activity for a guest at a checkpoint."""
    logs = storage.load("activity_logs")
    # Filter for this guest and checkpoint, success only
    relevant = [
        l for l in logs 
        if l["guest_id"] == guest_id 
        and l["checkpoint_id"] == checkpoint_id 
        and l["status"] == "success"
    ]
    if not relevant:
        return None
    # Sort by timestamp descending
    relevant.sort(key=lambda x: x["timestamp"], reverse=True)
    return relevant[0]

def validate_qr_scan(qr_data, guest, action, current_time, is_synced):
    """
    Validate scanned QR data against rules.
    Returns: (valid: bool, reason: str)
    """
    # 1. Checkpoint existence
    cp_id = qr_data.get("checkpoint_id")
    checkpoint = storage.get_by_id("checkpoints", cp_id)
    
    if not checkpoint:
        return False, "Checkpoint not found."
    
    if checkpoint.get("deleted_at"):
        return False, "This checkpoint has been removed."
    
    # 2. QR Security & Sequence Validation
    # A. Signature Check (Always required for both static/dynamic)
    if not QRManager.verify_signature(qr_data):
        return False, "Invalid QR Signature (Tampered or Unknown source)."

    # B. Mode-specific checks (Expiration)
    if qr_data.get("qr_mode") == "dynamic":
        is_valid_dynamic, invalid_reason = QRManager.validate_dynamic_qr(
            qr_data, checkpoint, current_time, is_synced
        )
        if not is_valid_dynamic:
            return False, invalid_reason
            
    # C. Sequence Check (Common for both now - prevents reuse of old printouts or old dynamic codes)
    qr_seq = qr_data.get("sequence", 0)
    curr_seq = checkpoint.get("current_qr_sequence", 0)
    if qr_seq < curr_seq:
        return False, f"Expired QR Code (Sequence #{qr_seq} < #{curr_seq}). Please scan a fresh/reissued code."

    # 3. Guest Authorization (Checkpoint allowed lists)
    if guest["id"] not in checkpoint["allowed_guests"]:
        return False, "You are not authorized for this checkpoint."
        
    # 4. Checkpoint Operating Hours
    allowed, msg = TimeValidator.is_within_allowed_hours(current_time, checkpoint["allowed_hours"])
    if not allowed:
        return False, f"Checkpoint closed: {msg} ({checkpoint['allowed_hours']['start_time']}-{checkpoint['allowed_hours']['end_time']})"
        
    # 5. Guest Specific Hours
    if guest.get("allowed_hours"):
        allowed, msg = TimeValidator.is_within_allowed_hours(current_time, guest["allowed_hours"])
        if not allowed:
            return False, f"Outside your allowed hours: {msg}"
             
    # 6. Action Consistency (Check-out requires Check-in)
    if action == "check_out":
        last_act = get_last_activity(guest["id"], cp_id)
        if not last_act or last_act["action"] == "check_out":
            # Just a warning or blocking? Usually blocking logic for consistency.
            # But let's allow it with a warning in reason if we want to be strict, or return False.
            return False, "You have not checked in here (or already checked out)."
            
    return True, "Valid"

# --- Main Logic ---

if "guest_authenticated" not in st.session_state:
    st.session_state.guest_authenticated = False
    st.session_state.current_guest = None

# Capture signed QR token from URL query params (when scanned via phone's native camera)
url_qr_param = st.query_params.get("qr")
if url_qr_param:
    st.session_state.pending_qr_token = url_qr_param

if not st.session_state.guest_authenticated:
    st.title("👋 Guest Login")

    if st.session_state.get("pending_qr_token"):
        st.success("📱 QR code detected! Sign in below to complete your check-in/out.")

    st.info("Please enter your registered Name and Email to identify yourself.")
    
    with st.form("guest_login"):
        col1, col2 = st.columns(2)
        with col1:
            name_input = st.text_input("Name", placeholder="John Doe")
        with col2:
            email_input = st.text_input("Email", placeholder="john@example.com")
            
        submitted = st.form_submit_button("Login", type="primary")
        
        if submitted:
            if not name_input or not email_input:
                st.error("Please fill in both Name and Email.")
            else:
                guest_obj = verify_guest(name_input, email_input)
                if guest_obj:
                    st.session_state.guest_authenticated = True
                    st.session_state.current_guest = guest_obj
                    st.success(f"Welcome, {guest_obj['name']}!")
                    time_module.sleep(1)
                    st.rerun()
                else:
                    st.error("Authentication failed: Guest not found, credentials incorrect, or account has been deactivated.")

else:
    # Authenticated View
    guest = st.session_state.current_guest
    
    # Top Bar
    c1, c2 = st.columns([3, 1])
    with c1:
        st.subheader(f"👋 Hi, {guest['name']}")
        # Connection Status Badge
        ConnectionHealthCheck.render_status_badge()
        settings_data = storage.load_admin_settings()
        current_time_val, is_synced_val = TimeService.get_current_time(guest["timezone"])
        TimeService.show_time_sync_status(is_synced_val, current_time_val)
        
    with c2:
        if st.button("Log out", type="secondary"):
            st.session_state.guest_authenticated = False
            st.session_state.current_guest = None
            st.rerun()

    st.divider()

    # Tabs for Scan / History
    tab_scan, tab_history = st.tabs(["📸 Scan QR", "📊 My History"])

    with tab_scan:
        st.write("### Check In / Check Out")

        # 1. Native Camera / Signed URL Direct Check-In Flow
        pending_token = st.session_state.get("pending_qr_token")
        if pending_token:
            qr_data_obj = QRManager.parse_qr_content(pending_token)
            if qr_data_obj and qr_data_obj.get("type") == "qr_in_out":
                cp_id = qr_data_obj.get("checkpoint_id", "unknown")
                cp_name = get_checkpoint_name(cp_id)
                last_act = get_last_activity(guest["id"], cp_id)
                default_idx = 1 if (last_act and last_act["action"] == "check_in") else 0

                st.success(f"📍 Ready to check in/out at **{cp_name}**")
                direct_action = st.radio(
                    "Action",
                    ["Check In", "Check Out"],
                    index=default_idx,
                    horizontal=True,
                    key="direct_action_selector",
                )
                direct_action_code = "check_in" if direct_action == "Check In" else "check_out"

                btn_col1, btn_col2 = st.columns([2, 1])
                with btn_col1:
                    if st.button(f"✅ Confirm {direct_action}", type="primary", use_container_width=True):
                        is_valid, validation_msg = validate_qr_scan(
                            qr_data_obj, guest, direct_action_code, current_time_val, is_synced_val
                        )
                        status = "success" if is_valid else "failure"
                        log = ActivityLog.create_new(
                            checkpoint_id=cp_id,
                            guest_id=guest["id"],
                            action=direct_action_code,
                            qr_code_used=pending_token,
                            status=status,
                            failure_reason=validation_msg if not is_valid else None,
                            metadata={"scanned_at": current_time_val.isoformat(), "method": "signed_url"},
                        )
                        storage.add("activity_logs", log.to_dict())
                        st.session_state.pop("pending_qr_token", None)
                        st.query_params.clear()
                        if is_valid:
                            st.balloons()
                            st.success(f"✅ Successfully completed **{direct_action}** at **{cp_name}**!")
                        else:
                            st.error(f"❌ {direct_action} Failed: {validation_msg}")
                with btn_col2:
                    if st.button("Cancel", type="secondary", use_container_width=True):
                        st.session_state.pop("pending_qr_token", None)
                        st.query_params.clear()
                        st.rerun()
                st.divider()
            else:
                st.error("Invalid QR link payload.")
                st.session_state.pop("pending_qr_token", None)
                st.query_params.clear()

        # 2. Fallback: In-App Camera / Image Upload Scanner
        with st.expander("📷 Or scan/upload QR image inside the app", expanded=not bool(pending_token)):
            action_select = st.radio("Action", ["Check In", "Check Out"], horizontal=True, key="action_selector")
            action_code = "check_in" if action_select == "Check In" else "check_out"

            st.caption(
                "Tip: On mobile over local HTTP, browsers block in-app camera access. "
                "Use your phone's default camera app on a Signed URL QR code instead."
            )

            # Camera Input
            img_buffer = st.camera_input("Scan QR Code")

            # Fallback File Uploader
            uploaded_file = st.file_uploader("Or upload QR image", type=["png", "jpg", "jpeg"])

            to_process = img_buffer or uploaded_file

            if to_process:
                try:
                    image = Image.open(to_process)
                    qr_str = QRManager.decode_qr_image(image)

                    if qr_str:
                        qr_data_obj = QRManager.parse_qr_content(qr_str)

                        if qr_data_obj and qr_data_obj.get("type") == "qr_in_out":
                            is_valid, validation_msg = validate_qr_scan(
                                qr_data_obj, guest, action_code, current_time_val, is_synced_val
                            )

                            status = "success" if is_valid else "failure"

                            log = ActivityLog.create_new(
                                checkpoint_id=qr_data_obj.get("checkpoint_id", "unknown"),
                                guest_id=guest["id"],
                                action=action_code,
                                qr_code_used=qr_str,
                                status=status,
                                failure_reason=validation_msg if not is_valid else None,
                                metadata={"scanned_at": current_time_val.isoformat(), "method": "image_decode"},
                            )
                            storage.add("activity_logs", log.to_dict())

                            if is_valid:
                                cp_name = get_checkpoint_name(qr_data_obj.get("checkpoint_id"))
                                st.balloons()
                                st.success(f"✅ Correctly {action_select} at **{cp_name}**!")
                            else:
                                st.error(f"❌ {action_select} Failed: {validation_msg}")

                        else:
                            st.error("Invalid QR Code format.")
                    else:
                        st.warning("Could not detect QR code in the image.")
                except Exception as e:
                    st.error(f"Error processing image: {e}")

    with tab_history:
        st.write("### Your Recent Activity")
        
        # Date Filter
        hc1, hc2 = st.columns(2)
        with hc1:
            h_start = st.date_input("Start Date", value=date.today() - timedelta(days=7))
        with hc2:
            h_end = st.date_input("End Date", value=date.today())
            
        logs = storage.load("activity_logs")
        my_logs = [l for l in logs if l["guest_id"] == guest["id"]]
        
        # Filter dates
        filtered_logs = []
        for l in my_logs:
            try:
                ts = datetime.fromisoformat(l["timestamp"])
                if h_start <= ts.date() <= h_end:
                    filtered_logs.append(l)
            except ValueError:
                continue
                 
        filtered_logs.sort(key=lambda x: x["timestamp"], reverse=True)
        
        if filtered_logs:
            for l in filtered_logs[:20]: # Show last 20
                ts = datetime.fromisoformat(l["timestamp"])
                cp_name = get_checkpoint_name(l["checkpoint_id"])
                 
                with st.container():
                    lc1, lc2 = st.columns([3, 1])
                    with lc1:
                        st.write(f"**{cp_name}**")
                        st.caption(f"{ts.strftime('%Y-%m-%d %H:%M:%S')}")
                    with lc2:
                        if l["status"] == "success":
                            if l["action"] == "check_in":
                                st.success("IN")
                            else:
                                st.info("OUT")
                        else:
                            st.error("FAIL")
                            if l.get("failure_reason"):
                                st.caption(l["failure_reason"])
                    st.divider()
        else:
            st.info("No records found for this period.")
