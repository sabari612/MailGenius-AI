"""Prompt templates for email operations."""


class EmailPrompts:
    """Centralized prompt templates for email operations."""

    SYSTEM_PROMPT = (
        "You are MailGenius AI, an expert email writing assistant. "
        "You write clear, effective, and contextually appropriate emails. "
        "Always respond with well-structured email content. "
        "Do not include markdown formatting unless explicitly requested."
    )

    @staticmethod
    def compose_email(
        purpose: str,
        recipient: str,
        tone: str,
        email_type: str,
        key_points: str,
        additional_context: str = "",
    ) -> str:
        """Generate prompt for composing a new email."""
        context_block = f"\nAdditional Context:\n{additional_context}" if additional_context else ""
        return (
            f"Compose a professional email with the following requirements:\n\n"
            f"Purpose: {purpose}\n"
            f"Recipient: {recipient}\n"
            f"Tone: {tone}\n"
            f"Email Type: {email_type}\n"
            f"Key Points to Include:\n{key_points}"
            f"{context_block}\n\n"
            "Provide the email in this exact format:\n"
            "Subject: [subject line]\n\n"
            "[email body]\n\n"
            "Make it concise, actionable, and appropriate for the specified tone."
        )

    @staticmethod
    def smart_reply(
        original_email: str,
        reply_intent: str,
        tone: str,
        sender_name: str = "",
    ) -> str:
        """Generate prompt for smart reply."""
        sender_block = f"\nReply as: {sender_name}" if sender_name else ""
        return (
            f"Write a reply to the following email:\n\n"
            f"--- Original Email ---\n{original_email}\n--- End ---\n\n"
            f"Reply Intent: {reply_intent}\n"
            f"Tone: {tone}"
            f"{sender_block}\n\n"
            "Provide the reply in this exact format:\n"
            "Subject: Re: [subject line]\n\n"
            "[reply body]"
        )

    @staticmethod
    def summarize_email(email_content: str, summary_length: str = "medium") -> str:
        """Generate prompt for email summarization."""
        length_guide = {
            "short": "2-3 bullet points",
            "medium": "4-6 bullet points with key action items",
            "long": "detailed paragraph summary with all key points",
        }
        guide = length_guide.get(summary_length, length_guide["medium"])
        return (
            f"Summarize the following email in {guide}:\n\n"
            f"--- Email ---\n{email_content}\n--- End ---\n\n"
            "Include:\n"
            "- Main purpose\n"
            "- Key points\n"
            "- Action items (if any)\n"
            "- Deadlines (if mentioned)"
        )

    @staticmethod
    def analyze_tone(email_content: str) -> str:
        """Generate prompt for tone and sentiment analysis."""
        return (
            f"Analyze the tone and sentiment of the following email:\n\n"
            f"--- Email ---\n{email_content}\n--- End ---\n\n"
            "Provide analysis in this format:\n"
            "Overall Tone: [tone]\n"
            "Sentiment: [positive/neutral/negative/mixed]\n"
            "Formality Level: [formal/semi-formal/casual]\n"
            "Clarity Score: [1-10]\n"
            "Professionalism Score: [1-10]\n\n"
            "Strengths:\n- [strength 1]\n- [strength 2]\n\n"
            "Areas for Improvement:\n- [improvement 1]\n- [improvement 2]\n\n"
            "Suggested Tone Adjustments:\n[recommendations]"
        )

    @staticmethod
    def improve_email(email_content: str, target_tone: str) -> str:
        """Generate prompt for email improvement."""
        return (
            f"Improve the following email while maintaining its core message. "
            f"Target tone: {target_tone}\n\n"
            f"--- Original Email ---\n{email_content}\n--- End ---\n\n"
            "Provide the improved email in this format:\n"
            "Subject: [subject line]\n\n"
            "[improved body]\n\n"
            "Also list 3 key improvements made at the end under 'Improvements Made:'"
        )

    @staticmethod
    def extract_action_items(email_content: str) -> str:
        """Generate prompt for extracting action items."""
        return (
            f"Extract all action items from the following email:\n\n"
            f"--- Email ---\n{email_content}\n--- End ---\n\n"
            "List each action item with:\n"
            "- Task description\n"
            "- Assigned to (if mentioned)\n"
            "- Deadline (if mentioned)\n"
            "- Priority (High/Medium/Low)"
        )

    @staticmethod
    def generate_subject_lines(email_body: str, count: int = 5) -> str:
        """Generate prompt for subject line suggestions."""
        return (
            f"Generate {count} compelling subject lines for the following email:\n\n"
            f"--- Email Body ---\n{email_body}\n--- End ---\n\n"
            "Provide numbered subject lines, ranked from most to least effective."
        )
