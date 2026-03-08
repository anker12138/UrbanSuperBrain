# 多模态检索分析 Skill 初稿

## 1. 目标

在现有 LangGraph 主流程中引入可插拔 `skill` 层，用于统一编排“多模态证据检索 + 细粒度分析”，并为后续 MCP 接入与生产化后端替换提供稳定接口。

## 2. 当前实现位置

- Skill 抽象：`src/urban_super_brain/skills/base.py`
- Skill 注册中心：`src/urban_super_brain/skills/registry.py`
- 默认 Skill：`src/urban_super_brain/skills/multimodal_retrieval.py`
- 预定义接口：`src/urban_super_brain/skills/interfaces.py`
- 图中节点：`skill_selector`、`skill_runner`

## 3. 执行链路

1. `tool_selector` 根据模态得到候选工具。
2. `skill_selector` 根据 query/intent/modalities 选择 skill。
3. `skill_runner` 调用 skill 执行检索与分析。
4. skill 返回：
   - `evidence`
   - `analysis_results`
   - `selected_tools`
   - `diagnostics`

## 4. 预定义接口（占位）

当前仅定义协议，不绑定具体实现：

```python
class MultimodalEvidenceRetriever(Protocol):
    def retrieve(self, query: str, modalities: list[str], top_k: int) -> list[EvidenceItem]:
        ...

class MultimodalFineAnalyzer(Protocol):
    def analyze(self, request: AnalysisRequest) -> AnalysisResult:
        ...
```

可在下一阶段用以下实现替换：

- 检索层：Milvus + pgvector + metadata filter
- 分析层：视觉分析 MCP、时空分析 MCP、网络分析 MCP
- 统一调度：`MCPToolAdapter`/多后端路由器

## 5. 默认 Skill 策略说明

`multimodal_retrieval_analysis` 当前行为：

- 使用 `coarse_retriever` 执行证据检索
- 使用 `raw_analysis` 对命中证据逐条分析
- 返回技能诊断字段，提示后续可替换为 MCP 实现

评分策略（`score`）包含：

- 模态匹配度
- 意图偏置（traffic/policy/trend）
- 查询关键词偏置（分析/检索/证据/多模态）

## 6. 建议的下一步实现

1. 新增 `MCPMultimodalRetrievalSkill`：通过 `MCPToolAdapter` 执行工具调用。
2. 将 `diagnostics` 扩展为统一审计字段（耗时、调用链、失败重试）。
3. 增加 skill 级别测试：
   - 选择策略测试
   - 空证据回退测试
   - 不同模态组合的工具路由测试
4. 将 skill 配置化（YAML/JSON），支持按城市或场景定制策略。
