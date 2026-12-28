# QR In/Out - QR 코드 기반 체크포인트 출입 관리 시스템

[![CI](https://github.com/jakeleekr13-otter/qr_in_out/actions/workflows/ci.yml/badge.svg)](https://github.com/jakeleekr13-otter/qr_in_out/actions/workflows/ci.yml)
[![Stars](https://img.shields.io/github/stars/jakeleekr13-otter/qr_in_out?style=social)](https://github.com/jakeleekr13-otter/qr_in_out/stargazers)
[![Sponsors](https://img.shields.io/github/sponsors/jakeleekr13-otter)](https://github.com/sponsors/jakeleekr13-otter)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

**한국어** | [English](README.md)

<table>
  <tr>
    <td><img src="assets/screenshots/06_admin_statistics.png" alt="관리자 통계 대시보드" width="400"/></td>
    <td><img src="assets/screenshots/08_host_qr_display.png" alt="호스트 QR 코드 표시" width="400"/></td>
    <td><img src="assets/screenshots/10_guest_scan.png" alt="방문객 QR 스캔" width="400"/></td>
  </tr>
  <tr>
    <td align="center"><b>관리자 대시보드</b></td>
    <td align="center"><b>호스트 QR 표시</b></td>
    <td align="center"><b>방문객 체크인</b></td>
  </tr>
</table>

---

## 개요

**QR In/Out**은 Python과 Streamlit으로 구축된 포괄적인 QR 코드 기반 체크포인트 출입 관리 시스템입니다. 지정된 체크포인트에 정적 또는 동적 QR 코드를 배치하고, 권한이 있는 방문객이 모바일 기기로 코드를 스캔하여 체크인 및 체크아웃할 수 있습니다.

### 주요 기능

- **역할 기반 3개 페이지**
  - **Admin (관리자)**: 체크포인트 및 방문객 관리, 활동 기록 조회, 시스템 설정
  - **Host (호스트)**: 체크포인트에서 QR 코드 표시 (정적 또는 동적)
  - **Guest (방문객)**: QR 코드 스캔하여 체크인/체크아웃, 개인 방문 기록 조회

- **이중 QR 코드 모드**
  - **정적 QR**: 만료되지 않음, 인쇄용 안내판에 적합
  - **동적 QR**: 30분마다 자동 갱신, HMAC-SHA256 서명으로 보안 강화

- **시간 기반 접근 제어**
  - 체크포인트별 허용 시간
  - 방문객별 허용 시간 (선택사항)
  - World Time API를 사용한 타임존 인식 검증
  - 야간 근무 지원 (예: 22:00 - 06:00)

- **보안 기능**
  - bcrypt 비밀번호 해싱으로 관리자 및 체크포인트 접근 보호
  - 동적 QR 코드의 HMAC-SHA256 서명
  - 재사용 공격 방지를 위한 순차 번호 검증
  - 로컬 시간 조작 방지를 위한 World Time API 시간 동기화
  - 데이터 이력 보존을 위한 소프트 삭제 메커니즘

- **향상된 사용자 경험 (v1.2)**
  - **WiFi 정보 표시**: 방문객 편의를 위해 Host 화면에 네트워크 SSID/비밀번호 표시
  - **연결 상태 모니터링**: 시각적 표시기로 실시간 서버 및 시간 API 상태 확인
  - **사운드 피드백**: 스캔 성공/실패 시 오디오 확인음 (Web Audio API)
  - **정보 기억하기**: 브라우저 localStorage를 통해 방문객 자격 증명 로컬 저장
  - **키오스크 모드**: 체크포인트 공유 기기에서 연속 스캔 모드
  - **고대비 QR**: 다양한 조명 조건을 위한 여러 표시 모드 (기본, 고대비, 반전)

- **로컬 데이터 저장**
  - JSON 기반 저장 (외부 데이터베이스 불필요)
  - 스레드 안전 동시 접근
  - 오프라인 작동 가능
  - 활동 기록 영구 저장

---

## 스크린샷

<details>
<summary><b>전체 스크린샷 보기</b></summary>

### 홈
<img src="assets/screenshots/01_home.png" alt="홈 페이지" width="700"/>

### Admin (관리자)
| 관리자 로그인 | 체크포인트 관리 |
|---|---|
| <img src="assets/screenshots/02_admin_login.png" alt="관리자 로그인" width="400"/> | <img src="assets/screenshots/03_admin_checkpoints.png" alt="체크포인트 관리" width="400"/> |

| 방문객 관리 | 활동 기록 |
|---|---|
| <img src="assets/screenshots/04_admin_guests.png" alt="방문객 관리" width="400"/> | <img src="assets/screenshots/05_admin_logs.png" alt="활동 기록" width="400"/> |

| 통계 대시보드 |
|---|
| <img src="assets/screenshots/06_admin_statistics.png" alt="통계 대시보드" width="600"/> |

### Host (호스트)
| 호스트 로그인 | QR 코드 표시 |
|---|---|
| <img src="assets/screenshots/07_host_login.png" alt="호스트 로그인" width="400"/> | <img src="assets/screenshots/08_host_qr_display.png" alt="QR 코드 표시" width="400"/> |

### Guest (방문객)
| 방문객 로그인 | QR 스캔 |
|---|---|
| <img src="assets/screenshots/09_guest_login.png" alt="방문객 로그인" width="400"/> | <img src="assets/screenshots/10_guest_scan.png" alt="QR 스캔" width="400"/> |

| 방문 기록 |
|---|
| <img src="assets/screenshots/11_guest_history.png" alt="방문 기록" width="600"/> |

</details>

---

## 기술 스택

- **프레임워크**: Streamlit (Python 웹 프레임워크)
- **QR 생성**: qrcode, Pillow (스마트폰 기본 카메라용 서명된 URL QR + Raw JSON 모드 지원)
- **QR 스캔**: 스마트폰 기본 카메라(서명된 URL) + OpenCV(`opencv-python-headless`) 폴백 — OS 레벨 `zbar` 설치 불필요
- **시간 동기화**: World Time API, TimeAPI.io
- **인증**: bcrypt 비밀번호 해싱 (솔트 포함)
- **데이터 저장**: 스레드 안전 잠금 기능이 있는 JSON 파일
- **타임존 처리**: pytz
- **환경 관리**: python-dotenv

---

## 설치 방법

### 방법 A: pip으로 설치 (권장)

```bash
pip install qr-in-out
qr-in-out
```

`qr-in-out` 명령은 `.env`에 `QR_SECRET_KEY`가 없으면 자동으로 안전한 키를 생성하고, 같은 Wi-Fi의 스마트폰이 기본 카메라로 바로 스캔할 수 있도록 `0.0.0.0:8501`에 바인딩하여 실행합니다.

> 선택 옵션: `qr-in-out --port 8501 --host 0.0.0.0 --base-url http://192.168.0.10:8501`

### 방법 B: 소스에서 설치

```bash
git clone https://github.com/jakeleekr13-otter/qr_in_out.git
cd qr_in_out
pip install -e ".[dev]"
qr-in-out
# 또는 Streamlit으로 직접 실행:
# cp .env.example .env  # QR_SECRET_KEY 설정 (최소 32자)
# streamlit run app.py
```

애플리케이션이 `http://localhost:8501` (및 모바일 접속용 LAN IP)에서 열립니다.

---

## 빠른 시작 가이드

### 1단계: 관리자 설정

1. **👤 Admin** 페이지로 이동
2. 최초 로그인 시 기본 자격 증명 사용 (비밀번호 변경 요청됨):
   - 사용자명: `admin`
   - 비밀번호: `admin`
3. **중요**: 즉시 기본 비밀번호를 변경하세요

### 2단계: 체크포인트 생성

1. Admin 페이지에서 **Create Checkpoint** 섹션으로 이동
2. 체크포인트 세부 정보 입력:
   - 이름 (예: "정문")
   - 위치 (예: "A동 1층")
   - 허용 시간 (예: 09:00 - 18:00)
   - QR 방식: **Static** (인쇄용) 또는 **Dynamic** (자동 갱신)
   - 관리자 비밀번호 (Host 페이지 접근용)
3. 이 체크포인트에 접근 가능한 방문객 선택
4. **Create Checkpoint** 클릭

### 3단계: 방문객 등록

1. **Guest Management** 섹션으로 이동
2. **Register New Guest** 클릭
3. 방문객 정보 입력:
   - 이름 (필수)
   - 이메일 (필수)
   - 전화번호 (선택)
   - 타임존 (예: Asia/Seoul)
   - 허용 체크포인트
   - 커스텀 허용 시간 (선택)
4. **Register Guest** 클릭

### 4단계: QR 코드 표시 (Host)

1. **🖥️ Host** 페이지로 이동
2. 드롭다운에서 체크포인트 선택
3. 체크포인트의 관리자 비밀번호 입력
4. QR 코드가 표시됩니다:
   - **정적 QR**: 다운로드하여 인쇄 후 영구 부착
   - **동적 QR**: 브라우저를 열어둠; 30분마다 자동 갱신

### 5단계: 방문객 체크인/체크아웃

1. **👋 Guest** 페이지로 이동
2. **이름**과 **이메일**을 입력하여 인증
3. 작업 선택: **Check In** 또는 **Check Out**
4. QR 코드 스캔:
   - **카메라** (모바일 기기)
   - **QR 이미지 업로드** (스크린샷 또는 파일)
5. 시스템이 검증하고 활동 기록
6. **My Visit History** 섹션에서 개인 방문 기록 조회

---

## v1.2 새 기능

### WiFi 정보 표시 (Host)

체크포인트 생성 시 WiFi 자격 증명을 선택적으로 설정할 수 있습니다. Host 페이지에서 방문객 편의를 위해 표시됩니다:

- **WiFi SSID**: 방문객이 연결해야 하는 네트워크 이름
- **WiFi 비밀번호**: 네트워크 비밀번호

이는 방문객이 QR 스캔 페이지에 접근하기 위해 특정 네트워크에 연결해야 할 때 특히 유용합니다.

### 연결 상태 모니터링

Host와 Guest 페이지 모두 실시간 연결 상태를 표시합니다:

| 상태 | 아이콘 | 설명 |
|------|--------|------|
| 전체 연결됨 | ✅ | 서버와 Time API 모두 접근 가능 |
| 부분 연결 | ⚠️ | 서버 연결됨, Time API 접근 불가 (로컬 시간 사용) |
| 연결 끊김 | ❌ | 서버에 접근할 수 없음 |

### 사운드 피드백 (Guest)

스캔 결과에 따라 오디오 피드백이 자동으로 재생됩니다:
- **성공**: 체크인/체크아웃 성공 시 확인음
- **오류**: 스캔 실패 시 경고음

광범위한 브라우저 지원을 위해 Web Audio API와 HTML5 Audio 폴백을 사용합니다.

### 정보 기억하기 (Guest)

Guest 로그인 페이지에서 "정보 기억하기"를 활성화하여 자격 증명을 로컬에 저장:
- 브라우저 localStorage 사용 (서버로 전송되지 않음)
- 세션 간 유지
- "기억 지우기" 버튼으로 삭제

### 키오스크 모드 (Guest)

체크포인트의 공유 기기용:
- 로그인 후 "키오스크 모드" 체크박스 활성화
- 재인증 없이 연속 스캔
- 보안을 위한 5분 타임아웃
- 개인 방문 기록 접근 불가

### 고대비 QR 표시 (Host)

환경에 따라 QR 표시 모드 선택:

| 모드 | 채우기 색상 | 배경색 | 적합한 환경 |
|------|------------|--------|-------------|
| 기본 | 검정 | 흰색 | 표준 조명 |
| 고대비 | 검정 | 노랑 | 밝은 환경 |
| 반전 | 흰색 | 검정 | 어두운 환경 |

크기 옵션: 작게 (8), 중간 (12), 크게 (16), 매우 크게 (20)

---

## 사용 예시

### 시나리오 1: 사무실 건물 출입

**설정:**
- 체크포인트 생성: "정문"
- 허용 시간: 08:00 - 20:00
- QR 방식: Dynamic (보안)
- 직원을 방문객으로 등록

**일일 사용:**
- 호스트가 입구 모니터에 동적 QR 코드 표시
- 직원들이 출근 시 QR 코드 스캔하여 체크인 (08:30)
- 퇴근 시 다시 스캔하여 체크아웃 (18:15)
- 관리자가 실시간 활동 기록 모니터링

---

### 시나리오 2: 이벤트 등록

**설정:**
- 체크포인트 생성: "컨퍼런스 등록 데스크"
- 허용 시간: 09:00 - 18:00
- QR 방식: Static (인쇄용)
- 이벤트 참석자를 방문객으로 등록

**행사 당일:**
- 정적 QR 코드를 인쇄하여 등록 데스크에 배치
- 참석자들이 도착 시 QR 코드 스캔
- 스태프가 Admin 대시보드로 체크인 상태 모니터링
- 활동 기록을 CSV로 내보내 출석 기록 작성

---

### 시나리오 3: 다중 시설 관리

**설정:**
- 각 건물(A, B, C, D)에 대한 체크포인트 생성
- 건물별로 다른 허용 시간
- 특정 방문객을 특정 건물에 할당
- 계약업체 직원에 대한 방문객 수준 시간 제한

**운영:**
- 각 건물이 자체 QR 코드 표시 (정적 또는 동적)
- 방문객은 권한이 있는 건물만 접근 가능
- 계약업체 직원 접근이 할당된 시간으로 자동 제한
- 활동 기록이 모든 건물 간 이동 추적

---

## 시스템 아키텍처

```
qr_in_out/
├── app.py                  # Streamlit 메인 진입점
├── pages/
│   ├── 1_👤_Admin.py      # 관리자 관리 인터페이스
│   ├── 2_🖥️_Host.py       # QR 코드 표시 페이지
│   └── 3_👋_Guest.py      # 방문객 체크인/체크아웃 페이지
├── core/
│   ├── models.py           # 데이터 모델 (Checkpoint, Guest, ActivityLog)
│   ├── storage.py          # 스레드 안전 작업이 있는 JSON 저장소
│   ├── auth.py             # 인증 및 비밀번호 해싱
│   ├── qr_manager.py       # QR 생성, 검증, 서명
│   ├── time_service.py     # World Time API를 통한 시간 동기화
│   ├── time_validator.py   # 시간 기반 접근 제어 검증
│   └── connection_health.py # 연결 상태 모니터링 (v1.2)
├── utils/
│   └── helpers.py          # 유틸리티 함수 (이메일 검증, 조회)
├── data/                   # JSON 저장 파일 (자동 생성)
│   ├── checkpoints.json
│   ├── guests.json
│   ├── activity_logs.json
│   └── admin_settings.json
├── assets/
│   └── sounds/             # 오디오 피드백 파일 (v1.2)
│       ├── success.mp3
│       └── error.mp3
├── docs/                   # 문서 및 기획 산출물
│   └── planning-artifacts/
│       ├── PRD-Overview.md
│       ├── PRD-Admin.md
│       ├── PRD-Host.md
│       └── PRD-Guest.md
├── requirements.txt        # Python 의존성
└── README.md              # 이 파일
```

---

## 네트워크 아키텍처

QR In/Out은 조직의 필요에 따라 다양한 네트워크 배포 시나리오를 지원합니다.

### 배포 시나리오

#### 시나리오 1: LAN (동일 네트워크)
**모든 기기가 동일한 로컬 네트워크에 있음**

```
[Streamlit 서버: 192.168.1.100:8501]
         │
    [로컬 라우터]
    ┌────┴────┐
    │         │
[Host]    [Guest 모바일]
```

- **사용 사례**: 단일 사무실, 이벤트 장소
- **설정**: 모든 기기가 동일한 WiFi에 연결
- **Guest 접근**: `http://192.168.1.100:8501`

#### 시나리오 2: 클라우드 배포
**어디서나 접근 가능한 서버**

```
[인터넷]
    │
[퍼블릭 IP를 가진 클라우드 서버]
    │
[리버스 프록시 (nginx/Caddy)]
    │
[Streamlit: localhost:8501]
```

- **사용 사례**: 다중 시설, 원격 체크포인트
- **설정**: 클라우드 제공업체(AWS, GCP, Azure 등)에 배포
- **Guest 접근**: `https://yourdomain.com`

#### 시나리오 3: VPN/원격 접근
**분산된 위치를 위한 보안 원격 접근**

```
[본사 네트워크]─────────[VPN 서버]─────────[원격 사무실 네트워크]
      │                                            │
[Streamlit 서버]                          [Host 기기 + Guest]
192.168.1.100:8501                         (VPN 클라이언트)
```

- **사용 사례**: 기업 네트워크, 고보안 환경
- **설정**: VPN 터널을 통해 원격 사이트 연결
- **Guest 접근**: VPN 연결 후 `http://192.168.1.100:8501` (내부 IP)

**참고**: 이 시나리오에서는 Guest도 VPN 클라이언트가 필요합니다. 외부 방문객(VPN 없음)을 위해서는 시나리오 2(클라우드 배포)를 권장합니다.

### 방화벽 설정

| 포트 | 프로토콜 | 방향 | 설명 |
|------|----------|------|------|
| 8501 | TCP | 인바운드 | Streamlit 기본 포트 |
| 443 | TCP | 아웃바운드 | World Time API (HTTPS) |
| 80 | TCP | 아웃바운드 | World Time API (HTTP 폴백) |
| 53 | UDP/TCP | 아웃바운드 | DNS (도메인 이름 확인) |

### HTTPS 설정

프로덕션 배포 시 HTTPS 사용을 권장합니다:

**옵션 1: 리버스 프록시 (권장)**
```nginx
# nginx 설정
server {
    listen 443 ssl;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

**옵션 2: Streamlit 내장 SSL**
```bash
streamlit run app.py --server.sslCertFile=cert.pem --server.sslKeyFile=key.pem
```

---

## 보안 고려사항

### 현재 보안 조치

- 관리자 및 체크포인트 접근을 위한 비밀번호 해싱
- 동적 QR 코드의 HMAC-SHA256 서명
- 재사용 공격 방지를 위한 순차 번호 검증
- 로컬 시간 조작 방지를 위한 시간 동기화
- 소프트 삭제 메커니즘 (데이터 보존)
- 스레드 안전 동시 저장소 접근

### ⚠️ 보안 경고

**프로덕션 배포 전:**

✅ **v1.0에서 수정됨**: 비밀번호 해싱을 bcrypt로 업그레이드
✅ **v1.0에서 수정됨**: SECRET_KEY를 환경 변수로 이동
✅ **v1.0에서 수정됨**: 삭제된 방문객 인증 우회 패치

**여전히 필요한 작업:**

1. **환경 설정**: `.env` 파일에 `QR_SECRET_KEY` 설정:
   ```bash
   # .env.example을 .env로 복사하고 비밀 키 설정
   cp .env.example .env
   # .env를 편집하여 QR_SECRET_KEY를 안전한 랜덤 값으로 설정
   ```

2. **기본 자격 증명**: 첫 로그인 시 기본 관리자 비밀번호 변경 (자동으로 안내됨)

3. **HTTPS**: 프로덕션에서는 HTTPS로 배포 (Streamlit은 리버스 프록시를 통해 지원)

4. **데이터 암호화**: 매우 민감한 배포 환경에서는 저장된 데이터 암호화 고려

5. **파일 권한**: `data/` 디렉토리에 제한된 권한 설정 (0700)

자세한 보안 분석 및 추가 권장사항은 [SECURITY.md](docs/SECURITY.md)를 참조하세요.

---

## 설정

### 시스템 설정 (Admin 페이지)

- **Admin Timezone**: 관리자 작업의 기본 타임존
- **Default Guest Timezone**: 새 방문객의 기본 타임존
- **QR Refresh Interval**: 동적 QR 갱신 주기 (기본: 1800초 / 30분)
- **Require Time Sync**: World Time API를 통한 시간 동기화 강제

### 환경 변수

`.env` 파일 생성 (git에 커밋하지 않음):

```env
QR_SECRET_KEY=여기에-안전한-랜덤-키-최소-32자
STREAMLIT_SERVER_PORT=8501
```

---

## 데이터 모델

### Checkpoint (체크포인트)
```python
{
  "id": "uuid",
  "name": "정문",
  "location": "A동 1층",
  "allowed_hours": {"start_time": "09:00", "end_time": "18:00"},
  "qr_mode": "static" | "dynamic",
  "admin_password_hash": "hashed_password",
  "allowed_guests": ["guest_id_1", "guest_id_2"],
  "current_qr_sequence": 0,
  "wifi_ssid": "사무실-게스트-WiFi",    # (v1.2) Host 화면 표시용 WiFi 네트워크 이름
  "wifi_password": "guest1234",          # (v1.2) Host 화면 표시용 WiFi 비밀번호
  "deleted_at": null,
  "created_at": "2026-02-05T10:00:00Z",
  "updated_at": "2026-02-05T10:00:00Z"
}
```

### Guest (방문객)
```python
{
  "id": "uuid",
  "name": "홍길동",
  "email": "hong@example.com",
  "phone": "+82-10-1234-5678",
  "timezone": "Asia/Seoul",
  "allowed_checkpoints": ["checkpoint_id_1"],
  "allowed_hours": {"start_time": "08:00", "end_time": "20:00"},
  "deleted_at": null,
  "created_at": "2026-02-05T10:00:00Z",
  "updated_at": "2026-02-05T10:00:00Z"
}
```

### Activity Log (활동 기록)
```python
{
  "id": "uuid",
  "timestamp": "2026-02-05T14:30:00Z",
  "checkpoint_id": "checkpoint_uuid",
  "guest_id": "guest_uuid",
  "action": "check_in" | "check_out",
  "qr_code_used": "{...qr_content...}",
  "status": "success" | "failure",
  "failure_reason": null | "에러 메시지",
  "metadata": {"scanned_at": "2026-02-05T14:30:00Z"}
}
```

---

## 문제 해결

### 일반적인 문제

**1. 로컬 HTTP에서 모바일 브라우저가 앱 내부 카메라를 차단함**

**원인**: 최신 모바일 브라우저는 `localhost`를 제외한 비-HTTPS 주소에서 카메라 권한(`getUserMedia`)을 차단합니다.

**해결 방법**:
- Host 화면의 **QR Format**을 기본값인 **Signed URL (Native Phone Camera)**로 두고, 스마트폰 **기본 카메라 앱**으로 QR을 스캔하세요 (HTTPS나 브라우저 카메라 권한 없이 동작).
- 앱 내부 카메라를 꼭 써야 한다면 Caddy, Nginx, Cloudflare Tunnel 등으로 HTTPS를 적용하세요.

---

**2. 시간 동기화 실패**

**증상**: "Not Synchronized (Using Server Time)" 경고

**원인**:
- 인터넷 연결 없음
- World Time API 사용 불가
- 방화벽이 API 요청 차단

**해결 방법**:
- 인터넷 연결 확인
- 방화벽이 `worldtimeapi.org` 및 `timeapi.io`에 대한 HTTP/HTTPS를 허용하는지 확인
- 시스템은 경고와 함께 로컬 시간으로 대체됩니다

---

**3. "Invalid Signature"로 QR 코드 스캔 실패**

**원인**: SECRET_KEY 불일치 또는 QR 코드 변조

**해결 방법**:
- 모든 구성 요소에서 SECRET_KEY가 일치하는지 확인
- Host 페이지에서 QR 코드 재생성
- QR 코드 내용을 수동으로 편집하지 마세요

---

**4. 방문객 인증 불가**

**원인**:
- 이메일/이름 불일치 (대소문자 구분 확인)
- 방문객 삭제됨 (소프트 삭제)
- 이메일 또는 이름의 오타

**해결 방법**:
- 이름과 이메일의 정확한 철자 확인
- Admin 페이지에서 방문객이 활성 상태(삭제되지 않음)인지 확인
- 이메일은 대소문자를 구분하지 않지만 정확히 일치해야 합니다

---

**5. 허용 시간 중 접근 거부**

**원인**:
- 체크포인트 허용 시간 제한
- 방문객별 허용 시간 제한
- 타임존 불일치

**해결 방법**:
- 체크포인트 및 방문객 허용 시간 모두 확인
- 방문객의 타임존 설정이 실제 위치와 일치하는지 확인
- 현재 시간이 두 시간 창 내에 있는지 확인

---

## 기여

기여를 환영합니다! 다음 가이드라인을 따라주세요:

1. 저장소를 **Fork**하세요
2. 기능에 대한 **브랜치 생성** (`git checkout -b feature/amazing-feature`)
3. 변경 사항을 **커밋** (`git commit -m 'Add amazing feature'`)
4. 브랜치에 **푸시** (`git push origin feature/amazing-feature`)
5. **Pull Request 열기**

### 개발 설정

```bash
# Fork 클론
git clone https://github.com/jakeleekr13-otter/qr_in_out.git
cd qr-in-out

# 가상 환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 테스트 실행 (사용 가능한 경우)
pytest

# 애플리케이션 실행
streamlit run app.py
```

### 코드 스타일

- PEP 8 가이드라인 따르기
- 해당하는 경우 타입 힌트 사용
- 모든 공개 함수에 docstring 추가
- 새 기능에 대한 단위 테스트 작성

---

## 로드맵

### 계획된 기능

- [x] **향상된 보안**: bcrypt 비밀번호 해싱 (v1.0 완료)
- [x] **네트워크 아키텍처 문서**: 배포 가이드 및 방화벽 설정 (v1.2 완료)
- [x] **WiFi 정보 표시**: Host 화면에 네트워크 자격 증명 표시 (v1.2 완료)
- [x] **연결 상태 모니터링**: 실시간 서버 및 API 상태 (v1.2 완료)
- [x] **사운드 피드백**: 스캔 결과에 대한 오디오 확인 (v1.2 완료)
- [x] **정보 기억하기**: 방문객 자격 증명 로컬 저장 (v1.2 완료)
- [x] **키오스크 모드**: 공유 기기를 위한 연속 스캔 (v1.2 완료)
- [x] **고대비 QR**: 접근성을 위한 여러 표시 모드 (v1.2 완료)
- [ ] **다국어 지원**: 국제화 (i18n)
- [ ] **데이터베이스 백엔드**: 대규모 배포를 위한 PostgreSQL/MySQL 옵션
- [ ] **이메일 알림**: 체크인/체크아웃 시 방문객에게 알림
- [ ] **모바일 앱**: 네이티브 iOS/Android 동반 앱
- [ ] **API 엔드포인트**: 타사 통합을 위한 REST API
- [ ] **분석 대시보드**: 고급 리포팅 및 시각화
- [ ] **역할 기반 액세스 제어**: 관리자 사용자를 위한 세밀한 권한
- [ ] **감사 로그**: 포괄적인 관리자 작업 로깅
- [ ] **백업/복원**: 자동 데이터 백업 기능

---

## 설계 범위 및 한계

이 프로젝트는 **경량 자체 호스팅 프로토타입 및 오픈소스 레퍼런스**를 목표로 설계되었습니다:

- **저장소**: 공유 락과 원자적 쓰기(atomic write)가 적용된 로컬 JSON 파일을 사용합니다. 소규모 팀·워크숍·프로토타입에는 충분하며, 대규모 동시 접속 운영 환경에서는 `core/storage.py`를 SQLite 또는 PostgreSQL로 교체하는 것을 권장합니다.
- **모바일 스캔**: 로컬 HTTP 환경에서도 바로 동작하도록 기본값인 **서명된 URL QR**을 사용해 스마트폰 기본 카메라로 스캔하세요. 앱 내부 카메라(`st.camera_input`)는 `localhost` 외 주소에서 HTTPS가 필요합니다.
- **단일 서버 구조**: 신뢰된 LAN 또는 리버스 프록시 뒤의 단일 호스트 실행을 전제로 합니다.

---

## 라이선스

이 프로젝트는 MIT 라이선스에 따라 라이선스가 부여됩니다 - 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

---

## 감사의 말

- [Streamlit](https://streamlit.io/)으로 구축
- QR 코드 생성: [qrcode](https://pypi.org/project/qrcode/)
- QR 코드 스캔: 스마트폰 기본 카메라(서명된 URL) 및 [OpenCV](https://pypi.org/project/opencv-python-headless/)
- 시간 동기화: [World Time API](http://worldtimeapi.org/) 및 [TimeAPI.io](https://timeapi.io/)
- 타임존 처리: [pytz](https://pypi.org/project/pytz/)

---

## 지원

- **문서**: [docs/](docs/)
- **이슈**: [GitHub Issues](https://github.com/jakeleekr13-otter/qr_in_out/issues)
- **토론**: [GitHub Discussions](https://github.com/jakeleekr13-otter/qr_in_out/discussions)

---

## 💖 후원 (Support)

이 도구가 유용하다면 개발을 지원해주세요!

- ⭐ **Star 누르기**: 이 저장소에 별을 눌러주세요!
- 💖 **GitHub Sponsor**: [https://github.com/sponsors/jakeleekr13-otter](https://github.com/sponsors/jakeleekr13-otter)
- ☕ **Buy Me a Coffee**: [https://buymeacoffee.com/jakeleekr13otter](https://buymeacoffee.com/jakeleekr13otter)

여러분의 후원은 프로젝트를 개선하고 유지 관리하는 데 큰 도움이 됩니다.

---

## 면책 조항

이 소프트웨어는 보증 없이 "있는 그대로" 제공됩니다. 프로덕션 환경에 배포하기 전에 보안 고려 사항을 검토하세요. 기본 구성은 개발 및 테스트 목적으로 사용됩니다.

---

**Python과 Streamlit으로 ❤️를 담아 제작**
