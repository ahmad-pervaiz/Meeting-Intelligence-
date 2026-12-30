# 🎙️ Bilingual (Urdu & English) Meeting Intelligence & Automated Follow-Up System

[![CI](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](backend/requirements.txt)
[![Flutter](https://img.shields.io/badge/Flutter-stable-02569B?logo=flutter&logoColor=white)](mobile/pubspec.yaml)

An end-to-end, **100% free-tier full-stack system** that records and analyzes live or pre-recorded meetings conducted in **Urdu, English, or mixed Urdu–English code-switching**, and automatically generates executive-ready, **Professional English Minutes of Meeting (MoM) PDFs**, interactive bilingual RAG question-answering, and tailored multi-channel follow-ups (Gmail SMTP email with Urdu/English HTML templates and Android Share Sheet).

Built for deployment on the **Google Play Store** (mobile client) and **Hugging Face Spaces / Render** (cloud AI backend).

---

## ✨ Feature Highlights (v0.5.0)

### 🎙️ Capture and understand bilingual meetings
- **Live Android audio recorder** with Google Play-compliant microphone consent prompt and pause/resume support.
- **Pre-recorded import** of `.wav`, `.mp3`, `.m4a`, `.aac`, `.ogg`, `.flac`, `.mp4` files.
- **Participant roster** at upload time with Attended/Absent status per person.
- **faster-whisper `large-v3-turbo`** CPU int8 transcription — handles Urdu, English and code-switched speech from the same recording.
- **Speaker diarization** via `pyannote.audio 3.1` when `HF_TOKEN` is present, with an **automatic energy/VAD fallback** so the app still works offline.

### 🧠 LLM-powered analysis
- **Anthropic Claude Sonnet 5.5** is the primary synthesis and Q&A provider, producing professional English Minutes of Meeting with executive summary, topics, timestamped decisions, action items (task/owner/deadline) and open questions.
- Response is **pinned to a Pydantic `MeetingSummaryStructure` schema** via Claude's assistant-prefill JSON trick — no markdown fences, no invented fields.
- **Automatic provider fallback chain**: Claude → Groq (`openai/gpt-oss-120b`) → Google Gemini (`gemini-flash-latest`). Missing all three fails the job loudly rather than inventing minutes.

### 💬 Grounded bilingual Q&A (RAG)
- **ChromaDB** vector store with the multilingual `paraphrase-multilingual-MiniLM-L12-v2` embedding model.
- **Language toggle in the app** — ask a question and pick **English** or **اردو** for the answer. Urdu answers render RTL in the chat bubble.
- Every reply cites the exact transcript span with speaker label and timestamp.

### 📄 Executive PDF generation
- **WeasyPrint** HTML/CSS to PDF compiler with corporate styling, participant attendance table, English summary, timestamped decisions and action-item tracking.
- Automatically regenerated on speaker re-mapping and on every pipeline re-run.

### 📧 Email dispatch
- **Gmail SMTP** (primary when `SMTP_USERNAME` + `SMTP_PASSWORD` are set) with **Resend API** as an alternate provider.
- **Bilingual HTML templates** — organiser picks English or Urdu per send; Urdu templates use `dir="rtl"` with the Noto Nastaliq Urdu font stack.
- **Tailored body per recipient**: Attendees get their own action items, Absentees get a catch-up briefing focused on decisions.
- **Ad-hoc extra recipients** — the mobile dispatch dialog accepts a comma-separated list of extra addresses (e.g. teacher, management) that get CC'd alongside the stored roster.
- **Honest delivery status** returned to the UI as `completed` / `partial` / `failed` / `no_recipients` with per-recipient detail.

### 🔐 Authentication
- `POST /api/auth/register` and `POST /api/auth/login` return a signed JWT bearer token (HS256, 7-day expiry).
- **Passwords hashed with bcrypt** via `passlib`.
- Mobile client persists the token in `shared_preferences`, so a signed-in user skips the login screen on cold start.
- Sign-in / Create-account tabbed screen in Flutter with validated email, 8-character minimum password, and a confirm-password field.
- **Server URL picker on the auth screen itself** with a green/orange connection pill so a phone on a fresh install can be pointed at the laptop's LAN IP before trying to register.

### 📱 Mobile UX details
- 4-tab executive view per meeting: **Summary / Transcript / RAG Q&A / PDF & Share**.
- Native Android Share Sheet (WhatsApp, Gmail, Teams) and in-device PDF preview via `open_filex`.
- Account menu on the dashboard app bar: shows current user, lets them sign out.
- Persistent backend base-URL config across restarts.

### ⚙️ Production hygiene
- Chunked file upload with `MAX_UPLOAD_BYTES` cap (default 100 MiB), extension allow-list, path-traversal-safe filenames.
- Participant roster validated with Pydantic at the API boundary.
- Background pipeline rolls the DB back on any step failure and surfaces `status=failed` instead of a half-written meeting.
- GitHub Actions workflow builds and publishes a signed-with-debug APK on every `v*` tag.

---

## Current readiness

This remains a development prototype. Everything above has been exercised end-to-end at least once (phone → backend → Claude → PDF → Gmail → verified inbox), but the following still need production work before public deployment:

- **Meeting endpoints are deliberately unauthenticated.** The auth scaffolding is in place; adding `Depends(get_current_user)` to the meeting routes is a next-step hardening task, not something a classroom demo needs.
- **First meeting after a fresh backend install downloads ~1.5 GB** of `faster-whisper-large-v3-turbo` weights from Hugging Face. Subsequent meetings run in ~1–2 minutes on CPU.
- **Email delivery statuses mean "the provider accepted the message"**, not "the recipient's inbox received it".
- **Urdu diarization** uses the energy/VAD fallback by default. The pyannote path works but requires accepting the model license on Hugging Face and providing `HF_TOKEN`.
- **Android release builds currently use the debug keystore.** Configure a private upload keystore before Play Store submission; no Play publication is claimed.
- **JWT secret defaults to a placeholder string** in `.env.example`. Any public deployment must override `JWT_SECRET` to a long random string.

---

## 📥 Downloadable APKs

| Version | Highlight | Download |
| :-- | :-- | :-- |
| **v0.5.0** | Gmail SMTP email + bilingual templates + extra recipients | [APK](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/releases/download/v0.5.0/meeting-intelligence-v0.5.0.apk) |
| v0.4.1 | Auth UX fixes (server URL picker, confirm password, request timeouts) | [APK](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/releases/download/v0.4.1/meeting-intelligence-v0.4.1.apk) |
| v0.4.0 | User registration + login + persistent session | [APK](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/releases/download/v0.4.0/meeting-intelligence-v0.4.0.apk) |
| v0.3.0 | Claude as primary LLM (backend-only release) | [APK](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/releases/download/v0.3.0/meeting-intelligence-v0.3.0.apk) |
| v0.2.0 | Urdu/English answer toggle on the RAG Q&A tab | [APK](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/releases/download/v0.2.0/meeting-intelligence-v0.2.0.apk) |
| v0.1.0 | First demo build | [APK](https://github.com/ahmad-pervaiz/Meeting-Intelligence-/releases/download/v0.1.0/meeting-intelligence-v0.1.0.apk) |

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph Client["📱 Mobile Client (Flutter Android / Google Play)"]
        AUTH_UI["🔐 Sign-in / Register<br/>(JWT bearer, persistent)"]
        REC["🎙️ Live Audio Recorder<br/>(Google Play Consent Prompt)"]
        IMPORT["📁 File Importer<br/>(.wav, .mp3, .m4a, .aac, .ogg, .flac, .mp4)"]
        ROSTER["👥 Participant Roster<br/>(Attended vs. Absent)"]
        UI["📊 Executive Tabs<br/>Summary | Transcript | RAG (EN/اردو) | PDF"]
        SHARE["📤 Share Dialog<br/>(Gmail SMTP email + Android Share Sheet)"]
    end

    subgraph Backend["⚡ Cloud AI Backend (FastAPI + Python 3.11)"]
        AUTH["🔐 /api/auth/register & /login<br/>bcrypt + JWT (HS256, 7d)"]
        FFMPEG["🔊 Audio Normalization<br/>FFmpeg (16kHz Mono WAV)"]
        ASR["🗣️ Speech-to-Text<br/>faster-whisper (large-v3-turbo CPU int8)"]
        DIAR["👥 Speaker Diarization<br/>pyannote 3.1 / Energy-VAD Fallback"]
        RAG_STORE["🧠 Vector Store & RAG<br/>ChromaDB + paraphrase-multilingual-MiniLM"]
        LLM["🤖 Bilingual Synthesis & Q&A<br/>Claude Sonnet 5.5 → Groq → Gemini"]
        PDF["📄 Executive English MoM PDF<br/>WeasyPrint (HTML/Jinja2 Template)"]
        EMAIL["✉️ Email Dispatcher<br/>Gmail SMTP / Resend<br/>(EN + اردو RTL templates)"]
    end

    AUTH_UI <--> AUTH
    REC --> FFMPEG
    IMPORT --> FFMPEG
    ROSTER --> Backend
    FFMPEG --> ASR
    ASR --> DIAR
    DIAR --> RAG_STORE
    DIAR --> LLM
    LLM --> PDF
    Backend --> UI
    PDF --> SHARE
    PDF --> EMAIL
```

---

## 🧭 Architecture Knowledge Graph

The repository includes a Graphify-generated architecture graph for navigating dependencies, workflows, and cross-file concepts:

- [Interactive graph](graphify-out/graph.html) — browser-based architecture explorer.
- [Architecture report](graphify-out/GRAPH_REPORT.md) — communities, central nodes, and suggested investigations.
- [GraphRAG data](graphify-out/graph.json) — machine-readable graph with **685 nodes**, **980 edges**, and **45 communities**.
- [Knowledge-graph workflow](docs/KNOWLEDGE_GRAPH.md) — reproducible refresh process and integrity notes.

Current maintained scope: **16 backend source files**, **16 mobile source files**, **9 API routes**, and automated regression tests. See [Project Statistics](docs/PROJECT_STATS.md) for reproducible measurements.

---

## ⚙️ 100% Free-Tier & Hardware-Optimized Tech Stack

| Layer | Technology | Free-Tier & Hardware Optimization Justification |
| :--- | :--- | :--- |
| **Mobile Client** | **Flutter (Dart 3.x)** | High-performance Android app with native microphone consent, PDF preview, and Google Play Store `.aab` readiness. |
| **AI Backend** | **FastAPI (Python 3.11)** | High-throughput asynchronous REST API with background task orchestration. |
| **Speech-to-Text** | **`faster-whisper` (`large-v3-turbo`)** | CPU quantized (`compute_type="int8"`, `cpu_threads=4`), keeping RAM usage under **1.6GB** on 16GB RAM machines. Caches automatically in `~/.cache/huggingface`. |
| **Speaker Diarization** | **`pyannote.audio` & VAD Fallback** | Millisecond speaker alignment with an automatic acoustic energy/VAD clustering fallback if `HF_TOKEN` is unset during local testing. |
| **Multilingual Vector Store** | **ChromaDB + SentenceTransformers** | Lightweight CPU-friendly `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` cross-lingual semantic search. |
| **Cross-Lingual LLM** | **Anthropic Claude (primary) with Groq & Google Gemini fallback** | Translates Urdu/English transcripts into **professional English** with strict Pydantic JSON schema validation. Claude uses assistant-prefill to pin the response to the schema; Groq (`openai/gpt-oss-120b`) and Gemini (`gemini-flash-latest`) catch the request if Claude is rate-limited or unavailable. |
| **Bilingual RAG Q&A** | **Claude + ChromaDB + MiniLM-L12-v2** | The language toggle in the app routes the question through the same provider chain with an Urdu or English prompt template, then renders RTL in the chat bubble when appropriate. |
| **Authentication** | **PyJWT (HS256) + passlib bcrypt + `shared_preferences`** | `/api/auth/register` and `/api/auth/login` return a 7-day bearer token. Mobile client persists the token so the user skips the login screen on cold start. |
| **PDF Rendering** | **WeasyPrint** | Open-source HTML/CSS to executive PDF compiler with corporate tables, badges, and headers/footers. |
| **Email Dispatch** | **Gmail SMTP (primary) / Resend API** | Bilingual Urdu + English HTML templates, per-recipient tailoring (Attended vs Absent), optional ad-hoc extra recipients beyond the roster, honest `completed` / `partial` / `failed` status reporting. |

---

## 📂 Repository Structure

```
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py             # Pydantic Settings & environment loader
│   │   │   ├── database.py           # SQLite / PostgreSQL engine & session
│   │   │   └── security.py           # bcrypt password hashing + JWT encode/decode
│   │   ├── models/
│   │   │   ├── database.py           # SQLAlchemy User, Meeting, Participant, Transcript models
│   │   │   └── schemas.py            # Pydantic request/response schemas & summary validation
│   │   ├── routes/
│   │   │   ├── health.py             # Health check endpoint
│   │   │   ├── auth.py               # /api/auth/register & /api/auth/login
│   │   │   └── meetings.py           # Upload, status, speakers remap, RAG ask, PDF, distribute
│   │   ├── services/
│   │   │   ├── audio_processor.py    # FFmpeg 16kHz mono audio normalization
│   │   │   ├── transcription.py      # faster-whisper CPU int8 transcription
│   │   │   ├── diarization.py        # pyannote / Energy VAD speaker turn segmenter
│   │   │   ├── vector_store.py       # Multilingual ChromaDB indexing
│   │   │   ├── llm_synthesis.py      # Claude / Groq / Gemini cross-lingual English synthesizer
│   │   │   ├── rag_qa.py             # Bilingual (EN/UR) grounded Q&A with timestamp citations
│   │   │   ├── pdf_generator.py      # WeasyPrint executive PDF generator
│   │   │   └── email_dispatcher.py   # Gmail SMTP + Resend bilingual email dispatcher
│   │   ├── templates/
│   │   │   └── mom_template.html     # Executive HTML/CSS template for WeasyPrint
│   │   └── main.py                   # FastAPI application initialization & CORS
│   ├── tests/
│   │   └── test_pipeline.py          # Pytest verification suite (audio, STT, synthesis, PDF)
│   ├── Dockerfile                    # CPU-optimized Hugging Face Spaces / Render image
│   ├── requirements.txt              # Backend dependencies
│   └── .env.example                  # Environment configuration template
├── mobile/
│   ├── android/
│   │   └── app/src/main/AndroidManifest.xml # Permissions (Microphone, Storage, Network)
│   ├── lib/
│   │   ├── models/
│   │   │   ├── meeting.dart          # Meeting, Participant, ActionItem, Transcript models
│   │   │   └── auth_user.dart        # AuthUser + AuthSession models
│   │   ├── services/
│   │   │   ├── api_service.dart      # HTTP API client + base URL persistence + auth token
│   │   │   ├── auth_service.dart     # /register & /login + persistent JWT storage
│   │   │   └── audio_recorder_service.dart # Live recording service with pause/resume
│   │   ├── providers/
│   │   │   ├── auth_provider.dart    # Auth state + bootstrap + sign out
│   │   │   └── meeting_provider.dart # State management & background polling
│   │   ├── widgets/
│   │   │   ├── consent_dialog.dart   # Google Play mandatory microphone consent modal
│   │   │   ├── speaker_remap_dialog.dart # Human-in-the-Loop voice remapping dialog
│   │   │   └── roster_dialog.dart    # Add participant dialog (Attended/Absent)
│   │   ├── screens/
│   │   │   ├── auth_screen.dart      # Tabbed sign-in / register with server-URL picker
│   │   │   ├── dashboard_screen.dart # Meeting list, server pill, account menu, FABs
│   │   │   ├── record_meeting_screen.dart # Live audio recorder & participant roster
│   │   │   └── meeting_detail_screen.dart # 4-tab executive view (Summary, Transcript, Q&A, PDF)
│   │   └── main.dart                 # AuthGate + theme + provider injection
│   ├── test/
│   │   └── widget_test.dart          # Flutter model and widget test suite
│   └── pubspec.yaml                  # Mobile dependencies
├── graphify-out/                      # Shareable architecture graph and report
├── docs/                              # Knowledge-graph guide and generated project stats
├── scripts/                           # Graph refresh and statistics tooling
├── .github/                           # CI, Dependabot, ownership, and contribution templates
├── CONTRIBUTING.md                    # Development and pull-request guidelines
├── SECURITY.md                        # Private vulnerability-reporting policy
├── CODE_OF_CONDUCT.md                 # Community participation standard
├── LICENSE                            # MIT license
└── README.md                          # Project overview and setup
```

---

## 🚀 Step-by-Step Setup & Linux Execution Guide

### 1. Prerequisites (Linux x86_64)
Ensure `ffmpeg` and `python3` (3.10 or 3.11) are installed:
```bash
sudo apt update
sudo apt install -y ffmpeg libpango-1.0-0 libcairo2 libgobject-2.0-0
```

### 2. Backend Setup
```bash
cd backend

# Create and activate Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install PyTorch CPU first (saves disk/memory)
pip install torch --index-url https://download.pytorch.org/whl/cpu

# Install backend dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with at least one of CLAUDE_API_KEY (recommended), GROQ_API_KEY or
# GEMINI_API_KEY, plus Gmail SMTP credentials (SMTP_USERNAME + SMTP_PASSWORD
# app password) if you want email dispatch to work. Override JWT_SECRET to a
# long random string for any public deployment.
```

### 3. Run Backend Verification Tests
```bash
cd ..
PYTHONPATH=. backend/.venv/bin/python -m pytest backend/tests/test_pipeline.py -v
cd backend
```
Tests isolate their database and artifacts in temporary storage. LLM/email providers and embedding inference are mocked; these checks do not establish live-provider accuracy or email delivery.

### 4. Start Backend Server
```bash
PYTHONPATH=. .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API Documentation will be live at: `http://localhost:8000/docs`

---

## 📱 Mobile Client (Flutter) Setup

### 1. Install Dependencies
```bash
cd mobile
flutter pub get
```

### 2. Run Flutter Analysis & Unit Tests
```bash
flutter analyze
flutter test
```
*Zero lint issues and all widget tests pass.*

### 3. Run on Android Device / Emulator
```bash
flutter run
```
> **Tip for Android Emulator:** The app connects to `http://10.0.2.2:8000` by default. For a physical phone connected over Wi-Fi, tap the **Settings** icon on the top-right of the dashboard and enter your computer's local IP (e.g. `http://192.168.1.50:8000`).

---

## 🌐 Cloud Backend Deployment (Hugging Face Spaces)

Hugging Face Spaces offers a **permanent free 16GB RAM CPU container** with Docker support:

1. Create a new Space on [Hugging Face](https://huggingface.co/spaces) and choose **Docker** as the SDK.
2. In Space **Settings → Secrets**, add at least one LLM key plus the JWT secret and any providers you want wired up:
   - `CLAUDE_API_KEY` (recommended primary — Anthropic Claude)
   - `GROQ_API_KEY` (free-tier fallback)
   - `GEMINI_API_KEY` (free-tier fallback)
   - `JWT_SECRET` (long random string — don't ship the placeholder)
   - `SMTP_USERNAME` + `SMTP_PASSWORD` (Gmail app password) **or** `RESEND_API_KEY` for email dispatch
   - `HF_TOKEN` (Hugging Face Read Token for pyannote diarization)
3. Push the repository to your Hugging Face Space git remote.
4. Your API will be live at `https://<your-username>-<space-name>.hf.space`. On the Flutter auth screen, tap the server-status pill and enter this URL.

---

## 🛡️ Google Play Store Compliance & `.aab` Release Guide

### 1. Mandatory Microphone Prominent Disclosure
Under Google Play Developer Policy, apps that record audio must display a **Prominent In-App Disclosure** prior to requesting runtime permissions.
- Implemented in `mobile/lib/widgets/consent_dialog.dart`.
- The dialog explains the exact purpose (Urdu/English speech recognition and MoM generation) and requires explicit user consent (`Agree & Continue`) before triggering `Permission.microphone.request()`.

### 2. Android Permissions Configured
`mobile/android/app/src/main/AndroidManifest.xml` includes:
- `android.permission.RECORD_AUDIO`: Captures live audio during meetings.
- `android.permission.INTERNET`: Communicates with cloud AI API.
- `android.permission.READ_MEDIA_AUDIO` / `READ_EXTERNAL_STORAGE`: Allows picking recorded audio files.

### 3. Generating Signed Production Android App Bundle (.aab)
```bash
cd mobile

# 1. Generate Keystore (if not already created)
keytool -genkey -v -keystore android/upload-keystore.jks \
  -keyalg RSA -keysize 2048 -validity 10000 -alias upload

# 2. Configure android/key.properties
# storePassword=...
# keyPassword=...
# keyAlias=upload
# storeFile=../upload-keystore.jks

# 3. Build release bundle
flutter build appbundle --release
```
The compiled bundle will be generated at:
`mobile/build/app/outputs/bundle/release/app-release.aab`
Upload this `.aab` directly to Google Play Console under **Closed Testing**.

---

## 📄 License & Credits
Licensed under the [MIT License](LICENSE). Contributions are welcome—see [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and the [Code of Conduct](CODE_OF_CONDUCT.md).

- **Speech-to-Text**: `faster-whisper` (OpenAI Whisper + CTranslate2)
- **Speaker Diarization**: `pyannote/speaker-diarization-3.1`
- **Embeddings**: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- **Vector Store**: `ChromaDB`
- **LLM**: Anthropic Claude (primary), Groq OpenAI gpt-oss, Google Gemini (fallbacks)
- **PDF Engine**: `WeasyPrint`
- **Auth**: `passlib[bcrypt]`, `PyJWT`
- **Email**: Gmail SMTP, Resend
- **Mobile**: Flutter, Dart, `provider`, `shared_preferences`, `share_plus`, `file_picker`, `record`
