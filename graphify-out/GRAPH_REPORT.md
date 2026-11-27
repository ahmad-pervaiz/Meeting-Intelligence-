# Graph Report - Meeting Intelligence  (2026-11-27)

## Corpus Check
- 59 files · ~17,470 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 685 nodes · 980 edges · 45 communities (40 shown, 5 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 48 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Backend Pipeline and Tests
- GitHub CI Workflow
- Recording State Management
- Meeting Processing Pipeline
- System Blueprint Architecture
- Meeting Domain Models
- API Schemas and Synthesis
- Flutter Package Configuration
- Meeting Detail Sharing
- Recording Screen Workflow
- Participant Roster UI
- Flutter Permissions and Tests
- Issue Template Fields
- Mobile Navigation and Files
- Mobile API Integration
- Feature Request Template
- Project Statistics Generator
- Backend Dependency Stack
- Speaker Remapping UI
- Project Overview and Delivery
- AI Output Integrations
- Minutes Template Content
- Pull Request Quality Controls
- Architecture Metrics
- Dependabot Configuration
- Security and Branch Policy
- Graphify Outputs and Limits
- Mobile Documentation
- CPU Runtime Constraints
- Contributor Community Standards
- Graph and Statistics Refresh
- Issue Template Routing
- Dart Static Analysis
- Play Store Release
- Android Native Entry
- HDPI Launcher Assets
- MDPI Launcher Assets
- XHDPI Launcher Assets
- XXHDPI Launcher Assets
- XXXHDPI Launcher Assets
- Development Dependencies
- Graph Update Script

## God Nodes (most connected - your core abstractions)
1. `process_meeting_pipeline()` - 19 edges
2. `MeetingProvider` - 16 edges
3. `dependencies` - 15 edges
4. `Backend Dependencies` - 15 edges
5. `Meeting` - 12 edges
6. `LLMSynthesisService` - 11 edges
7. `VectorStoreService` - 11 edges
8. `upload_meeting()` - 11 edges
9. `Bilingual Meeting Intelligence & Automated Follow-Up System` - 11 edges
10. `map_speakers()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `graphifyy 0.9.120` --implements--> `Graphify Architecture Extraction`  [INFERRED]
  requirements-dev.txt → docs/KNOWLEDGE_GRAPH.md
- `Executive Minutes of Meeting HTML Template` --implements--> `WeasyPrint Executive English MoM PDF`  [INFERRED]
  backend/app/templates/mom_template.html → README.md
- `FastAPI` --implements--> `FastAPI Cloud AI Backend`  [INFERRED]
  backend/requirements.txt → README.md
- `WeasyPrint` --implements--> `WeasyPrint Executive English MoM PDF`  [INFERRED]
  backend/requirements.txt → README.md
- `Pull Request Validation Checklist` --conceptually_related_to--> `Contributor Quality Checks`  [INFERRED]
  .github/pull_request_template.md → CONTRIBUTING.md

## Import Cycles
- None detected.

## Communities (45 total, 5 thin omitted)

### Community 0 - "Backend Pipeline and Tests"
Cohesion: 0.05
Nodes (18): Settings, get_db(), root(), Meeting, Participant, TranscriptChunk, TranscriptSegment, health_check() (+10 more)

### Community 1 - "GitHub CI Workflow"
Cohesion: 0.05
Nodes (42): name, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, run (+34 more)

### Community 2 - "Recording State Management"
Cohesion: 0.06
Nodes (27): askQuestion, dispose, distributeMeeting, _errorMessage, _isLoading, loadMeetingDetail, loadMeetings, mapSpeakers (+19 more)

### Community 3 - "Meeting Processing Pipeline"
Cohesion: 0.08
Nodes (7): map_speakers(), process_meeting_pipeline(), AudioProcessor, DiarizationService, PDFGeneratorService, TranscriptionService, VectorStoreService

### Community 4 - "System Blueprint Architecture"
Cohesion: 0.08
Nodes (38): Absent-participant catch-up briefing, POST /api/meetings/{meeting_id}/ask, POST /api/meetings/{meeting_id}/distribute, GET /api/meetings/{meeting_id}, PATCH /api/meetings/{meeting_id}/speakers, POST /api/meetings/upload, Attended-participant action-item follow-up, Audio capture and participant roster entry (+30 more)

### Community 5 - "Meeting Domain Models"
Cohesion: 0.05
Nodes (39): ActionItem, actionItems, answer, AskResponse, audioUrl, Citation, citations, createdAt (+31 more)

### Community 6 - "API Schemas and Synthesis"
Cohesion: 0.12
Nodes (20): ActionItem, AskQuestionRequest, AskQuestionResponse, Citation, DecisionItem, DistributeRequest, DistributeResponse, MeetingCreate (+12 more)

### Community 7 - "Flutter Package Configuration"
Cohesion: 0.07
Nodes (28): dependencies, audioplayers, cupertino_icons, file_picker, flutter, flutter_pdfview, google_fonts, http (+20 more)

### Community 8 - "Meeting Detail Sharing"
Cohesion: 0.08
Nodes (23): MeetingProvider, _showServerSettings, build, _buildPdfShareTab, _buildProcessingState, _buildRagChatTab, _buildSummaryTab, _buildTranscriptTab (+15 more)

### Community 9 - "Recording Screen Workflow"
Cohesion: 0.10
Nodes (16): _audioFilePath, build, _buildAudioCaptureCard, createState, dispose, _handleStartRecording, _handleStopRecording, importedAudioPath (+8 more)

### Community 10 - "Participant Roster UI"
Cohesion: 0.11
Nodes (13): MeetingDetailScreen, _MeetingDetailScreenState, build, createState, dispose, _emailController, _formKey, initialParticipant (+5 more)

### Community 11 - "Flutter Permissions and Tests"
Cohesion: 0.11
Nodes (7): BilingualMeetingIntelligenceApp, build, main, AudioConsentDialog, build, showConsentAndRequestPermission, main

### Community 12 - "Issue Template Fields"
Cohesion: 0.11
Nodes (18): description, label, options, placeholder, render, value, body, attributes (+10 more)

### Community 13 - "Mobile Navigation and Files"
Cohesion: 0.15
Nodes (10): build, _buildEmptyState, _buildMeetingCard, _checkServer, createState, DashboardScreen, _DashboardScreenState, initState (+2 more)

### Community 14 - "Mobile API Integration"
Cohesion: 0.12
Nodes (11): ApiService, askQuestion, baseUrl, checkHealth, distributeMoM, downloadPdf, getMeeting, getMeetings (+3 more)

### Community 15 - "Feature Request Template"
Cohesion: 0.12
Nodes (15): description, label, options, body, attributes, id, type, validations (+7 more)

### Community 16 - "Project Statistics Generator"
Cohesion: 0.24
Nodes (4): build_report(), line_count(), main(), tracked_files()

### Community 17 - "Backend Dependency Stack"
Cohesion: 0.18
Nodes (11): NumPy and SciPy Audio Stack, Backend Dependencies, ChromaDB, HTTPX and Requests, Pydantic and Pydantic Settings, python-dotenv, SentenceTransformers, SQLAlchemy (+3 more)

### Community 18 - "Speaker Remapping UI"
Cohesion: 0.20
Nodes (7): build, createState, initState, _mapping, meeting, SpeakerRemapDialog, _SpeakerRemapDialogState

### Community 19 - "Project Overview and Delivery"
Cohesion: 0.20
Nodes (10): Bilingual Input and English-only Output Policy, A4 PDF Layout with Page Footer, Executive Minutes of Meeting HTML Template, Professional English Synthesis Output, Signed Android App Bundle Release, Bilingual Meeting Intelligence and Automated Follow-Up System, Google Play Microphone Disclosure Compliance, Hugging Face Spaces Deployment (+2 more)

### Community 20 - "AI Output Integrations"
Cohesion: 0.22
Nodes (10): Groq and Google Generative AI Clients, FastAPI, Resend, WeasyPrint, FastAPI Cloud AI Backend, Groq/Gemini Cross-Lingual English Synthesis, Resend and Gmail SMTP Email Dispatch, WeasyPrint Executive English MoM PDF (+2 more)

### Community 21 - "Minutes Template Content"
Cohesion: 0.22
Nodes (9): Assigned Action Items and Deadlines, Agreed Decisions with Audio Timestamps, Executive Summary, Jinja Meeting Summary Rendering, Meeting Metadata, Open Questions and Pending Action Review, Participant Attendance and Speaker Mapping, Topics Discussed (+1 more)

### Community 22 - "Pull Request Quality Controls"
Cohesion: 0.25
Nodes (7): Pull Request and Commit Practices, Backend Pipeline Tests, Problem and Change Summary, Flutter Analysis and Tests, Operational Impact Disclosure, Pull Request Template, Pull Request Validation Checklist

### Community 23 - "Architecture Metrics"
Cohesion: 0.22
Nodes (8): Architecture Knowledge Graph, Current Graph Metrics, Backend Source Metrics, Knowledge Graph Node Edge and Community Metrics, Mobile Source Metrics, Dart Kotlin and Python Source File Mix, Automated Test and API Route Metrics, Tracked Repository Source and Architecture Metrics

### Community 24 - "Dependabot Configuration"
Cohesion: 0.22
Nodes (8): interval, updates, directory, labels, open-pull-requests-limit, package-ecosystem, schedule, version

### Community 25 - "Security and Branch Policy"
Cohesion: 0.25
Nodes (6): Fork and Dev Branch Workflow, Private Vulnerability Reporting, Vulnerability Triage and Responsible Disclosure, Security Policy, Sensitive Meeting Data, Supported Main and Dev Branch Versions

### Community 26 - "Graphify Outputs and Limits"
Cohesion: 0.32
Nodes (6): Shareable Graphify Outputs, Deterministic Code Extraction, Interactive Graph HTML Visualization, GraphRAG-Ready Graph JSON, Plain-Language Architecture Audit Report, Graphify Architecture Extraction

### Community 27 - "Mobile Documentation"
Cohesion: 0.25
Nodes (8): Write Your First Flutter App Codelab, Flutter Online Documentation, Flutter Learning Resources, Flutter Project Starter, Learn Flutter, Flutter Mobile Project README, FFmpeg 16kHz Mono Audio Normalization, Flutter Android Mobile Client

### Community 28 - "CPU Runtime Constraints"
Cohesion: 0.33
Nodes (5): Linux x86_64 CPU-only Hardware, Project & Hardware Constraints, Python 3.10/3.11 Virtual Environment, faster-whisper, faster-whisper large-v3-turbo Speech-to-Text

### Community 29 - "Contributor Community Standards"
Cohesion: 0.29
Nodes (7): Code of Conduct, Respectful Inclusive and Constructive Community Standard, Repository and Project Communication Scope, Private and Confidential Conduct Enforcement, Unacceptable Community Behavior, Meeting Intelligence Contributing Guide, Contributor Development Setup

### Community 30 - "Graph and Statistics Refresh"
Cohesion: 0.33
Nodes (6): Graphify Architecture Refresh, Contributor Quality Checks, Knowledge Graph Refresh Workflow, Gemini or Google API Key for Semantic Extraction, Project Statistics, Project Statistics Refresh

### Community 31 - "Issue Template Routing"
Cohesion: 0.33
Nodes (5): blank_issues_enabled, contact_links, about, name, url

### Community 32 - "Dart Static Analysis"
Cohesion: 0.33
Nodes (5): analyzer, exclude, include, linter, rules

### Community 33 - "Play Store Release"
Cohesion: 0.67
Nodes (3): Phase 4: Testing and Play Store release, Play Store microphone consent, privacy policy, signed AAB, and closed testing, Bilingual Word Error Rate benchmarking

### Community 35 - "HDPI Launcher Assets"
Cohesion: 0.67
Nodes (3): Blue geometric folded-ribbon mark, Flutter logo, Android app launcher icon image

### Community 36 - "MDPI Launcher Assets"
Cohesion: 0.67
Nodes (3): Blue geometric folded-ribbon mark, Flutter logo, Android app launcher icon image

### Community 37 - "XHDPI Launcher Assets"
Cohesion: 0.67
Nodes (3): Blue geometric folded-ribbon mark, Flutter logo, Android app launcher icon image

### Community 38 - "XXHDPI Launcher Assets"
Cohesion: 0.67
Nodes (3): Blue geometric folded-ribbon mark, Flutter logo, Android app launcher icon image

### Community 39 - "XXXHDPI Launcher Assets"
Cohesion: 0.67
Nodes (3): Blue geometric folded-ribbon mark, Flutter logo, Android app launcher icon image

### Community 40 - "Development Dependencies"
Cohesion: 0.67
Nodes (3): Backend Requirements Inclusion, Development Requirements, graphifyy 0.9.120

## Knowledge Gaps
- **190 isolated node(s):** `askQuestion`, `dispose`, `distributeMeeting`, `_errorMessage`, `_isLoading` (+185 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 365 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `process_meeting_pipeline()` connect `Meeting Processing Pipeline` to `Backend Pipeline and Tests`, `API Schemas and Synthesis`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `process_meeting_pipeline()` (e.g. with `Meeting` and `AudioProcessor`) actually correct?**
  _`process_meeting_pipeline()` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `askQuestion`, `dispose`, `distributeMeeting` to the rest of the system?**
  _190 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Backend Pipeline and Tests` be split into smaller, more focused modules?**
  _Cohesion score 0.051425213047311194 - nodes in this community are weakly interconnected._
- **Why does `MeetingProvider` connect `Meeting Detail Sharing` to `Recording Screen Workflow`, `Recording State Management`, `Participant Roster UI`, `Mobile Navigation and Files`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `GitHub CI Workflow` be split into smaller, more focused modules?**
  _Cohesion score 0.05426356589147287 - nodes in this community are weakly interconnected._
- **Why does `VectorStoreService` connect `Meeting Processing Pipeline` to `Backend Pipeline and Tests`, `API Schemas and Synthesis`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
