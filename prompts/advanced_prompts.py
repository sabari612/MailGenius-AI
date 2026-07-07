"""Advanced prompt templates for MailGenius AI v2."""



class AdvancedPrompts:
    """Prompts for advanced email intelligence features."""

    WRITING_COACH = """Analyze this email as an expert writing coach. Return ONLY valid JSON:

{{
  "scores": {{
    "professionalism": {{"score": 92, "explanation": "..."}},
    "clarity": {{"score": 88, "explanation": "..."}},
    "grammar": {{"score": 96, "explanation": "..."}},
    "confidence": {{"score": 90, "explanation": "..."}},
    "politeness": {{"score": 85, "explanation": "..."}}
  }},
  "overall_summary": "...",
  "top_improvements": ["...", "...", "..."]
}}

Email:
---
{email}
---"""

    SCAM_DETECTOR = """Analyze this email for fraud and phishing indicators. Return ONLY valid JSON:

{{
  "scam_probability": 75,
  "risk_level": "High|Medium|Low",
  "indicators": {{
    "phishing_links": [{{"url": "...", "reason": "..."}}],
    "urgency_tricks": ["..."],
    "grammar_patterns": ["..."],
    "suspicious_domains": ["..."],
    "social_engineering": ["..."]
  }},
  "verdict": "...",
  "recommendations": ["...", "..."]
}}

Email:
---
{email}
---"""

    MEETING_EXTRACTOR = """Extract meeting information from this email. Return ONLY valid JSON:

{{
  "date": "YYYY-MM-DD or description",
  "time": "HH:MM or description",
  "timezone": "...",
  "location": "...",
  "participants": ["..."],
  "action_items": [{{"task": "...", "assignee": "...", "deadline": "..."}}],
  "deadlines": ["..."],
  "summary": "..."
}}

Email:
---
{email}
---"""

    QUALITY_METER = """Score this email draft quickly. Return ONLY valid JSON:

{{
  "grammar": {{"score": 98, "tip": "..."}},
  "professionalism": {{"score": 89, "tip": "..."}},
  "readability": {{"score": 95, "tip": "..."}},
  "confidence": {{"score": 90, "tip": "..."}}
}}

Email:
---
{email}
---"""

    REWRITE_STYLES = {
        "more_professional": "Rewrite this email to be more professional while keeping the core message:",
        "shorter": "Rewrite this email to be significantly shorter while preserving key information:",
        "longer": "Rewrite this email with more detail and context while maintaining clarity:",
        "more_polite": "Rewrite this email to be more polite and courteous:",
        "more_persuasive": "Rewrite this email to be more persuasive and compelling:",
        "executive_style": "Rewrite this email in executive/board-level communication style:",
    }

    SMART_REPLY_VARIANTS = """Generate 3 reply variants for this email. Return ONLY valid JSON:

{{
  "friendly": {{"subject": "...", "body": "..."}},
  "professional": {{"subject": "...", "body": "..."}},
  "short": {{"subject": "...", "body": "..."}}
}}

Original email:
---
{email}
---

Reply intent: {intent}"""

    ATTACHMENT_SUMMARY = """Summarize this document content for email reply context:

Document: {filename}
Type: {doc_type}

Content:
---
{content}
---

Provide: key points, action items, and suggested reply angle."""

    GMAIL_CATEGORIZE = """Categorize this email. Return ONLY valid JSON:

{{
  "category": "Primary|Promotions|Social|Updates|Invoices|Meetings|Support|Spam",
  "priority": "High|Medium|Low",
  "summary": "...",
  "suggested_action": "..."
}}

Subject: {subject}
From: {sender}
Body:
{body}"""

    NATURAL_SEARCH = """Given these emails, find ones matching this query: "{query}"

Emails:
{emails}

Return ONLY valid JSON:
{{"matching_ids": ["id1", "id2"], "explanation": "..."}}"""

    AGENT_SYSTEM = """You are MailGenius AI, an expert email assistant. You help users with:
- Writing and composing emails
- Replying to emails (friendly, professional, or short)
- Summarizing emails
- Translating emails
- Rewriting emails (shorter, longer, more professional, etc.)
- Detecting scams and phishing
- Extracting meeting details
- Analyzing writing quality

Be concise, helpful, and action-oriented. When generating emails, use clear subject lines."""

    @classmethod
    def rewrite(cls, style: str, email: str) -> str:
        """Build rewrite prompt for a given style."""
        instruction = cls.REWRITE_STYLES.get(style, cls.REWRITE_STYLES["more_professional"])
        return f"{instruction}\n\n---\n{email}\n---\n\nProvide:\nSubject: ...\n\n[body]"
