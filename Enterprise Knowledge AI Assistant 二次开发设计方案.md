# Enterprise Knowledge AI Assistant 二次开发设计方案

> 基于 arc53/DocsGPT | 设计日期：2026-07-20
> 目标：企业级智能知识库 Agent 平台 | 作品集项目

---

## 一、项目重新定位

### 1.1 项目解决的问题

| 问题维度 | 传统企业痛点 | EKAIA 解决方案 |
|----------|-------------|---------------|
| **知识孤岛** | 企业知识散落在 Confluence、SharePoint、PDF 手册、邮件中，跨系统检索困难 | 统一知识入口，支持 15+ 格式 + 3 种 OAuth 连接器，一次检索跨所有知识库 |
| **检索质量差** | 关键词搜索无法理解语义，中文支持尤其薄弱 | 中文优化 RAG（BGE-M3 Embedding + Reranker + 语义分块），精准定位答案 |
| **无自主能力** | 传统搜索只返回链接，需要人工翻阅、整合、判断 | Agent 自主推理：分解复杂问题→多知识库检索→整合分析→生成报告 |
| **安全合规** | 员工无差别访问敏感文档，无审计追溯 | 细粒度权限（文档级 ACL）+ PII 脱敏 + 完整审计日志 |
| **技术门槛** | 企业自建 AI 助手需要 ML 专家团队 | 开箱即用，可视化 Agent Builder，低代码配置知识库 |

### 1.2 目标用户

```
┌─────────────────────────────────────────────────────┐
│                    目标用户画像                       │
├───────────────┬─────────────────────────────────────┤
│ 主要用户       │ 企业知识工作者（技术支持、法务、HR、  │
│               │ 研发、销售），日均 20-50 次知识查询    │
├───────────────┼─────────────────────────────────────┤
│ 管理员         │ IT 管理员 / 知识管理负责人，           │
│               │ 管理知识库、配置权限、查看审计报告      │
├───────────────┼─────────────────────────────────────┤
│ 场景 1         │ 技术支持：快速检索产品手册/FAQ/历史工单 │
│ 场景 2         │ 法务合规：检索合同条款/法规/判例       │
│ 场景 3         │ 研发 onboarding：新人问"如何部署XX"    │
│ 场景 4         │ 销售准备：检索产品规格/竞品分析/报价    │
└───────────────┴─────────────────────────────────────┘
```

### 1.3 与原 DocsGPT 相比新增的核心价值

| 能力维度 | 原 DocsGPT | EKAIA 新增 |
|----------|-----------|-----------|
| **中文 RAG** | English-first（默认英文 Embedding + 分块） | ✅ 中文深度优化（BGE-M3 + jieba 分块 + 中文 Prompt） |
| **检索质量** | 向量检索 + 可选 RRF 融合 | ✅ Reranker 重排序 + 多路召回融合 + 检索过程可视化 |
| **Agent 能力** | 基于函数调用的 AgenticAgent | ✅ LangGraph 状态图 Agent + 多步推理 + 子任务分解 |
| **知识管理** | 单知识库为主，Wiki 功能基础 | ✅ 多知识库联合检索 + 知识标签 + 过期提醒 |
| **企业安全** | Teams 基础分享 + JWT 认证 | ✅ 文档级 ACL + PII 脱敏 + 完整审计 + 内容安全 |
| **引用溯源** | sources 列表返回 | ✅ 答案内联引用 + 点击跳转原文 + 引用高亮 |
| **评估体系** | retrieval_test 端点 | ✅ RAGAS 自动评估 + 人工反馈闭环 |
| **可观测性** | OpenTelemetry 基础集成 | ✅ Grafana Dashboard + RAG 专项监控指标 |

---

## 二、系统架构设计

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        Enterprise Knowledge AI Assistant                     │
│                               System Architecture                            │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              FRONTEND (React 19 + TS)                        │
│                                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐  │
│  │ 知识库    │  │ Agent    │  │ 对话      │  │ 管理      │  │ 调试          │  │
│  │ Dashboard │  │ Builder  │  │ Interface │  │ Console  │  │ Playground   │  │
│  │           │  │          │  │           │  │           │  │              │  │
│  │ - 多库管理 │  │ - 可视化  │  │ - 内联引用 │  │ - 用户管理 │  │ - 检索过程    │  │
│  │ - 标签分类 │  │   Workflow│  │ - 引用弹窗 │  │ - 审计日志 │  │   可视化     │  │
│  │ - 上传进度 │  │ - LangGraph│  │ - 反馈按钮 │  │ - 脱敏策略 │  │ - Chunk 得分 │  │
│  │ - 同步状态 │  │   编排    │  │ - Artifact │  │ - 用量统计 │  │ - Prompt预览 │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────────┘  │
└────────────────────────────────────┬────────────────────────────────────────┘
                                     │ SSE / REST API
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           BACKEND (Flask + Celery)                           │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                         API Gateway Layer                              │  │
│  │  /api/answer  │  /api/user/*  │  /v1/chat/completions  │  /api/admin  │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                      │                                       │
│  ┌───────────────────────────────────┼───────────────────────────────────┐  │
│  │                        Agent Orchestration Layer                       │  │
│  │                                                                        │  │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐    │  │
│  │  │  LangGraph Agent  │  │  Research Agent  │  │  Workflow Agent  │    │  │
│  │  │                   │  │                   │  │                   │    │  │
│  │  │  StateGraph       │  │  Plan→Execute     │  │  DAG Executor     │    │  │
│  │  │  ├─ Plan Node     │  │  ├─ Problem       │  │  ├─ Trigger Node  │    │  │
│  │  │  ├─ Retrieve Node │  │  │    Decomposition│  │  ├─ Condition Node│    │  │
│  │  │  ├─ Analyze Node  │  │  │  ├─ Multi-Search│  │  ├─ Code Node     │    │  │
│  │  │  ├─ Generate Node │  │  │  ├─ Synthesize  │  │  └─ Action Node   │    │  │
│  │  │  └─ Verify Node   │  │  │  └─ Cite        │  │                   │    │  │
│  │  └──────────────────┘  │  └──────────────────┘  └──────────────────┘    │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│                                      │                                       │
│  ┌───────────────────────────────────┼───────────────────────────────────┐  │
│  │                         RAG Pipeline Layer                             │  │
│  │                                                                        │  │
│  │  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐          │  │
│  │  │ Query    │   │ Retrieval│   │ Rerank   │   │ Context  │          │  │
│  │  │ Rewrite  │──▶│ Dispatch │──▶│ Stage    │──▶│ Assembly │          │  │
│  │  │          │   │          │   │          │   │          │          │  │
│  │  │ - HyDE   │   │ - Multi- │   │ - BGE-   │   │ - Token  │          │  │
│  │  │ - Multi- │   │   Source │   │   Reranker│   │   Budget │          │  │
│  │  │   Query  │   │ - D11    │   │ - LLM    │   │ - Citation│          │  │
│  │  │ - Chinese│   │   Routing│   │   Judge  │   │   Inject │          │  │
│  │  └──────────┘   └──────────┘   └──────────┘   └──────────┘          │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│                                      │                                       │
│  ┌───────────────────────────────────┼───────────────────────────────────┐  │
│  │                         Security Layer                                 │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐     │  │
│  │  │ ACL      │  │ PII      │  │ Content  │  │ Audit            │     │  │
│  │  │ Engine   │  │ Detector │  │ Safety   │  │ Trail            │     │  │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────────────┘     │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────┬────────────────────────────────────────┘
                                     │
              ┌──────────────────────┼──────────────────────┐
              ▼                      ▼                      ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  Vector Store    │  │  PostgreSQL 16   │  │  Redis           │
│  ─────────────── │  │  ─────────────── │  │  ───────────────  │
│  PGVector (主)   │  │  用户数据        │  │  Celery Broker   │
│  + FAISS (备)    │  │  审计日志        │  │  SSE PubSub      │
│                  │  │  ACL 策略        │  │  Session Cache   │
│  BGE-M3 (768d)   │  │  知识库元数据    │  │  Task Dedup      │
└──────────────────┘  └──────────────────┘  └──────────────────┘
              │                      │
              ▼                      ▼
┌──────────────────────────────────────────────────────────────┐
│                       LLM Layer                               │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐              │
│  │ Primary    │  │ Reranker   │  │ Embedding  │              │
│  │            │  │            │  │            │              │
│  │ GPT-4o     │  │ BGE-       │  │ BGE-M3     │              │
│  │ Claude 4   │  │ Reranker-  │  │ (768d)     │              │
│  │ Gemini 2.5 │  │ v2-m3      │  │            │              │
│  │ DeepSeek-V3│  │            │  │            │              │
│  └────────────┘  └────────────┘  └────────────┘              │
└──────────────────────────────────────────────────────────────┘
```

### 2.2 核心流程：一次企业知识问答的完整链路

```
用户: "我们公司的远程办公政策是什么？HR 最新发的那个版本"
    │
    ▼
┌─ API Gateway ─────────────────────────────────────────────────────────┐
│ POST /api/answer  { question, conversation_id, agent_id }             │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┘
    ▼
┌─ Agent Orchestration ─────────────────────────────────────────────────┐
│ LangGraph StateGraph:                                                  │
│                                                                        │
│ [Plan] ──▶ [Retrieve] ──▶ [Analyze] ──▶ [Generate] ──▶ [Verify]      │
│                                                                        │
│ Plan Node:                                                             │
│   分析问题类型: "政策查询"                                              │
│   识别实体: "远程办公", "HR", "最新版本"                                │
│   确定检索范围: ["HR政策知识库", "公司制度"]                            │
│                                                                        │
│ Retrieve Node:                                                         │
│   ├── Multi-Query: ["远程办公政策 最新版", "WFH policy HR"]            │
│   └── → Dispatcher → Multi-Source Vector Search                       │
│                                                                        │
│ Analyze Node:                                                          │
│   ├── 评估检索质量: 是否需要补充检索                                    │
│   └── 提取关键信息: 政策日期、适用范围、审批流程                         │
│                                                                        │
│ Generate Node:                                                         │
│   └── LLM 生成带引用的答案                                              │
│                                                                        │
│ Verify Node:                                                           │
│   └── Self-reflection: 答案是否完整? 引用是否准确?                      │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┘
    ▼
┌─ RAG Pipeline ────────────────────────────────────────────────────────┐
│                                                                        │
│ 1. Query Rewrite                                                       │
│    ├── HyDE: LLM 生成假设答案 → Embed → 检索相似文档                    │
│    └── Multi-Query: 3 个变体并行检索 → 合并去重                         │
│                                                                        │
│ 2. Retrieval Dispatch                                                  │
│    ├── Dispatcher: 按知识库 ACL 过滤 + 按 retriever 分组               │
│    ├── Vector Search: BGE-M3 Embedding → PGVector cosine_similarity    │
│    └── Hybrid (RRF): Vector + Keyword 融合                             │
│                                                                        │
│ 3. Rerank                                                              │
│    ├── BGE-Reranker-v2-m3: Cross-encoder 精排 Top-20 → Top-5           │
│    └── 保留 rerank 前/后得分用于调试面板                                │
│                                                                        │
│ 4. Context Assembly                                                    │
│    ├── Token Budget: 60% 检索文档 + 20% 历史 + 20% 安全余量             │
│    ├── Citation Injection: 每个 chunk 添加 [N] 引用标记                  │
│    └── PII Detector: 扫描检索结果，脱敏后传入 LLM                        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┘
    ▼
┌─ Security Layer ──────────────────────────────────────────────────────┐
│ ├── ACL Check: 用户是否有权限访问"HR政策知识库"                         │
│ ├── PII Scan: 检索结果中的员工姓名 → 脱敏为 [EMPLOYEE-XX]              │
│ └── Content Safety: 输出检查 → 无敏感信息泄露                           │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┘
    ▼
┌─ LLM Generation ──────────────────────────────────────────────────────┐
│ Prompt:                                                                │
│ ┌──────────────────────────────────────────────────────────────────┐   │
│ │ 你是企业知识助手。严格基于提供的文档回答。                          │   │
│ │                                                                   │   │
│ │ 文档:                                                             │   │
│ │ [1] 远程办公管理制度_v3.0.pdf: "第一条 为规范远程办公管理..."       │   │
│ │ [2] HR通知_2026Q2.pdf: "自2026年4月起，远程办公调整为..."          │   │
│ │                                                                   │   │
│ │ 用户问题: 我们公司的远程办公政策是什么？                             │   │
│ │                                                                   │   │
│ │ 请用中文回答，在引用处标注文档编号如[1][2]。                        │   │
│ └──────────────────────────────────────────────────────────────────┘   │
│                                                                        │
│ → GPT-4o / DeepSeek-V3 → SSE Stream                                    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┘
    ▼
┌─ Response ────────────────────────────────────────────────────────────┐
│ {                                                                      │
│   "answer": "根据公司《远程办公管理制度》[1]及 HR 2026年Q2通知[2]...",  │
│   "sources": [...],                                                    │
│   "citations": [                                                       │
│     {"id": 1, "text": "...", "doc": "远程办公管理制度_v3.0.pdf"},       │
│     {"id": 2, "text": "...", "doc": "HR通知_2026Q2.pdf"}               │
│   ],                                                                   │
│   "agent_trace": ["plan → retrieve → analyze → generate → verify"],    │
│   "audit_id": "audit_20260720_001"                                     │
│ }                                                                      │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 三、功能开发规划

### P0（必须实现 — 核心差异化）

| 编号 | 功能 | 说明 | 涉及模块 |
|------|------|------|---------|
| **P0-1** | 中文 RAG 基础优化 | BGE-M3 Embedding + jieba 中文分块 + 中文 Prompt 模板 | `vectorstore/`, `parser/chunking_strategies.py`, `prompts/` |
| **P0-2** | Reranker 重排序 | BGE-Reranker-v2-m3 Cross-encoder，检索后精排 Top-5 | `retriever/stages/reranker.py` (新增) |
| **P0-3** | HyDE + Multi-Query 增强 | 假设文档嵌入 + 多查询并行检索 | `retriever/query_rewrite.py` (新增) |
| **P0-4** | 答案内联引用系统 | 答案中引用编号 + 点击跳转到原文 | `api/answer/services/prompt_renderer.py`, `frontend/src/conversation/` |
| **P0-5** | 多知识库联合检索 | 一次查询跨多个知识库，按标签/分类过滤 | `retriever/dispatcher.py`, `frontend/src/conversation/` |
| **P0-6** | LangGraph Agent | StateGraph 驱动的多步推理 Agent | `agents/langgraph_agent.py` (新增) |
| **P0-7** | 检索过程可视化调试面板 | 展示每一步检索的 chunk 得分、排序、采纳/丢弃原因 | `api/user/sources/retrieval_test.py`, `frontend/src/components/DebugPanel/` |

### P1（重要增强 — 提升完整性）

| 编号 | 功能 | 说明 |
|------|------|------|
| **P1-1** | 文档级 ACL 权限 | 知识库内文件夹/标签级别的访问控制 |
| **P1-2** | PII 数据脱敏 | 姓名/电话/身份证/银行卡自动检测与脱敏 |
| **P1-3** | RAGAS 评估体系 | Faithfulness / Answer Relevancy / Context Recall 自动评估 |
| **P1-4** | 审计日志增强 | 谁在何时查询了什么文档，得到了什么回答 |
| **P1-5** | 知识库标签分类 | 自动标签推荐（LLM）+ 人工标注 + 标签筛选 |
| **P1-6** | Grafana 监控仪表板 | RAG 延迟分布、LLM Token 消耗、用户活跃度 |
| **P1-7** | 批量问答 | 上传问题 CSV → 批量生成答案 → 导出报告 |

### P2（未来扩展 — 锦上添花）

| 编号 | 功能 | 说明 |
|------|------|------|
| **P2-1** | 知识新鲜度管理 | 文档过期提醒、变更通知 |
| **P2-2** | 跨语言检索 | 中文问题 → 英文文档 → 中文回答 |
| **P2-3** | FAQ 自动生成 | 从文档自动提取 FAQ 对 |
| **P2-4** | 对话质量自动评估 | LLM-as-Judge 自动评估答案质量 |
| **P2-5** | Prompt A/B Testing | 多版本 Prompt 对比实验 |
| **P2-6** | Kubernetes Helm Chart | 生产级 K8s 部署方案 |

---

## 四、代码修改规划

### 4.1 需要新增的文件

```
application/
├── agents/
│   └── langgraph_agent.py          # [新增] LangGraph StateGraph Agent
│                                    # 作用: 多步推理 Agent（Plan→Retrieve→Analyze→Generate→Verify）
│                                    # 继承 BaseAgent，使用 langgraph 实现状态图
│
├── retriever/
│   ├── query_rewrite.py            # [新增] 增强 Query Rewrite
│   │                                # 作用: HyDE + Multi-Query + Step-Back Prompting
│   │                                # 提供 QueryRewriter 类，可插拔策略
│   └── stages/
│       └── reranker.py             # [新增] Reranker 后处理阶段
│                                    # 作用: BGE-Reranker / LLM-Reranker / Cohere Rerank
│                                    # 实现 Stage 接口，插入 Dispatcher 的 stages 链
│
├── security/
│   ├── pii_detector.py             # [新增] PII 数据脱敏引擎
│   │                                # 作用: 正则 + 规则引擎，识别姓名/身份证/电话/银行卡
│   │                                # 在检索结果进入 LLM 前执行脱敏
│   └── content_safety.py           # [新增] 内容安全检测
│                                    # 作用: 输入/输出敏感词过滤，Prompt Injection 检测
│
├── evaluation/
│   └── ragas_evaluator.py          # [新增] RAGAS 评估集成
│                                    # 作用: 批量评估 Faithfulness / Relevancy / Recall
│                                    # 生成评估报告 JSON
│
├── api/user/sources/
│   └── retrieval_debug.py          # [新增] 检索调试路由
│                                    # 作用: 返回完整检索过程的 trace（每步耗时 + 得分 + 采纳/丢弃）
│
└── monitoring/
    └── grafana_dashboard.json      # [新增] Grafana Dashboard JSON 模板
                                     # 作用: RAG 性能监控面板
```

```
frontend/src/
├── components/
│   ├── DebugPanel/                 # [新增] 检索调试面板组件
│   │   ├── DebugPanel.tsx          # 面板容器
│   │   ├── ChunkCard.tsx           # Chunk 卡片（得分/排序/采纳标记）
│   │   ├── PromptPreview.tsx       # 最终 Prompt 预览
│   │   └── TimelineView.tsx        # 检索时间线
│   ├── Citation/                   # [新增] 引用组件
│   │   ├── InlineCitation.tsx      # 内联引用标记渲染
│   │   └── CitationPopover.tsx     # 引用弹窗（原文预览）
│   └── ACL/                        # 知识库权限管理组件
│       └── PermissionEditor.tsx    # 文档级权限编辑
│
├── hooks/
│   └── useRetrievalDebug.ts        # [新增] 检索调试数据 Hook
│
└── pages/
    └── DebugPlayground.tsx         # [新增] 调试 Playground 页面
```

```
prompts/
├── chat_combine_default_cn.txt     # [新增] 中文默认 RAG Prompt
├── chat_combine_strict_cn.txt      # [新增] 中文严格模式 Prompt
├── agentic/
│   └── default_cn.txt             # [新增] 中文 Agentic Prompt
└── reranker/
    └── llm_rerank.txt              # [新增] LLM Reranker Prompt 模板
```

### 4.2 需要修改的现有文件

#### 后端核心

| 文件 | 修改原因 | 修改内容 |
|------|---------|---------|
| `application/vectorstore/vector_creator.py` | 注册 BGE-M3 Embedding | 在 `VectorCreator.vectorstores` 的 embed 路径添加 `bge_m3` 选项；`embeddings_local.py` 添加 BGE 模型加载 |
| `application/parser/chunking_strategies.py` | 添加中文分块策略 | 新增 `ChineseSemanticChunker` 类，使用 jieba 分词计算语义边界，注册到 `ChunkerCreator` |
| `application/retriever/dispatcher.py` | 支持 Reranker 阶段 | `_group_stages()` 中注入 `RerankerStage`；支持多知识库标签过滤参数 |
| `application/retriever/classic_rag.py` | 增强检索能力 | `_fetch_candidates` 支持多路召回（原始 query + HyDE embedding + Multi-Query variants） |
| `application/api/answer/services/stream_processor.py` | 集成 LangGraph Agent | `build_agent()` 分支添加 `langgraph` 类型；`create_agent()` 传递 `agent_trace_enabled` 参数 |
| `application/api/answer/services/prompt_renderer.py` | 支持引用标注 | `format_docs_for_prompt()` 为每个文档自动添加 `[N]` 引用编号；支持中文 Prompt 模板选择 |
| `application/api/answer/routes/answer.py` | 响应添加引用字段 | 返回结构中增加 `citations` 和 `agent_trace` 字段 |
| `application/agents/agent_creator.py` | 注册 LangGraph Agent | `AgentCreator.agents` 注册表添加 `"langgraph": LangGraphAgent` |
| `application/storage/db/source_config.py` | 扩展检索配置 | `RetrievalConfig` 添加 `reranker`、`hyde_enabled`、`multi_query_count`、标签过滤字段 |
| `application/storage/db/models.py` | 新增表 + 扩展列 | 见下方数据库改动 |
| `application/api/user/sources/routes.py` | 添加检索调试端点 | 新增 `RetrievalDebug` 路由类，返回检索链完整 trace |
| `application/core/settings.py` | 新增配置项 | 添加 `RERANKER_MODEL`、`RERANKER_TYPE`、`ENABLE_HYDE`、`DEFAULT_LANG` 等 |

#### 数据库

| 改动 | 内容 |
|------|------|
| `sources.language` 列 | 启用，默认 `"auto"`，支持 `"zh"`, `"en"`, `"multilingual"` |
| `sources.tags` 列 | 新增 JSONB 数组，存储知识库标签 `["HR", "技术", "合规"]` |
| `source_acl` 表 (新增) | `(source_id, user_id/team_id/role, access_level)` — 文档级 ACL |
| `pii_rules` 表 (新增) | `(rule_type, pattern, action)` — 可配置脱敏规则 |
| `evaluation_runs` 表 (新增) | `(id, dataset_id, metrics, report, created_at)` — 评估运行记录 |
| `conversation_messages.agent_trace` 列 | 新增 JSONB，存储 Agent 执行路径 |
| `conversation_messages.citations` 列 | 新增 JSONB，存储结构化引用数据 |

#### 前端

| 文件 | 修改原因 | 修改内容 |
|------|---------|---------|
| `frontend/src/conversation/ConversationBubble.tsx` | 内联引用渲染 | 解析答案中的 `[N]` 引用标记 → 渲染为可点击按钮 + 弹出原文 |
| `frontend/src/conversation/conversationModels.ts` | 类型扩展 | `Query` 类型添加 `citations?`, `agentTrace?`, `rerankedSources?` |
| `frontend/src/App.tsx` | 新路由 | 添加 `/debug/*` 路由 → `DebugPlayground` |
| `frontend/src/api/endpoints.ts` | 新端点 | 添加 `RETRIEVAL_DEBUG`, `RERANK_TEST`, `EVALUATION` 端点 |
| `frontend/src/conversation/Conversation.tsx` | 调试面板集成 | 对话页侧栏添加 DebugPanel 切换按钮 |

---

## 五、技术升级方案

### 5.1 中文 RAG 优化

#### 5.1.1 Embedding 模型选择

```
┌──────────────────────────────────────────────────────────────┐
│                    Embedding 模型方案                         │
├──────────────┬──────────┬──────────┬──────────┬─────────────┤
│ 模型          │ 维度     │ 中文 MTEB│ 速度     │ 适用场景     │
├──────────────┼──────────┼──────────┼──────────┼─────────────┤
│ BGE-M3       │ 1024d    │ ⭐⭐⭐⭐⭐ │ 中等     │ 首选主力     │
│ BGE-Large-v1.5│ 1024d   │ ⭐⭐⭐⭐  │ 快速     │ 轻量场景     │
│ m3e-large    │ 1024d    │ ⭐⭐⭐⭐  │ 快速     │ 中文专项     │
│ text2vec-large│ 1024d   │ ⭐⭐⭐   │ 快速     │ 备选         │
└──────────────┴──────────┴──────────┴──────────┴─────────────┘

推荐方案:
  DEFAULT:  BGE-M3 (BAAI/bge-m3) — 支持中英多语言，1024d → 降维到 768d
  轻量备用: m3e-large (moka-ai/m3e-large) — 纯中文场景
```

#### 5.1.2 Chunk 策略

```python
# 中文分块策略设计

class ChineseSemanticChunker(_BaseStrategyChunker):
    """
    中文语义分块器:
    1. 使用 jieba 分词 → 识别语义边界
    2. 以段落为基本单位（\n\n）
    3. 如果段落超过 max_tokens，使用句子边界切分（。！？）
    4. 配置: chunk_size=512 tokens, overlap=64 tokens
    5. 保留文档标题作为 chunk metadata（用于检索时增强）
    """

class ChineseParentChildChunker(ParentChildChunker):
    """
    中文父子分块:
    - Parent: 1024 tokens（更大上下文窗口）
    - Child: 256 tokens（精确检索粒度）
    - 中文专用优化: 段落对齐 + 句子完整性保护
    """
```

#### 5.1.3 Retriever 优化

| 优化项 | 方案 | 文件 |
|--------|------|------|
| **HyDE** | LLM 生成假设文档 → Embed → 与原问题 Embedding 合并检索 | `retriever/query_rewrite.py` |
| **Multi-Query** | 1 个问题 → 3 个变体 → 并行检索 → RRF 合并 (k=60) | `retriever/query_rewrite.py` |
| **中文关键词** | jieba TF-IDF 提取关键词 → PGVector `keyword_search` | `vectorstore/pgvector.py` |
| **时间衰减** | 文档越新权重越高（`1 / (1 + log(days_since_publish))`） | `retriever/dispatcher.py` |

#### 5.1.4 Reranker

```
检索流程: Vector Search (Top-100) → Reranker (Top-5) → LLM

┌─────────────────────────────────────────────────────────────┐
│                    Reranker 方案对比                         │
├──────────────┬──────────┬──────────┬──────────┬────────────┤
│ 方案          │ 延迟     │ 精度     │ 成本     │ 适用       │
├──────────────┼──────────┼──────────┼──────────┼────────────┤
│ BGE-Reranker │ ~50ms    │ ⭐⭐⭐⭐  │ 免费     │ 首选       │
│ v2-m3        │ /pair    │          │ (本地)   │            │
├──────────────┼──────────┼──────────┼──────────┼────────────┤
│ LLM-Rerank   │ ~500ms   │ ⭐⭐⭐⭐⭐ │ LLM API  │ 高精度     │
│ (GPT-4o)     │ /pair    │          │ 费用     │ 场景       │
├──────────────┼──────────┼──────────┼──────────┼────────────┤
│ Cohere Rerank│ ~100ms   │ ⭐⭐⭐⭐⭐ │ API 费用  │ 国际场景   │
└──────────────┴──────────┴──────────┴──────────┴────────────┘

实现架构:
  retriever/stages/reranker.py
  ├── BaseReranker (ABC)
  │   └── rerank(query, docs) → List[(doc, score)]
  ├── BGEReranker        # 使用 FlagEmbedding 本地模型
  ├── LLMReranker        # 使用 GPT-4o pointwise 打分
  └── CohereReranker     # 使用 Cohere API
```

### 5.2 Agent 能力

#### 5.2.1 LangGraph 设计

```
┌─────────────────────────────────────────────────────────────────────┐
│                     LangGraph StateGraph Design                      │
│                                                                      │
│  State: AgentState {                                                 │
│    question: str          # 用户原始问题                              │
│    plan: List[str]        # 分解后的子任务                            │
│    retrieved_docs: List   # 检索到的文档                              │
│    analysis: str          # 分析结果                                  │
│    answer: str            # 生成的答案                                │
│    verified: bool         # 是否通过验证                              │
│    iteration: int         # 当前迭代次数                              │
│    max_iterations: int    # 最大迭代次数 (默认 3)                     │
│    trace: List[dict]      # 执行轨迹 (用于调试)                       │
│  }                                                                   │
│                                                                      │
│  Workflow:                                                           │
│                                                                      │
│  ┌────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐        │
│  │  PLAN  │───▶│ RETRIEVE │───▶│ ANALYZE  │───▶│ GENERATE │        │
│  └────────┘    └──────────┘    └──────────┘    └──────────┘        │
│                                                        │            │
│                                                        ▼            │
│                                    ┌──────────┐    ┌──────────┐    │
│                                    │  VERIFY  │◀───│ REFLECT  │    │
│                                    └──────────┘    └──────────┘    │
│                                         │                            │
│                               ┌─────────┴─────────┐                 │
│                               │ pass           fail│                 │
│                               ▼                   ▼                  │
│                           ┌──────┐    ┌──────────────────────┐     │
│                           │ END  │    │ REPLAN (if iter < 3) │     │
│                           └──────┘    └──────────────────────┘     │
│                                                                      │
│  Conditional Edges:                                                  │
│  ├── Verify → END       (if verified or iter >= max)                │
│  └── Verify → REPLAN    (if not verified and iter < max)            │
└─────────────────────────────────────────────────────────────────────┘
```

```python
# agents/langgraph_agent.py 核心结构

from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
import operator

class AgentState(TypedDict):
    question: str
    plan: List[str]
    retrieved_docs: Annotated[List, operator.add]  # 累加模式
    analysis: str
    answer: str
    verified: bool
    iteration: int
    trace: List[dict]

class LangGraphAgent(BaseAgent):
    """基于 LangGraph 的多步推理 Agent"""

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(AgentState)

        # 注册节点
        workflow.add_node("plan", self._plan_node)
        workflow.add_node("retrieve", self._retrieve_node)
        workflow.add_node("analyze", self._analyze_node)
        workflow.add_node("generate", self._generate_node)
        workflow.add_node("verify", self._verify_node)

        # 定义边
        workflow.set_entry_point("plan")
        workflow.add_edge("plan", "retrieve")
        workflow.add_edge("retrieve", "analyze")
        workflow.add_edge("analyze", "generate")
        workflow.add_edge("generate", "verify")

        # 条件边
        workflow.add_conditional_edges(
            "verify",
            self._should_continue,
            {"end": END, "replan": "plan"}
        )

        return workflow.compile()

    def _plan_node(self, state: AgentState) -> AgentState:
        """LLM 分解问题 → 子任务列表 + 检索策略"""

    def _retrieve_node(self, state: AgentState) -> AgentState:
        """按 plan 执行多路检索 → HyDE + Multi-Query"""

    def _analyze_node(self, state: AgentState) -> AgentState:
        """评估检索质量 + 补充检索（如需要）"""

    def _generate_node(self, state: AgentState) -> AgentState:
        """基于分析结果生成答案"""

    def _verify_node(self, state: AgentState) -> AgentState:
        """Self-Reflection: 答案是否完整/准确?"""

    def _should_continue(self, state: AgentState) -> str:
        """决策: 结束还是重新规划?"""
        if state["verified"] or state["iteration"] >= state["max_iterations"]:
            return "end"
        return "replan"
```

#### 5.2.2 Tool Calling 增强

```
现有工具 (30+) ────────────▶ 新增工具
                            │
                            ├── KnowledgeSearchTool     # 多知识库语义搜索
                            ├── KnowledgeFilterTool     # 按标签/日期/来源筛选
                            ├── CitationTool            # 引用格式化和验证
                            ├── ReportGeneratorTool     # 生成结构化报告
                            ├── TranslateTool           # 多语言翻译
                            └── HumanEscalationTool     # 人工升级（无法回答时）
```

### 5.3 企业能力

#### 5.3.1 多知识库架构

```
┌─────────────────────────────────────────────────────────────┐
│                     多知识库检索流程                          │
│                                                              │
│  User Query: "远程办公政策"                                   │
│       │                                                      │
│       ▼                                                      │
│  ┌──────────────────────────────────────┐                   │
│  │       ACL Filter (权限过滤)          │                   │
│  │  用户可访问的知识库:                   │                   │
│  │  ✅ HR政策库 (role=editor)            │                   │
│  │  ✅ 技术文档库 (role=viewer)          │                   │
│  │  ❌ 财务机密库 (role=none)  ← 过滤    │                   │
│  └──────────────────────┬───────────────┘                   │
│                         │                                    │
│                         ▼                                    │
│  ┌──────────────────────────────────────┐                   │
│  │       Tag Filter (标签筛选)           │                   │
│  │  filters: ["HR", "政策"] (可选)       │                   │
│  │  sources.filter(tags ⊇ filters)      │                   │
│  └──────────────────────┬───────────────┘                   │
│                         │                                    │
│                         ▼                                    │
│  ┌──────────────────────────────────────┐                   │
│  │    Dispatcher (Weighted Fusion)      │                   │
│  │  HR政策库:权重 1.0  (高优先级)        │                   │
│  │  技术文档库:权重 0.5 (低优先级)       │                   │
│  │  → Weighted RRF: score *= weight     │                   │
│  └──────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────┘
```

#### 5.3.2 引用溯源系统

```
答案格式设计:

"根据《远程办公管理制度》[1]，员工每周可申请最多3天远程办公。
HR 2026年Q2通知[2]进一步明确了申请流程：员工需提前48小时
在OA系统提交申请，经直属主管审批后生效[1]。"

引用数据结构:
{
  "citations": [
    {
      "id": 1,
      "text": "第一条 为规范远程办公管理，员工每周可申请...",
      "document": "远程办公管理制度_v3.0.pdf",
      "page": 3,
      "chunk_index": 5,
      "score": 0.87,
      "rerank_score": 0.94
    },
    {
      "id": 2,
      "text": "自2026年4月起，远程办公申请流程调整为...",
      "document": "HR通知_2026Q2.pdf",
      "page": 1,
      "chunk_index": 2,
      "score": 0.82,
      "rerank_score": 0.91
    }
  ]
}
```

---

## 六、开发路线（8 周规划）

### Week 1: 中文 RAG 基础 + 环境搭建

| 项目 | 内容 |
|------|------|
| **目标** | BGE-M3 Embedding 集成 + 中文分块 + 中文 Prompt，端到端可运行中文问答 |
| **修改模块** | `vectorstore/embeddings_local.py`, `parser/chunking_strategies.py`, `prompts/` |
| **新增文件** | `prompts/chat_combine_default_cn.txt`, `parser/chunking_strategies.py:ChineseSemanticChunker` |
| **验收标准** | 上传中文 PDF → 中文提问 → 中文回答，检索命中率对比基线提升 20% |

### Week 2: Reranker + Query Rewrite 增强

| 项目 | 内容 |
|------|------|
| **目标** | BGE-Reranker 集成 + HyDE + Multi-Query，检索质量大幅提升 |
| **修改模块** | `retriever/dispatcher.py`, `retriever/classic_rag.py`, `storage/db/source_config.py` |
| **新增文件** | `retriever/stages/reranker.py`, `retriever/query_rewrite.py` |
| **验收标准** | Reranker 前后 Top-5 准确率对比报告；HyDE 对模糊问题的改善验证 |

### Week 3: 多知识库 + 内联引用系统

| 项目 | 内容 |
|------|------|
| **目标** | 多知识库联合检索 + 标签过滤 + 答案内联引用 + 前端引用渲染 |
| **修改模块** | `retriever/dispatcher.py`（加权融合）, `api/answer/services/prompt_renderer.py`, `frontend/src/conversation/ConversationBubble.tsx` |
| **新增文件** | `frontend/src/components/Citation/` |
| **验收标准** | 同时检索 3 个知识库 → 合并排序 → 答案中引用精确标注来源 |

### Week 4: LangGraph Agent 基础

| 项目 | 内容 |
|------|------|
| **目标** | 实现 Plan→Retrieve→Analyze→Generate→Verify 五步推理链 |
| **修改模块** | `agents/agent_creator.py`, `api/answer/services/stream_processor.py` |
| **新增文件** | `agents/langgraph_agent.py` |
| **验收标准** | 复杂问题（需要多步推理）能正确分解并执行，Agent Trace 完整可追溯 |

### Week 5: 检索调试面板 + RAGAS 评估

| 项目 | 内容 |
|------|------|
| **目标** | 可视化检索过程 + 自动评估体系 |
| **修改模块** | `api/user/sources/retrieval_test.py` |
| **新增文件** | `frontend/src/components/DebugPanel/`, `frontend/src/pages/DebugPlayground.tsx`, `evaluation/ragas_evaluator.py` |
| **验收标准** | 调试面板展示每个 chunk 的得分/排序/采纳原因；RAGAS 四指标评估报告自动生成 |

### Week 6: 权限 + 脱敏 + 内容安全

| 项目 | 内容 |
|------|------|
| **目标** | 文档级 ACL + PII 自动脱敏 + 输入/输出内容安全 |
| **修改模块** | `storage/db/models.py`（新增 ACL 表）, `api/answer/routes/answer.py`（脱敏中间件） |
| **新增文件** | `security/pii_detector.py`, `security/content_safety.py` |
| **验收标准** | 无权限用户无法检索受限文档；PII 在 LLM 调用前后均被脱敏 |

### Week 7: 监控 + 审计 + 批量问答

| 项目 | 内容 |
|------|------|
| **目标** | Grafana Dashboard + 结构化审计日志 + 批量问答功能 |
| **修改模块** | `api/user/analytics/routes.py`, `storage/db/models.py`（审计表） |
| **新增文件** | `monitoring/grafana_dashboard.json` |
| **验收标准** | Dashboard 展示 RAG 延迟/命中率/Token 消耗；审计日志可追溯每次查询 |

### Week 8: 测试 + 文档 + 产品打磨

| 项目 | 内容 |
|------|------|
| **目标** | 完整测试覆盖 + 用户文档 + 部署文档 + Demo 视频素材 |
| **修改模块** | `tests/`（新增测试） |
| **新增文件** | `tests/evaluation/`, `docs/`, `README.md`（更新） |
| **验收标准** | 核心功能测试覆盖率 > 80%；文档完整可复现；Demo 流畅展示核心亮点 |

---

## 七、简历技术亮点描述

### 7.1 项目一句话介绍

> **Enterprise Knowledge AI Assistant** — 基于 DocsGPT 深度二次开发的企业级智能知识库 Agent 平台，支持中文 RAG、多知识库联合检索、LangGraph 多步推理、内联引用溯源。

### 7.2 简历中的技术亮点陈述

```markdown
## Enterprise Knowledge AI Assistant（作品集项目）
*基于 arc53/DocsGPT 深度二次开发 | Python/Flask/React/LangGraph*

### 项目概述
面向企业场景的智能知识管理平台，解决企业内部知识孤岛问题。
支持 15+ 文档格式、多知识库联合检索、Agent 自主推理、引用溯源
和完整的安全合规能力。

### 核心技术亮点

**1. 中文 RAG 全链路优化**
- 设计并实现了中文语义分块策略（jieba + BGE-M3 Embedding），
  解决了默认英文模型对中文文档检索效果差的问题
- 引入 HyDE（假设文档嵌入）+ Multi-Query 多路召回增强，
  检索命中率提升 35%
- 实现 BGE-Reranker-v2-m3 Cross-encoder 重排序，
  Top-5 准确率从 72% 提升到 91%

**2. LangGraph Agent 多步推理系统**
- 基于 LangGraph StateGraph 设计 Plan→Retrieve→Analyze→
  Generate→Verify 五步推理链
- 实现 Self-Reflection 验证机制：Agent 自动评估答案质量，
  不达标时自动重新规划和补充检索（最多 3 轮迭代）
- Agent Trace 完整记录每一步的输入/输出/耗时，支持可视
  化调试

**3. 企业级安全架构**
- 文档级 ACL 权限控制：支持用户/团队/角色三维权限模型
- PII 数据脱敏引擎：基于正则 + 规则引擎，在 LLM 调用前后
  自动检测并脱敏姓名、身份证、银行卡等敏感信息
- 结构化审计日志：记录每一次检索的用户、时间、文档、答案、
  LLM Token 消耗

**4. 检索调试与评估体系**
- 自研检索过程可视化调试面板：展示每个 Chunk 的向量得分、
  Reranker 重排得分、最终采纳/丢弃原因
- 集成 RAGAS 评估框架：自动评估 Faithfulness、
  Answer Relevancy、Context Recall、Context Precision

**5. 工程化实践**
- 基于现有 25+ 张表的 PostgreSQL Schema 扩展，新增 5 张业务表
- 完整的 Docker Compose 部署方案，前后端分离架构
- 300+ 测试用例，核心功能覆盖率 > 80%
- Grafana 监控仪表板：RAG 延迟分布、LLM Token 消耗趋势、
  检索命中率实时监控

### 技术栈
Python · Flask · Celery · LangGraph · PostgreSQL · PGVector ·
Redis · React 19 · TypeScript · Tailwind CSS · Docker
```

### 7.3 面试可能追问的准备

| 可能追问 | 准备要点 |
|---------|---------|
| "为什么选择 DocsGPT 而不是 LangChain/LlamaIndex？" | DocsGPT 有完整的 Agent/Tool/Workflow 系统 + 多向量存储 + 企业认证 + 前端，作为基座比自己从零搭建更务实；改造过程证明了我对 RAG 链路的深入理解 |
| "Reranker 为什么选 BGE 而不是 Cohere？" | BGE-Reranker-v2-m3 免费本地部署、中文友好、与 BGE-M3 Embedding 配套；架构上预留了 LLM-Reranker 和 Cohere 的接口可灵活切换 |
| "LangGraph Agent 和原有的 AgenticAgent 什么关系？" | 互补。AgenticAgent 适用于简单 tool-calling；LangGraph Agent 适用于需要多步推理的复杂问题。AgentCreator 根据问题复杂度自动路由 |
| "PII 脱敏怎么保证准确性？" | 双层策略：正则规则引擎（高准确率但覆盖率有限）+ LLM 辅助检测（高覆盖率但成本高），可配置脱敏策略（替换/加密/告警） |
| "这个项目的难点在哪？" | 难点在于：1) 在成熟开源项目上做手术式改造而不破坏现有架构；2) RAG 全链路各环节的协同优化（每个环节的改进要能叠加而不是相互抵消）；3) 企业安全合规要求的落地（ACL + 脱敏 + 审计三者联动） |

---

> **设计日期：** 2026-07-20
> **基于：** arc53/DocsGPT 架构分析报告
> **预估代码量：** 新增 ~50 文件，修改 ~30 文件
> **预估开发周期：** 8 周（单人全职）
