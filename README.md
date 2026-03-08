# Urban Super Brain

基于 LangGraph 的多模态城市治理智能问数系统（第一版实现骨架）。

## 当前实现范围

- 统一数据模型：十类模态统一为摘要、向量、元数据、溯源字段
- 双通道检索接口：
  - 粗粒度证据检索（摘要/向量/元数据）
  - 细粒度分析入口（原始数据句柄）
- LangGraph 主图节点：
  - 意图识别
  - 任务分解
  - 工具选择
  - Skill 选择
  - Skill 执行（检索与分析）
  - 回答合成
  - 合规审查
  - 自我反思
- Skill 机制（新增）：
  - `SkillRegistry` 统一管理技能
  - 默认内置 `multimodal_retrieval_analysis` skill
  - 预留多模态后端接口，可替换为 MCP/生产检索分析器
- 记忆机制：短期（图状态）+ 长期（内存存储实现）

## 目录

```
src/urban_super_brain/
  main.py
  graph.py
  state.py
  models.py
  config.py
  compliance.py
  memory.py
  reflection.py
  skills/
    base.py
    interfaces.py
    multimodal_retrieval.py
    registry.py
  tools/
    base.py
    retrieval.py
    analysis.py
    registry.py
```

## 快速开始

1. 安装依赖

```bash
uv pip install -e .
```

2. 运行示例

```bash
python -m urban_super_brain.main
```

## 运行流程文档

- Markdown 版：`docs/代码运行流程说明.md`
- HTML 版：`docs/代码运行流程说明.html`

## 下一步建议

- 将 `tools/retrieval.py` 中的内存检索替换为 Milvus + PostgreSQL/pgvector
- 用 MCP Server 替换本地工具调用
- 将 `memory.py` 的长期记忆替换为数据库持久化
- 增加合规规则引擎与审计日志落库
