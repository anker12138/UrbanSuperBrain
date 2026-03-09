from __future__ import annotations

from dataclasses import dataclass

from langgraph.graph import END, START, StateGraph

from .compliance import ComplianceGuard
from .config import ALL_MODALITIES, AgentSettings
from .memory import MemoryManager
from .reflection import ReflectionEngine
from .skills import MultimodalRetrievalAnalysisSkill, SkillContext, SkillRegistry
from .state import AgentState
from .tools import CoarseRetriever, RawAnalysisTool, ToolRegistry
from .tools.retrieval import build_demo_records
from .tools.retrieval import VectorRetriever
from .subagents import SkillDispatcher


def _route_intent(state: AgentState) -> AgentState:
    query = state["query"]
    intent = "trend_analysis"
    if "政策" in query:
        intent = "policy_lookup"
    elif "拥堵" in query or "流量" in query:
        intent = "traffic_diagnosis"
    state["intent"] = intent
    return state


def _decompose_tasks(state: AgentState) -> AgentState:
    intent = state.get("intent", "trend_analysis")
    query = state["query"]

    subtasks = [
        {"id": "s1", "name": "evidence_retrieval", "depends_on": []},
        {"id": "s2", "name": "analysis", "depends_on": ["s1"]},
        {"id": "s3", "name": "synthesis", "depends_on": ["s2"]},
    ]

    selected_modalities = ["policy_regulation", "traffic_flow", "video_surveillance"]
    if intent == "policy_lookup":
        selected_modalities = ["policy_regulation", "statistical_yearbook"]
    elif "网络" in query:
        selected_modalities = ["network_traffic", "social_network"]

    state["subtasks"] = subtasks
    state["selected_modalities"] = selected_modalities
    return state


@dataclass(slots=True)
class RuntimeContext:
    settings: AgentSettings
    registry: ToolRegistry
    skill_registry: SkillRegistry
    memory: MemoryManager
    compliance_guard: ComplianceGuard
    reflection_engine: ReflectionEngine


def _select_tools(state: AgentState, runtime: RuntimeContext) -> AgentState:
    selected_modalities = state.get("selected_modalities", list(ALL_MODALITIES))
    state["selected_tools"] = runtime.registry.select_tools(selected_modalities)
    return state


def _select_skill(state: AgentState, runtime: RuntimeContext) -> AgentState:
    selected_modalities = state.get("selected_modalities", list(ALL_MODALITIES))
    skill_name = runtime.skill_registry.choose(
        query=state["query"],
        intent=state.get("intent", "trend_analysis"),
        selected_modalities=selected_modalities,
    )
    state["selected_skill"] = skill_name
    return state


def _run_skill(state: AgentState, runtime: RuntimeContext) -> AgentState:
    selected_modalities = state.get("selected_modalities", list(ALL_MODALITIES))
    skill_name = state.get("selected_skill")

    if not skill_name:
        state["evidence"] = []
        state["analysis_results"] = []
        state["skill_diagnostics"] = {
            "skill_type": "none",
            "hint": "No skill selected by registry.",
        }
        return state

    skill = runtime.skill_registry.get(skill_name)
    dispatcher = getattr(runtime, "skill_dispatcher", None)
    if dispatcher is None:
        dispatcher = SkillDispatcher()

    result = dispatcher.dispatch(
        skill_name=skill_name,
        skill=skill,
        query=state["query"],
        selected_modalities=selected_modalities,
        runtime=runtime,
    )

    state["evidence"] = result.evidence
    state["analysis_results"] = result.analysis_results
    state["skill_diagnostics"] = result.diagnostics

    # Include skill-defined tool set while keeping preselected tools for traceability.
    preselected_tools = set(state.get("selected_tools", []))
    preselected_tools.update(result.selected_tools)
    state["selected_tools"] = sorted(preselected_tools)
    return state


def _synthesize_answer(state: AgentState) -> AgentState:
    evidence = state.get("evidence", [])
    analysis = state.get("analysis_results", [])

    if not evidence:
        state["answer"] = "未检索到足够证据，请扩大检索范围或补充数据。"
        return state

    snippets = [f"[{idx+1}] {item.summary}" for idx, item in enumerate(evidence)]
    analysis_lines = [f"- {item.modality}: {item.findings}" for item in analysis]
    answer = (
        "基于多模态证据的分析结论如下：\n"
        + "\n".join(snippets)
        + "\n\n细粒度分析：\n"
        + "\n".join(analysis_lines)
    )
    state["answer"] = answer
    return state


def _compliance_review(state: AgentState, runtime: RuntimeContext) -> AgentState:
    decision = runtime.compliance_guard.review_text(state.get("answer", ""))
    state["compliance"] = decision
    warnings = state.get("warnings", [])

    if not decision.is_allowed and decision.action == "block":
        state["answer"] = "输出内容触发高风险合规规则，已拦截。"
        warnings.append("high_risk_blocked")
    elif decision.masked_text and decision.action == "mask":
        state["answer"] = decision.masked_text
        warnings.append("medium_risk_masked")
    elif decision.action == "warn":
        warnings.append("low_risk_warned")

    state["warnings"] = warnings
    return state


def _reflection_and_memory(state: AgentState, runtime: RuntimeContext) -> AgentState:
    reflection = runtime.reflection_engine.evaluate(
        query=state["query"],
        answer=state.get("answer", ""),
        selected_tools=state.get("selected_tools", []),
        evidence_count=len(state.get("evidence", [])),
        warnings=state.get("warnings", []),
    )
    state["metrics"] = reflection

    runtime.memory.write(
        {
            "user_id": state.get("user_id", "anonymous"),
            "session_id": state.get("session_id", "default"),
            "query": state["query"],
            "answer": state.get("answer", ""),
            "selected_tools": state.get("selected_tools", []),
            "metrics": reflection,
        }
    )
    return state


def build_agent_graph(settings: AgentSettings | None = None):
    runtime_settings = settings or AgentSettings()
    registry = ToolRegistry()
    registry.register(
        "coarse_retriever",
        CoarseRetriever(records=build_demo_records()),
        modalities=list(ALL_MODALITIES),
    )
    registry.register(
        "vector_retriever",
        VectorRetriever(records=build_demo_records()),
        modalities=list(ALL_MODALITIES),
    )
    registry.register(
        "raw_analysis",
        RawAnalysisTool(),
        modalities=list(ALL_MODALITIES),
    )

    skill_registry = SkillRegistry()
    skill_registry.register(MultimodalRetrievalAnalysisSkill())

    runtime = RuntimeContext(
        settings=runtime_settings,
        registry=registry,
        skill_registry=skill_registry,
        memory=MemoryManager(),
        compliance_guard=ComplianceGuard(runtime_settings.compliance),
        reflection_engine=ReflectionEngine(),
    )
    # attach a local synchronous skill dispatcher (MVP)
    runtime.skill_dispatcher = SkillDispatcher()

    graph = StateGraph(AgentState)
    graph.add_node("intent_router", _route_intent)
    graph.add_node("task_decomposer", _decompose_tasks)
    graph.add_node("tool_selector", lambda state: _select_tools(state, runtime))
    graph.add_node("skill_selector", lambda state: _select_skill(state, runtime))
    graph.add_node("skill_runner", lambda state: _run_skill(state, runtime))
    graph.add_node("synthesizer", _synthesize_answer)
    graph.add_node("compliance", lambda state: _compliance_review(state, runtime))
    graph.add_node("reflection", lambda state: _reflection_and_memory(state, runtime))

    graph.add_edge(START, "intent_router")
    graph.add_edge("intent_router", "task_decomposer")
    graph.add_edge("task_decomposer", "tool_selector")
    graph.add_edge("tool_selector", "skill_selector")
    graph.add_edge("skill_selector", "skill_runner")
    graph.add_edge("skill_runner", "synthesizer")
    graph.add_edge("synthesizer", "compliance")
    graph.add_edge("compliance", "reflection")
    graph.add_edge("reflection", END)

    return graph.compile()
