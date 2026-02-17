# Scheduler Widget

선형 타임라인 기반의 경량 데스크탑 스케줄러 애플리케이션입니다.

그리드형 캘린더가 아닌 **시간 흐름에 따른 시각적 타임라인**으로 직관적으로 이벤트를 관리합니다. Python tkinter로 개발되었으며, 로컬 JSON 파일 기반으로 모든 데이터를 저장합니다.

---

## ✨ 주요 기능

- 🎯 **선형 타임라인 뷰**: 시간 순서대로 이벤트를 표시하는 직관적인 타임라인
- 📂 **카테고리 관리**: 업무, 개인, 회의 등 사용자 정의 카테고리로 이벤트 분류
- ✏️ **이벤트 관리**: 이벤트 추가, 수정, 삭제 기능
- 🎨 **시각적 표현**: 카테고리별 아이콘 및 색상 지정
- 💾 **로컬 저장**: JSON 기반 로컬 데이터 저장 - 클라우드 불필요
- 📑 **멀티탭 UI**: 카테고리별 탭 인터페이스로 효율적인 관리

---

## 📁 프로젝트 구조

```
scheduler_widget/
├── main.py                    # 애플리케이션 진입점
├── main_scheduler.py          # 메인 스케줄러 윈도우
├── requirements.txt           # Python 의존성
│
├── models/                    # 데이터 모델
│   ├── __init__.py
│   ├── schedule.py           # Schedule 데이터 모델
│   └── category.py           # Category 데이터 모델
│
├── services/                  # 비즈니스 로직
│   ├── __init__.py
│   ├── schedule_service.py   # 스케줄 CRUD 및 JSON 연동
│   └── icon_manager.py       # 아이콘 로드 및 관리
│
├── settings/                  # 설정 관리
│   ├── __init__.py
│   └── settings_manager.py   # 애플리케이션 설정
│
├── ui/                       # 사용자 인터페이스
│   ├── __init__.py
│   ├── timeline_renderer.py  # 타임라인 렌더링 엔진
│   ├── event_modal.py        # 이벤트 추가/수정 다이얼로그
│   ├── category_manager.py   # 카테고리 관리 UI
│   ├── category_tab.py       # 카테고리 탭 뷰
│   └── fonts.py              # 폰트 설정
│
├── data/                     # 데이터 파일 (런타임 시 생성)
│   ├── schedules.json       # 저장된 스케줄
│   ├── categories.json      # 카테고리 정의
│   └── settings.json        # 애플리케이션 설정
│
├── assets/                   # 리소스
│   └── icons/               # 카테고리별 아이콘
│
└── packaging/                # 빌드 및 배포
    ├── build_pyinstaller.ps1 # PyInstaller 빌드
    ├── build_inno.ps1        # Inno Setup 빌드
    └── installer.iss         # 설치 프로그램 설정
```

---

## 🚀 설치 및 실행

### 요구사항

- **Python 3.8 이상**
- tkinter (Python 표준 라이브러리 - 대부분 자동 포함)
- Windows, macOS, Linux 지원

### 설치

```bash
# 1. 저장소 클론
git clone <repository-url>
cd scheduler_widget

# 2. 의존성 설치
pip install -r requirements.txt

# 3. 애플리케이션 실행
python main.py
```

### Windows EXE 빌드

```powershell
cd packaging
.\build_pyinstaller.ps1
```

### 설치 프로그램 생성

Inno Setup이 설치되어 있어야 합니다.

```powershell
cd packaging
.\build_inno.ps1
```

---

## 📖 사용 방법

### 기본 사용

1. **애플리케이션 시작**: `python main.py`
2. **탭 선택**: 상단 탭에서 원하는 카테고리 선택
3. **이벤트 추가**: `[+] 새 일정` 버튼 클릭
4. **이벤트 상세**: 타임라인의 이벤트를 클릭하여 수정/삭제

### 이벤트 추가

1. **새 일정 추가** 버튼을 클릭
2. 다음 정보를 입력:
   - 제목 (필수)
   - 시간 (HH:MM 형식)
   - 카테고리 (드롭다운에서 선택)
   - 설명 (선택사항)
3. **저장** 클릭

### 카테고리 관리

카테고리는 `data/categories.json`에서 정의됩니다:

```json
{
  "회의": {
    "color": "#FF5733",
    "icon": "meeting.png"
  },
  "업무": {
    "color": "#33FF57",
    "icon": "work.png"
  },
  "개인": {
    "color": "#3366FF",
    "icon": "personal.png"
  }
}
```

---

## 🏗️ 모듈 설명

### `models/` - 데이터 모델

- **Schedule**: 개별 스케줄 항목 (ID, 제목, 시간, 카테고리, 설명)
- **Category**: 카테고리 정의 (색상, 아이콘 정보)

### `services/` - 비즈니스 로직

- **ScheduleService**: 
  - JSON 파일 로드/저장
  - 스케줄 CRUD 연산
  - 날짜별 필터링
  
- **IconManager**: 
  - 아이콘 리소스 로드
  - 캐싱을 통한 성능 최적화

### `ui/` - 사용자 인터페이스

- **TimelineRenderer**: 선형 타임라인 그리기 엔진
- **EventModal**: 이벤트 추가/수정 다이얼로그 (tkinter Toplevel)
- **CategoryManager**: 카테고리 관리 UI
- **CategoryTab**: 카테고리별 탭 수관리
- **fonts.py**: 일관된 폰트 설정

### `settings/` - 설정 관리

- **SettingsManager**: 애플리케이션 전역 설정 관리

---

## 💾 데이터 형식

### `data/schedules.json`

```json
{
  "2026-02-18": [
    {
      "id": "abc123def456",
      "title": "팀 회의",
      "time": "14:00",
      "category": "회의",
      "description": "분기별 계획 회의"
    },
    {
      "id": "xyz789uvw012",
      "title": "프로젝트 작업",
      "time": "10:00",
      "category": "업무",
      "description": "API 개발"
    }
  ],
  "2026-02-19": [
    {
      "id": "task001",
      "title": "운동",
      "time": "18:30",
      "category": "개인",
      "description": "헬스장"
    }
  ]
}
```

### `data/categories.json`

```json
{
  "회의": {
    "color": "#FF5733",
    "icon": "meeting.png"
  },
  "업무": {
    "color": "#33FF57",
    "icon": "work.png"
  },
  "개인": {
    "color": "#3366FF",
    "icon": "personal.png"
  }
}
```

---

## 🛠️ 개발 가이드

### 설정 파일 위치

- **Windows**: `%APPDATA%\scheduler_widget\`
- **Linux/macOS**: `~/.scheduler_widget/`

### 새로운 카테고리 추가

`data/categories.json`에 다음과 같이 추가:

```json
"새카테고리": {
  "color": "#HEXCOLOR",
  "icon": "icon_filename.png"
}
```

### 로깅

각 모듈은 필요시 다음과 같이 로깅을 추가할 수 있습니다:

```python
import logging

logger = logging.getLogger(__name__)
logger.info("메시지")
```

---

## 📦 의존성

- **tkinter**: GUI 프레임워크 (Python 표준)
- **Pillow**: 이미지 처리
- 기타는 `requirements.txt` 참조

---

## 🔨 빌드

### PyInstaller를 사용한 EXE 빌드

```powershell
cd packaging
.\build_pyinstaller.ps1
```

생성 위치: `output/scheduler_widget.exe`

### Inno Setup을 사용한 설치 프로그램

```powershell
cd packaging
.\build_inno.ps1
```

설정 파일: `packaging/installer.iss`

---

## 📝 라이선스

이 프로젝트의 라이선스를 확인하려면 프로젝트 루트의 LICENSE 파일을 참조하세요.

---

## 🤝 기여

버그 리포트, 기능 제안, 풀 리퀘스트를 환영합니다!

---

## 📞 문의

문제 발생 시 이슈를 등록해주세요.
