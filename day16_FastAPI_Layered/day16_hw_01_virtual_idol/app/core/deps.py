from typing import Annotated

from fastapi import Depends
from langchain_upstage import ChatUpstage
from langgraph.graph.state import CompiledStateGraph

from app.agents.idol_agent import build_agent
from app.core.config import Settings


def get_settings() -> Settings:
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings, scope="lifespan")]


def get_model(settings: SettingsDep) -> ChatUpstage:
    if not settings.upstage_api_key:
        raise RuntimeError("UPSTAGE_API_KEY 설정이 필요합니다.")
    return ChatUpstage(
        model="solar-mini-4-5",
        api_key=settings.upstage_api_key,
        base_url="https://api.upstage.ai/v1",
        temperature=0,
        max_retries=1,
        timeout=45,
    )


ModelDep = Annotated[ChatUpstage, Depends(get_model, scope="lifespan")]


def get_agent(model: ModelDep) -> CompiledStateGraph:
    return build_agent(model)


AgentDep = Annotated[CompiledStateGraph, Depends(get_agent, scope="lifespan")]
