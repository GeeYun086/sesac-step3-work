import logging

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain_core.language_models import BaseChatModel
from langgraph.graph.state import CompiledStateGraph

from app.agents.tools import ChatContext, find_schedule, remember_fan, send_photo


def build_agent(model: BaseChatModel) -> CompiledStateGraph:
    logging.getLogger(__name__).info("공용 아이돌 에이전트 생성")
    return create_agent(
        model,
        [find_schedule, remember_fan, send_photo],
        context_schema=ChatContext,
        middleware=[
            ModelCallLimitMiddleware(run_limit=4),
            ToolCallLimitMiddleware(run_limit=5),
            ToolCallLimitMiddleware(tool_name="send_photo", run_limit=1),
            ToolCallLimitMiddleware(tool_name="find_schedule", run_limit=2),
            ToolCallLimitMiddleware(tool_name="remember_fan", run_limit=2),
        ],
    )
