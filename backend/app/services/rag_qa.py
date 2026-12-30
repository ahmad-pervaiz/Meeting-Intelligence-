import logging
from typing import List, Dict, Any, Literal
from ..core.config import settings
from ..models.schemas import AskQuestionResponse, Citation
from .vector_store import VectorStoreService

logger = logging.getLogger(__name__)

RAG_PROMPT_TEMPLATES = {
    "en": """You are an intelligent corporate meeting assistant.
Answer the user's question accurately in 100% PROFESSIONAL ENGLISH based ONLY on the provided meeting context.
If the answer is not mentioned in the context, clearly state: "This topic was not discussed in the meeting transcript."
Include relevant speaker references and timestamps in your English explanation.

CONTEXT:
{context}

QUESTION:
{question}

PROFESSIONAL ENGLISH ANSWER:""",
    "ur": """آپ ایک ذہین کارپوریٹ میٹنگ اسسٹنٹ ہیں۔
صرف فراہم کردہ میٹنگ کے سیاق و سباق کی بنیاد پر صارف کے سوال کا 100% پروفیشنل اردو میں درست جواب دیں۔
اگر جواب سیاق و سباق میں موجود نہیں، تو واضح طور پر لکھیں: "یہ موضوع میٹنگ کی ٹرانسکرپٹ میں زیر بحث نہیں آیا۔"
اپنی وضاحت میں متعلقہ اسپیکر کے حوالے اور ٹائم اسٹیمپس شامل کریں۔

سیاق و سباق:
{context}

سوال:
{question}

پروفیشنل اردو جواب:""",
}

_NO_MATCH_MESSAGE = {
    "en": "No relevant meeting segments were found for this query.",
    "ur": "اس سوال کے لیے میٹنگ میں کوئی متعلقہ اقتباس نہیں ملا۔",
}

class RAGQAService:
    @classmethod
    def answer_question(cls, meeting_id: str, question: str, language: Literal["en", "ur"] = "en") -> AskQuestionResponse:
        """
        Retrieves relevant transcript chunks and generates a grounded English response with citations.
        """
        matches = VectorStoreService.search(meeting_id, question, top_k=3)
        
        citations = [
            Citation(
                speaker=m["speaker"],
                start_time=m["start_time"],
                end_time=m["end_time"],
                timestamp_str=m["timestamp_str"],
                text=m["text"]
            )
            for m in matches
        ]

        if not matches:
            return AskQuestionResponse(
                answer=_NO_MATCH_MESSAGE.get(language, _NO_MATCH_MESSAGE["en"]),
                citations=[]
            )

        context_blocks = "\n".join([
            f"[{m['timestamp_str']}] {m['speaker']}: {m['text']}"
            for m in matches
        ])

        prompt_template = RAG_PROMPT_TEMPLATES.get(language, RAG_PROMPT_TEMPLATES["en"])

        # 1. Attempt Claude (primary, strongest at bilingual answers)
        if settings.CLAUDE_API_KEY and settings.CLAUDE_API_KEY.strip():
            try:
                import anthropic
                client = anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)
                prompt = prompt_template.format(context=context_blocks, question=question)
                resp = client.messages.create(
                    model=settings.CLAUDE_MODEL,
                    max_tokens=800,
                    messages=[{"role": "user", "content": prompt}],
                )
                answer = "".join(
                    block.text for block in resp.content if getattr(block, "type", "") == "text"
                ).strip()
                return AskQuestionResponse(answer=answer, citations=citations)
            except Exception as e:
                logger.error(f"Claude RAG answer failed: {e}")

        # 2. Attempt Groq LLM
        if settings.GROQ_API_KEY and settings.GROQ_API_KEY.strip():
            try:
                from groq import Groq
                client = Groq(api_key=settings.GROQ_API_KEY)
                prompt = prompt_template.format(context=context_blocks, question=question)
                resp = client.chat.completions.create(
                    model=settings.GROQ_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    max_tokens=600
                )
                answer = resp.choices[0].message.content.strip()
                return AskQuestionResponse(answer=answer, citations=citations)
            except Exception as e:
                logger.error(f"Groq RAG answer failed: {e}")

        # 3. Attempt Gemini LLM
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip():
            try:
                import google.generativeai as genai
                genai.configure(api_key=settings.GEMINI_API_KEY)
                model = genai.GenerativeModel(settings.GEMINI_MODEL)
                prompt = prompt_template.format(context=context_blocks, question=question)
                resp = model.generate_content(prompt)
                answer = resp.text.strip()
                return AskQuestionResponse(answer=answer, citations=citations)
            except Exception as e:
                logger.error(f"Gemini RAG answer failed: {e}")

        # Fallback response grounded directly on top match
        top_match = matches[0]
        answer = (
            f"Based on the meeting transcript at [{top_match['timestamp_str']}], "
            f"{top_match['speaker']} discussed: \"{top_match['text']}\"."
        )
        return AskQuestionResponse(answer=answer, citations=citations)
