import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import List, Dict, Any, Literal
from ..core.config import settings

logger = logging.getLogger(__name__)

ATTENDED_HTML_TEMPLATE_EN = """<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
  <div style="max-width: 600px; margin: auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 8px;">
    <h2 style="color: #2b6cb0;">Meeting Summary & Follow-Up: {meeting_title}</h2>
    <p>Dear {name},</p>
    <p>Thank you for attending today's meeting. Below is a concise overview of the agreed outcomes and your assigned action items.</p>

    <div style="background-color: #f7fafc; padding: 15px; border-left: 4px solid #3182ce; margin: 15px 0;">
      <h3 style="margin-top: 0; color: #2d3748;">Executive Summary</h3>
      <p style="margin-bottom: 0;">{executive_summary}</p>
    </div>

    <h3>Your Action Items & Deadlines</h3>
    {action_items_html}

    <p style="margin-top: 20px;">The complete executive <strong>Minutes of Meeting (MoM) PDF</strong> is attached for your records.</p>

    <hr style="border: none; border-top: 1px solid #edf2f7; margin: 20px 0;">
    <p style="font-size: 12px; color: #718096;">Generated automatically by Bilingual Meeting Intelligence System.</p>
  </div>
</body>
</html>"""

ABSENT_HTML_TEMPLATE_EN = """<!DOCTYPE html>
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
  <div style="max-width: 600px; margin: auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 8px;">
    <h2 style="color: #c53030;">Meeting Catch-Up Briefing: {meeting_title}</h2>
    <p>Dear {name},</p>
    <p>We missed you at today's meeting. Here is an executive briefing on the key decisions made and upcoming milestones so you stay fully aligned with the team.</p>

    <div style="background-color: #f7fafc; padding: 15px; border-left: 4px solid #e53e3e; margin: 15px 0;">
      <h3 style="margin-top: 0; color: #2d3748;">Executive Summary</h3>
      <p style="margin-bottom: 0;">{executive_summary}</p>
    </div>

    <h3>Key Decisions Finalized</h3>
    {decisions_html}

    <p style="margin-top: 20px;">Please find the complete official <strong>Minutes of Meeting (MoM) PDF</strong> attached to review the full discussions.</p>

    <hr style="border: none; border-top: 1px solid #edf2f7; margin: 20px 0;">
    <p style="font-size: 12px; color: #718096;">Generated automatically by Bilingual Meeting Intelligence System.</p>
  </div>
</body>
</html>"""

ATTENDED_HTML_TEMPLATE_UR = """<!DOCTYPE html>
<html dir="rtl" lang="ur">
<body style="font-family: 'Noto Nastaliq Urdu', 'Jameel Noori Nastaleeq', Arial, sans-serif; line-height: 1.9; color: #333; direction: rtl; text-align: right;">
  <div style="max-width: 600px; margin: auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 8px;">
    <h2 style="color: #2b6cb0;">میٹنگ کا خلاصہ اور فالو اپ: {meeting_title}</h2>
    <p>محترم {name}،</p>
    <p>آج کی میٹنگ میں شرکت کا شکریہ۔ ذیل میں طے شدہ نتائج اور آپ کو تفویض کردہ ایکشن آئٹمز کا مختصر جائزہ موجود ہے۔</p>

    <div style="background-color: #f7fafc; padding: 15px; border-right: 4px solid #3182ce; margin: 15px 0;">
      <h3 style="margin-top: 0; color: #2d3748;">ایگزیکٹو خلاصہ</h3>
      <p style="margin-bottom: 0;">{executive_summary}</p>
    </div>

    <h3>آپ کے ایکشن آئٹمز اور ڈیڈ لائنز</h3>
    {action_items_html}

    <p style="margin-top: 20px;">مکمل ایگزیکٹو <strong>منٹس آف میٹنگ (MoM) PDF</strong> آپ کے ریکارڈ کے لیے منسلک ہے۔</p>

    <hr style="border: none; border-top: 1px solid #edf2f7; margin: 20px 0;">
    <p style="font-size: 12px; color: #718096;">Bilingual Meeting Intelligence System کی جانب سے خودکار طور پر تیار کیا گیا۔</p>
  </div>
</body>
</html>"""

ABSENT_HTML_TEMPLATE_UR = """<!DOCTYPE html>
<html dir="rtl" lang="ur">
<body style="font-family: 'Noto Nastaliq Urdu', 'Jameel Noori Nastaleeq', Arial, sans-serif; line-height: 1.9; color: #333; direction: rtl; text-align: right;">
  <div style="max-width: 600px; margin: auto; padding: 20px; border: 1px solid #e2e8f0; border-radius: 8px;">
    <h2 style="color: #c53030;">میٹنگ کیچ اپ بریفنگ: {meeting_title}</h2>
    <p>محترم {name}،</p>
    <p>ہمیں آج کی میٹنگ میں آپ کی کمی محسوس ہوئی۔ ذیل میں اہم فیصلوں اور آنے والے سنگِ میل کا ایگزیکٹو خلاصہ ہے تاکہ آپ ٹیم کے ساتھ مکمل ہم آہنگ رہیں۔</p>

    <div style="background-color: #f7fafc; padding: 15px; border-right: 4px solid #e53e3e; margin: 15px 0;">
      <h3 style="margin-top: 0; color: #2d3748;">ایگزیکٹو خلاصہ</h3>
      <p style="margin-bottom: 0;">{executive_summary}</p>
    </div>

    <h3>اہم طے شدہ فیصلے</h3>
    {decisions_html}

    <p style="margin-top: 20px;">تفصیلی گفتگو کا جائزہ لینے کے لیے باقاعدہ <strong>منٹس آف میٹنگ (MoM) PDF</strong> منسلک ہے۔</p>

    <hr style="border: none; border-top: 1px solid #edf2f7; margin: 20px 0;">
    <p style="font-size: 12px; color: #718096;">Bilingual Meeting Intelligence System کی جانب سے خودکار طور پر تیار کیا گیا۔</p>
  </div>
</body>
</html>"""

_ATTENDED_SUBJECTS = {
    "en": "Meeting Minutes & Action Items: {title}",
    "ur": "میٹنگ منٹس اور ایکشن آئٹمز: {title}",
}
_ABSENT_SUBJECTS = {
    "en": "Catch-Up Briefing: {title}",
    "ur": "کیچ اپ بریفنگ: {title}",
}
_NO_ACTIONS_LINE = {
    "en": "<p>No specific action items assigned to you.</p>",
    "ur": "<p>آپ کے لیے کوئی مخصوص ایکشن آئٹم تفویض نہیں کیا گیا۔</p>",
}
_NO_DECISIONS_LINE = {
    "en": "<p>Please refer to the attached PDF for comprehensive discussion notes.</p>",
    "ur": "<p>تفصیلی گفتگو کے نوٹس کے لیے منسلکہ PDF دیکھیں۔</p>",
}
_ORGANIZER_NOTE = {
    "en": "<em>Note from Organizer:</em>",
    "ur": "<em>منتظم کی جانب سے نوٹ:</em>",
}

class EmailDispatcherService:
    @classmethod
    def distribute_meeting_mom(
        cls,
        meeting_title: str,
        summary: Dict[str, Any],
        participants: List[Dict[str, Any]],
        pdf_path: str,
        custom_message: str = None,
        language: Literal["en", "ur"] = "en",
        additional_recipients: List[str] = None,
    ) -> Dict[str, Any]:
        """
        Distributes tailored emails with attached PDF to all participants plus any
        ad-hoc addresses passed via additional_recipients. Picks Urdu or English
        templates based on `language`. Uses Resend if configured, otherwise Gmail
        SMTP, otherwise reports failure for that recipient.
        """
        results = []
        attended_count = 0
        absent_count = 0

        # Read PDF binary
        pdf_bytes = b""
        pdf_name = os.path.basename(pdf_path)
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
        else:
            logger.warning(f"PDF file not found at {pdf_path}. Email will be dispatched without attachment.")

        # Merge the stored roster with any ad-hoc recipients the caller supplied.
        # Ad-hoc addresses are treated as 'Attended' so they receive the full
        # minutes rather than the lighter catch-up template. Duplicates against
        # the roster are de-duplicated case-insensitively.
        existing_emails = {(p.get("email") or "").strip().lower() for p in participants if p.get("email")}
        full_roster = list(participants)
        for raw_email in (additional_recipients or []):
            normalised = (raw_email or "").strip()
            if not normalised or normalised.lower() in existing_emails:
                continue
            existing_emails.add(normalised.lower())
            full_roster.append({"name": normalised.split("@")[0], "email": normalised, "status": "Attended"})

        for p in full_roster:
            name = p.get("name", "Colleague")
            email = p.get("email")
            status = p.get("status", "Attended")

            if not email:
                continue

            if status == "Attended":
                subject = _ATTENDED_SUBJECTS[language].format(title=meeting_title)
                html_body = cls._build_attended_email(name, meeting_title, summary, custom_message, language)
            else:
                subject = _ABSENT_SUBJECTS[language].format(title=meeting_title)
                html_body = cls._build_absent_email(name, meeting_title, summary, custom_message, language)

            send_status = cls._send_email(
                to_email=email,
                subject=subject,
                html_content=html_body,
                pdf_bytes=pdf_bytes,
                pdf_name=pdf_name
            )
            if send_status in {"sent_resend", "sent_smtp"}:
                if status == "Attended":
                    attended_count += 1
                else:
                    absent_count += 1
            results.append({
                "recipient": email,
                "name": name,
                "status": status,
                "delivery": send_status
            })

        sent_count = attended_count + absent_count
        delivery_status = (
            "completed" if results and sent_count == len(results)
            else "partial" if sent_count
            else "failed" if results
            else "no_recipients"
        )
        return {
            "status": delivery_status,
            "recipients_count": len(results),
            "attended_sent": attended_count,
            "absent_sent": absent_count,
            "details": results
        }

    @classmethod
    def _build_attended_email(cls, name: str, title: str, summary: Dict[str, Any], custom_msg: str = None, language: str = "en") -> str:
        language = language if language in {"en", "ur"} else "en"
        template = ATTENDED_HTML_TEMPLATE_UR if language == "ur" else ATTENDED_HTML_TEMPLATE_EN
        exec_sum = summary.get("executive_summary", "")
        action_items = summary.get("action_items", [])

        # Filter action items for this participant if name matches
        relevant_actions = [a for a in action_items if name.lower() in a.get("owner", "").lower()]

        if relevant_actions:
            items_list = "".join([
                f"<li><strong>{a.get('task')}</strong> — Owner: {a.get('owner')} | Deadline: {a.get('deadline')}</li>"
                for a in relevant_actions
            ])
            action_html = f"<ul style='padding-inline-start: 20px;'>{items_list}</ul>"
        else:
            action_html = _NO_ACTIONS_LINE[language]

        if custom_msg:
            exec_sum = f"{_ORGANIZER_NOTE[language]} {custom_msg}<br><br>{exec_sum}"

        return template.format(
            name=name,
            meeting_title=title,
            executive_summary=exec_sum,
            action_items_html=action_html,
        )

    @classmethod
    def _build_absent_email(cls, name: str, title: str, summary: Dict[str, Any], custom_msg: str = None, language: str = "en") -> str:
        language = language if language in {"en", "ur"} else "en"
        template = ABSENT_HTML_TEMPLATE_UR if language == "ur" else ABSENT_HTML_TEMPLATE_EN
        exec_sum = summary.get("executive_summary", "")
        decisions = summary.get("decisions", [])

        if decisions:
            items_list = "".join([
                f"<li><strong>{d.get('decision')}</strong> <span style='color: #718096; font-size: 11px;'>[{d.get('timestamp')}]</span></li>"
                for d in decisions
            ])
            decisions_html = f"<ul style='padding-inline-start: 20px;'>{items_list}</ul>"
        else:
            decisions_html = _NO_DECISIONS_LINE[language]

        if custom_msg:
            exec_sum = f"{_ORGANIZER_NOTE[language]} {custom_msg}<br><br>{exec_sum}"

        return template.format(
            name=name,
            meeting_title=title,
            executive_summary=exec_sum,
            decisions_html=decisions_html,
        )

    @classmethod
    def _send_email(cls, to_email: str, subject: str, html_content: str, pdf_bytes: bytes, pdf_name: str) -> str:
        # 1. Resend API
        if settings.RESEND_API_KEY and settings.RESEND_API_KEY.strip():
            try:
                import resend
                resend.api_key = settings.RESEND_API_KEY
                attachments = []
                if pdf_bytes:
                    attachments.append({
                        "filename": pdf_name,
                        "content": list(pdf_bytes)
                    })
                
                params = {
                    "from": settings.EMAIL_FROM,
                    "to": [to_email],
                    "subject": subject,
                    "html": html_content,
                    "attachments": attachments
                }
                resend.Emails.send(params)
                logger.info(f"Email sent to {to_email} via Resend API")
                return "sent_resend"
            except Exception as e:
                logger.error(f"Resend dispatch error: {e}. Attempting SMTP fallback...")

        # 2. SMTP Fallback
        if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
            try:
                msg = MIMEMultipart()
                msg["From"] = settings.SMTP_USERNAME
                msg["To"] = to_email
                msg["Subject"] = subject
                msg.attach(MIMEText(html_content, "html"))

                if pdf_bytes:
                    part = MIMEApplication(pdf_bytes, Name=pdf_name)
                    part["Content-Disposition"] = f'attachment; filename="{pdf_name}"'
                    msg.attach(part)

                with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
                    if settings.SMTP_USE_TLS:
                        server.starttls()
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                    server.send_message(msg)

                logger.info(f"Email sent to {to_email} via SMTP")
                return "sent_smtp"
            except Exception as e:
                logger.error(f"SMTP dispatch error: {e}")
                return f"failed_smtp: {str(e)}"

        return "failed: no email provider available"
