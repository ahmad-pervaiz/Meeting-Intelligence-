import math
import os
import struct
import wave
import tempfile
from unittest.mock import Mock

# Isolate all runtime data before importing the application. Never read local keys.
_test_storage = tempfile.TemporaryDirectory(prefix="meeting-tests-")
os.environ.update({
    "DATABASE_URL": f"sqlite:///{_test_storage.name}/test.db",
    "STORAGE_DIR": f"{_test_storage.name}/uploads",
    "PDF_STORAGE_DIR": f"{_test_storage.name}/pdfs",
    "GROQ_API_KEY": "", "GEMINI_API_KEY": "", "HF_TOKEN": "",
    "RESEND_API_KEY": "", "SMTP_USERNAME": "", "SMTP_PASSWORD": "",
})

import httpx
import pytest

from backend.app.main import app
from backend.app.services.audio_processor import AudioProcessor
from backend.app.services.diarization import DiarizationService
from backend.app.services.vector_store import VectorStoreService
from backend.app.services.llm_synthesis import LLMSynthesisService
from backend.app.services.pdf_generator import PDFGeneratorService
from backend.app.services.email_dispatcher import EmailDispatcherService


def create_synthetic_wav(filename: str, duration_sec: float = 3.0, sample_rate: int = 16000):
    """
    Creates a synthetic dual-tone speech-like WAV file for audio pipeline testing.
    """
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    num_samples = int(duration_sec * sample_rate)
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        for i in range(num_samples):
            # Alternate tone frequency to simulate two speakers
            freq = 440.0 if (i // (sample_rate // 2)) % 2 == 0 else 880.0
            val = int(32767.0 * 0.3 * math.sin(2.0 * math.pi * freq * (i / sample_rate)))
            data = struct.pack("<h", val)
            wf.writeframes(data)
    return filename


@pytest.mark.asyncio
async def test_health_endpoint():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["device"] == "cpu"
    assert "whisper_model" in data

def test_audio_normalization_and_diarization(tmp_path):
    raw_wav = str(tmp_path / "raw_test.wav")
    clean_wav = str(tmp_path / "clean_test.wav")
    create_synthetic_wav(raw_wav, duration_sec=3.0)

    # 1. Standardize
    out_path, duration = AudioProcessor.standardize_audio(raw_wav, clean_wav)
    assert os.path.exists(out_path)
    assert duration > 2.5

    # 2. Diarization
    turns = DiarizationService.diarize(clean_wav)
    assert len(turns) >= 1
    assert "speaker" in turns[0]

    # 3. Alignment
    dummy_segments = [
        {"start": 0.0, "end": 1.5, "text": "السلام علیکم، اج کی میٹنگ شروع کرتے ہیں۔"},
        {"start": 1.5, "end": 3.0, "text": "We need to finalize the deployment schedule by Friday."}
    ]
    aligned = DiarizationService.align_speakers_with_transcript(dummy_segments, turns)
    assert len(aligned) == 2
    assert "speaker_label" in aligned[0]
    assert aligned[0]["speaker_label"].startswith("SPEAKER_")

def test_cross_lingual_english_synthesis(monkeypatch):
    dummy_segments = [
        {"start_time": 0.0, "end_time": 2.5, "speaker_label": "SPEAKER_00", "text": "آج ہم نے بائی لنگول ماڈل کو ریویو کیا اور CPU پر ٹیسٹ کیا۔"},
        {"start_time": 2.6, "end_time": 5.0, "speaker_label": "SPEAKER_01", "text": "Action item is assigned to Ali Khan to deploy the Play Store bundle by Friday."}
    ]
    roster = [
        {"name": "Ali Khan", "email": "ali@example.com", "status": "Attended", "speaker_label": "SPEAKER_01"},
        {"name": "Sara Ahmed", "email": "sara@example.com", "status": "Absent", "speaker_label": None}
    ]

    from backend.app.core.config import settings
    from backend.app.models.schemas import MeetingSummaryStructure
    expected = MeetingSummaryStructure(
        executive_summary="The team reviewed the bilingual model.",
        decisions=[{"decision": "Deploy the bundle", "timestamp": "00:02"}],
        action_items=[{"task": "Deploy the bundle", "owner": "Ali Khan", "deadline": "Friday", "timestamp": "00:02"}],
    )
    provider = Mock(return_value=expected)
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    monkeypatch.setattr(LLMSynthesisService, "_synthesize_groq", provider)
    summary = LLMSynthesisService.synthesize_meeting(dummy_segments, roster)
    assert "Ali Khan" in provider.call_args.args[0]
    assert "آج" in provider.call_args.args[0]
    assert summary.executive_summary
    assert len(summary.decisions) > 0
    assert len(summary.action_items) > 0
    # Verify English output
    assert "Not specified" in [a.owner for a in summary.action_items] or any(a.owner for a in summary.action_items)
    for a in summary.action_items:
        assert hasattr(a, "task")
        assert hasattr(a, "owner")
        assert hasattr(a, "deadline")
        assert hasattr(a, "timestamp")

def test_weasyprint_pdf_generation(tmp_path):
    summary_data = {
        "executive_summary": "The executive committee approved the bilingual meeting transcription pipeline with CPU int8 quantization.",
        "topics_discussed": ["ASR Model Benchmark", "Cross-Lingual English Synthesis", "Google Play Deployment"],
        "decisions": [
            {"decision": "Adopt faster-whisper large-v3-turbo on CPU.", "timestamp": "00:15 - 00:45"}
        ],
        "action_items": [
            {"task": "Build signed Android AAB package", "owner": "Ali Khan", "deadline": "Friday 5 PM", "timestamp": "01:20"}
        ],
        "open_questions": ["What is the Play Store closed testing timeline?"]
    }

    participants = [
        {"name": "Ali Khan", "email": "ali@example.com", "status": "Attended", "speaker_label": "SPEAKER_00"},
        {"name": "Sara Ahmed", "email": "sara@example.com", "status": "Absent", "speaker_label": "SPEAKER_01"}
    ]

    pdf_path = PDFGeneratorService.generate_mom_pdf(
        meeting_id="test_meeting_001",
        title="Sprint 10 Bilingual Architecture Review",
        date_str="November 24, 2026 - 10:00 AM",
        summary=summary_data,
        participants=participants,
        speaker_mapping={"SPEAKER_00": "Ali Khan"}
    )

    assert os.path.exists(pdf_path)
    assert os.path.getsize(pdf_path) > 1000  # valid PDF generated

def test_email_dispatcher_templates(tmp_path, monkeypatch):
    sender = Mock(return_value="sent_smtp")
    monkeypatch.setattr(EmailDispatcherService, "_send_email", sender)
    pdf_test_file = str(tmp_path / "test_mom.pdf")
    with open(pdf_test_file, "wb") as f:
        f.write(b"%PDF-1.4 simulated pdf binary content")

    summary_data = {
        "executive_summary": "Sprint review successfully completed in bilingual English and Urdu.",
        "decisions": [{"decision": "Production release set for Friday", "timestamp": "00:45"}],
        "action_items": [{"task": "Prepare release notes", "owner": "Ali Khan", "deadline": "Thursday", "timestamp": "01:10"}]
    }

    participants = [
        {"name": "Ali Khan", "email": "ali@example.com", "status": "Attended"},
        {"name": "Sara Ahmed", "email": "sara@example.com", "status": "Absent"}
    ]

    res = EmailDispatcherService.distribute_meeting_mom(
        meeting_title="Sprint Review",
        summary=summary_data,
        participants=participants,
        pdf_path=pdf_test_file
    )

    assert res["status"] == "completed"
    assert res["attended_sent"] == 1
    assert res["absent_sent"] == 1
    assert res["recipients_count"] == 2
    assert "Thank you for attending" in sender.call_args_list[0].kwargs["html_content"]
    assert "We missed you" in sender.call_args_list[1].kwargs["html_content"]

def test_vector_indexing_and_rag(tmp_path, monkeypatch):
    import numpy as np
    embedder = Mock()
    embedder.encode.side_effect = lambda docs, **kwargs: np.array([
        [float("release" in text.lower()), float("security" in text.lower()), 0.1]
        for text in docs
    ])
    monkeypatch.setattr(VectorStoreService, "get_embedder", lambda: embedder)
    meeting_id = "test_rag_123"
    segments = [
        {"start_time": 0.0, "end_time": 3.0, "speaker_label": "SPEAKER_00", "text": "The release date is scheduled for December 1st."},
        {"start_time": 3.1, "end_time": 6.0, "speaker_label": "SPEAKER_01", "text": "Security review must be concluded before the Play Store launch."}
    ]

    num_chunks = VectorStoreService.index_transcript(meeting_id, segments)
    assert num_chunks > 0

    # The meeting is not persisted in the relational database, so exercise the
    # indexed RAG service directly instead of making an unused API request.
    from backend.app.services.rag_qa import RAGQAService
    answer_res = RAGQAService.answer_question(meeting_id, "When is the release date?")
    assert answer_res.answer
    assert len(answer_res.citations) > 0
    assert "December 1st" in answer_res.citations[0].text or "December" in answer_res.answer


def test_synthesis_without_provider_never_invents_minutes():
    with pytest.raises(RuntimeError, match="synthesis is unavailable"):
        LLMSynthesisService.synthesize_meeting([
            {"start_time": 0, "end_time": 1, "text": "Discuss the catering budget."}
        ])


def test_synthesis_provider_failure_uses_second_provider(monkeypatch):
    from backend.app.core.config import settings
    from backend.app.models.schemas import MeetingSummaryStructure
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-key")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(LLMSynthesisService, "_synthesize_groq", Mock(side_effect=RuntimeError("offline")))
    expected = MeetingSummaryStructure(executive_summary="Budget discussed.")
    monkeypatch.setattr(LLMSynthesisService, "_synthesize_gemini", Mock(return_value=expected))
    assert LLMSynthesisService.synthesize_meeting([]) == expected


@pytest.mark.parametrize("deliveries, expected, sent", [
    (["sent_smtp", "failed_smtp: offline"], "partial", 1),
    (["failed", "failed"], "failed", 0),
    ([], "no_recipients", 0),
])
def test_delivery_counts_only_success(tmp_path, monkeypatch, deliveries, expected, sent):
    pdf = tmp_path / "minutes.pdf"
    pdf.write_bytes(b"%PDF-test")
    monkeypatch.setattr(EmailDispatcherService, "_send_email", Mock(side_effect=deliveries))
    result = EmailDispatcherService.distribute_meeting_mom(
        "Review", {}, [{"name": "Ali", "email": f"person{i}@example.com"} for i in range(len(deliveries))], str(pdf)
    )
    assert result["status"] == expected
    assert result["attended_sent"] == sent


def test_missing_email_credentials_reports_failure():
    result = EmailDispatcherService._send_email("nobody@example.com", "Review", "Text", b"", "x.pdf")
    assert result.startswith("failed")


@pytest.mark.asyncio
async def test_upload_validation_and_safe_filename(monkeypatch):
    from backend.app.core.config import settings
    from backend.app.routes import meetings
    worker = Mock()
    monkeypatch.setattr(meetings, "process_meeting_pipeline", worker)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        for roster in ('not json', '{}', '[{"name":"Ali","email":"invalid"}]'):
            response = await client.post("/api/meetings/upload", data={"title": "Review", "participants": roster}, files={"file": ("test.wav", b"audio")})
            assert response.status_code == 422
        response = await client.post("/api/meetings/upload", data={"title": "Review"}, files={"file": ("test.wav", b"")})
        assert response.status_code == 422
        monkeypatch.setattr(settings, "MAX_UPLOAD_BYTES", 3)
        response = await client.post("/api/meetings/upload", data={"title": "Review"}, files={"file": ("test.wav", b"audio")})
        assert response.status_code == 413
        monkeypatch.setattr(settings, "MAX_UPLOAD_BYTES", 100)
        response = await client.post("/api/meetings/upload", data={"title": "Review"}, files={"file": ("../../outside.wav", b"audio")})
        assert response.status_code == 200
        stored = worker.call_args.args[1]
        assert os.path.dirname(stored) == settings.STORAGE_DIR
        detail = await client.get(f"/api/meetings/{response.json()['id']}")
        assert detail.status_code == 200
        assert detail.json()["status"] == "processing"


def test_pipeline_marks_failed_when_synthesis_unavailable(monkeypatch):
    from backend.app.core.database import SessionLocal
    from backend.app.models.database import Meeting
    from backend.app.routes import meetings
    with SessionLocal() as db:
        db.add(Meeting(id="pipeline-failure", title="Review", status="processing"))
        db.commit()
    monkeypatch.setattr(AudioProcessor, "standardize_audio", Mock())
    monkeypatch.setattr(meetings.TranscriptionService, "transcribe", Mock(return_value=[{"start": 0, "end": 1, "text": "Budget"}]))
    monkeypatch.setattr(DiarizationService, "diarize", Mock(return_value=[]))
    monkeypatch.setattr(VectorStoreService, "index_transcript", Mock())
    meetings.process_meeting_pipeline("pipeline-failure", "unused.wav")
    with SessionLocal() as db:
        meeting = db.get(Meeting, "pipeline-failure")
        assert meeting.status == "failed"
        assert meeting.summary_json is None
        assert meeting.pdf_path is None


def test_failed_distribution_preserves_meeting_status(tmp_path, monkeypatch):
    from backend.app.core.database import SessionLocal
    from backend.app.models.database import Meeting
    from backend.app.models.schemas import DistributeRequest
    from backend.app.routes.meetings import distribute_mom
    pdf = tmp_path / "minutes.pdf"
    pdf.write_bytes(b"%PDF-test")
    monkeypatch.setattr(EmailDispatcherService, "distribute_meeting_mom", Mock(return_value={
        "status": "failed", "recipients_count": 1, "attended_sent": 0,
        "absent_sent": 0, "details": [],
    }))
    with SessionLocal() as db:
        db.add(Meeting(id="delivery-failure", title="Review", status="ready", pdf_path=str(pdf)))
        db.commit()
        result = distribute_mom("delivery-failure", DistributeRequest(), db)
        assert result.status == "failed"
        assert db.get(Meeting, "delivery-failure").status == "ready"
