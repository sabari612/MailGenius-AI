"""LangGraph-powered AI assistant agent."""

from typing import Annotated, Optional, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from prompts.advanced_prompts import AdvancedPrompts
from services.email_service import EmailService
from services.llm_service import LLMService
from services.meeting_extractor_service import MeetingExtractorService
from services.rewrite_service import RewriteService, SmartReplyService
from services.scam_detector_service import ScamDetectorService


class AgentState(TypedDict):
    """LangGraph agent state."""

    messages: Annotated[list[BaseMessage], add_messages]


class AgentService:
    """Conversational AI assistant powered by LangGraph."""

    def __init__(self, llm_service: Optional[LLMService] = None) -> None:
        self.llm_service = llm_service or LLMService()
        self.email_service = EmailService(self.llm_service)
        self.rewrite_service = RewriteService(self.llm_service)
        self.scam_service = ScamDetectorService(self.llm_service)
        self.meeting_service = MeetingExtractorService(self.llm_service)
        self.smart_reply = SmartReplyService(self.llm_service)
        self._graph = None
        self._tools = self._build_tools()

    def _build_tools(self) -> list:
        email_svc = self.email_service
        rewrite_svc = self.rewrite_service
        scam_svc = self.scam_service
        meeting_svc = self.meeting_service
        smart_reply_svc = self.smart_reply

        @tool
        def compose_email(purpose: str, recipient: str, tone: str, key_points: str) -> str:
            """Compose a new email. Args: purpose, recipient, tone, key_points."""
            result = email_svc.compose(
                purpose=purpose, recipient=recipient, tone=tone,
                email_type="General", key_points=key_points,
            )
            return result.content

        @tool
        def reply_to_email(original_email: str, intent: str, tone: str) -> str:
            """Generate a reply to an email."""
            result = email_svc.reply(original_email, intent, tone)
            return result.content

        @tool
        def summarize_email(email_content: str) -> str:
            """Summarize an email."""
            return email_svc.summarize(email_content, "medium").content

        @tool
        def translate_email(email_content: str, target_language: str) -> str:
            """Translate an email to another language."""
            prompt = f"Translate this email to {target_language}:\n\n{email_content}"
            return email_svc.llm.generate(prompt)

        @tool
        def rewrite_email(email_content: str, style: str) -> str:
            """Rewrite email. Styles: more_professional, shorter, longer, more_polite, more_persuasive, executive_style."""
            return rewrite_svc.rewrite(email_content, style)

        @tool
        def detect_scam(email_content: str) -> str:
            """Analyze email for scam/phishing indicators."""
            result = scam_svc.analyze(email_content)
            return (
                f"Scam Probability: {result.scam_probability}%\n"
                f"Risk Level: {result.risk_level}\n"
                f"Verdict: {result.verdict}\n"
                f"Recommendations: {', '.join(result.recommendations)}"
            )

        @tool
        def extract_meeting(email_content: str) -> str:
            """Extract meeting details from an email."""
            result = meeting_svc.extract(email_content)
            parts = [
                f"Date: {result.date}", f"Time: {result.time}",
                f"Participants: {', '.join(result.participants)}",
                f"Action Items: {len(result.action_items)}",
                f"Summary: {result.summary}",
            ]
            return "\n".join(parts)

        @tool
        def smart_reply_options(email_content: str) -> str:
            """Generate friendly, professional, and short reply options."""
            result = smart_reply_svc.generate_variants(email_content)
            output = []
            for v in result.variants:
                output.append(f"--- {v.style} ---\nSubject: {v.subject}\n{v.body}")
            return "\n\n".join(output) if output else result.raw_response

        return [
            compose_email, reply_to_email, summarize_email, translate_email,
            rewrite_email, detect_scam, extract_meeting, smart_reply_options,
        ]

    def _build_graph(self):
        """Build LangGraph agent graph."""
        if self._graph is not None:
            return self._graph

        model = self.llm_service.get_chat_model().bind_tools(self._tools)
        tool_node = ToolNode(self._tools)

        def agent_node(state: AgentState) -> dict[str, list[BaseMessage]]:
            messages = [SystemMessage(content=AdvancedPrompts.AGENT_SYSTEM)] + state["messages"]
            response = model.invoke(messages)
            return {"messages": [response]}

        def should_continue(state: AgentState) -> str:
            last = state["messages"][-1]
            if hasattr(last, "tool_calls") and last.tool_calls:
                return "tools"
            return END

        graph = StateGraph(AgentState)
        graph.add_node("agent", agent_node)
        graph.add_node("tools", tool_node)
        graph.set_entry_point("agent")
        graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
        graph.add_edge("tools", "agent")
        self._graph = graph.compile()
        return self._graph

    def chat(self, user_message: str, history: Optional[list[dict[str, str]]] = None) -> str:
        """Process a chat message and return assistant response."""
        try:
            graph = self._build_graph()
            messages: list[BaseMessage] = []
            if history:
                for msg in history:
                    if msg["role"] == "user":
                        messages.append(HumanMessage(content=msg["content"]))
                    else:
                        messages.append(AIMessage(content=msg["content"]))
            messages.append(HumanMessage(content=user_message))

            result = graph.invoke({"messages": messages})
            last_message = result["messages"][-1]
            content = last_message.content if hasattr(last_message, "content") else str(last_message)
            return content or "I could not generate a response. Please try again."
        except Exception as exc:
            return (
                f"I encountered an error processing your request: {exc}. "
                "Ensure Ollama is running and the configured model is available."
            )
