import json
import logging
from typing import List, Dict, Any, Optional
from ..core.config import settings
from ..models.schemas import MeetingSummaryStructure

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an elite bilingual executive assistant specializing in corporate and technical meeting minutes.
You will be provided with a raw transcript of a meeting conducted in Urdu, English, or a mix of Urdu and English (code-switching).
Your task is to analyze, translate, and synthesize the meeting into 100% PROFESSIONAL ENGLISH.

Output MUST be a valid JSON object matching this schema:
{
  "executive_summary": "Comprehensive 2-4 sentence executive overview in polished professional English.",
  "topics_discussed": ["Topic 1", "Topic 2", ...],
  "decisions": [
    {
      "decision": "Concrete decision in clear English",
      "timestamp": "e.g. 01:15 - 01:45"
    }
  ],
  "action_items": [
    {
      "task": "Specific deliverable in clear English",
      "owner": "Name of person responsible, or 'Not specified'",
      "deadline": "Deadline or date mentioned, or 'Not specified'",
      "timestamp": "e.g. 02:30"
    }
  ],
  "open_questions": ["Unresolved question or pending blocker", ...]
}

CRITICAL RULES:
1. Every piece of output MUST be translated into clean, fluent, professional English. Never include Urdu text in the final JSON.
2. If an action item does not specify an owner or a deadline, you MUST explicitly write "Not specified".
3. Ground all decisions and action items directly in the transcript with accurate timestamps.
4. Output ONLY the raw JSON string without markdown backticks or commentary.
"""

class LLMSynthesisService:
    @classmethod
    def synthesize_meeting(
        cls,
        segments: List[Dict[str, Any]],
        participants_roster: Optional[List[Dict[str, Any]]] = None
    ) -> MeetingSummaryStructure:
        """
        Synthesizes a bilingual meeting transcript into structured English minutes.
        Tries Claude, then Groq, then Gemini. Fails explicitly if all providers reject the request.
        """
        # Format transcript lines
        roster_info = ""
        if participants_roster:
            roster_info = "PARTICIPANTS ROSTER:\n" + "\n".join([
                f"- {p.get('name')} ({p.get('status')})" + (f" [Label: {p.get('speaker_label')}]" if p.get('speaker_label') else "")
                for p in participants_roster
            ]) + "\n\n"

        transcript_text = "\n".join([
            f"[{cls._format_time(s.get('start_time', s.get('start', 0.0)))} - {cls._format_time(s.get('end_time', s.get('end', 0.0)))}] {s.get('speaker_label', s.get('speaker', 'SPEAKER_00'))}: {s.get('text', '')}"
            for s in segments
        ])

        user_content = f"{roster_info}TRANSCRIPT:\n{transcript_text}"

        # 1. Try Claude (primary, highest quality for bilingual synthesis)
        if settings.CLAUDE_API_KEY and settings.CLAUDE_API_KEY.strip():
            try:
                logger.info(f"Synthesizing meeting with Claude API ({settings.CLAUDE_MODEL})...")
                return cls._synthesize_claude(user_content)
            except Exception as e:
                logger.error(f"Claude synthesis failed: {e}. Trying next provider...")

        # 2. Try Groq Free API
        if settings.GROQ_API_KEY and settings.GROQ_API_KEY.strip():
            try:
                logger.info(f"Synthesizing meeting with Groq API ({settings.GROQ_MODEL})...")
                return cls._synthesize_groq(user_content)
            except Exception as e:
                logger.error(f"Groq synthesis failed: {e}. Trying next provider...")

        # 3. Try Gemini Free API
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip():
            try:
                logger.info(f"Synthesizing meeting with Gemini API ({settings.GEMINI_MODEL})...")
                return cls._synthesize_gemini(user_content)
            except Exception as e:
                logger.error(f"Gemini synthesis failed: {e}. No fallback left.")

        raise RuntimeError(
            "English meeting synthesis is unavailable. Configure a working Claude, Groq, or Gemini API key."
        )

    @classmethod
    def _synthesize_claude(cls, user_content: str) -> MeetingSummaryStructure:
        import anthropic
        client = anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)
        # Tool use pins the response to the Pydantic schema - no prose, no fences.
        tool = {
            "name": "record_meeting_summary",
            "description": "Store the professional English meeting minutes.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "executive_summary": {"type": "string"},
                    "topics_discussed": {"type": "array", "items": {"type": "string"}},
                    "decisions": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "decision": {"type": "string"},
                                "timestamp": {"type": "string"},
                            },
                            "required": ["decision", "timestamp"],
                        },
                    },
                    "action_items": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "task": {"type": "string"},
                                "owner": {"type": "string"},
                                "deadline": {"type": "string"},
                                "timestamp": {"type": "string"},
                            },
                            "required": ["task", "owner", "deadline", "timestamp"],
                        },
                    },
                    "open_questions": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["executive_summary", "topics_discussed", "decisions", "action_items", "open_questions"],
            },
        }
        response = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=3000,
            system=SYSTEM_PROMPT,
            tools=[tool],
            tool_choice={"type": "tool", "name": "record_meeting_summary"},
            messages=[{"role": "user", "content": user_content}],
        )
        tool_use = next(block for block in response.content if block.type == "tool_use")
        return MeetingSummaryStructure.model_validate(tool_use.input)

    @classmethod
    def _synthesize_groq(cls, user_content: str) -> MeetingSummaryStructure:
        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content}
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_tokens=2500
        )
        content = response.choices[0].message.content
        data = json.loads(content)
        return MeetingSummaryStructure.model_validate(data)

    @classmethod
    def _synthesize_gemini(cls, user_content: str) -> MeetingSummaryStructure:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            generation_config={"response_mime_type": "application/json"}
        )
        prompt = f"{SYSTEM_PROMPT}\n\n{user_content}"
        response = model.generate_content(prompt)
        content = response.text.strip()
        data = json.loads(content)
        return MeetingSummaryStructure.model_validate(data)

    @staticmethod
    def _format_time(seconds: float) -> str:
        m, s = divmod(int(seconds), 60)
        return f"{m:02d}:{s:02d}"
