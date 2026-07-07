"""AI Assistant chat page powered by LangGraph."""


from components.chat_interface import render_chat_interface
from components.ui_helpers import page_header
from services.agent_service import AgentService
from services.analytics_service import AnalyticsService


def render_assistant_page(
    agent_service: AgentService,
    analytics_service: AnalyticsService,
) -> None:
    """Render the conversational AI assistant."""
    page_header(
        "AI Assistant",
        "One intelligent assistant for all email tasks. Compose, reply, translate, rewrite, and more.",
    )

    def handle_message(prompt: str, history: list[dict[str, str]]) -> str:
        with analytics_service.track("assistant") as ctx:
            response = agent_service.chat(prompt, history)
            ctx["ai_score"] = 85.0
        return response

    render_chat_interface(handle_message, history_key="assistant_chat")
