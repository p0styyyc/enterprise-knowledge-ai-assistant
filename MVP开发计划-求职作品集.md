# 🎯 AI应用工程师 作品集开发计划

> Enterprise Knowledge AI Assistant MVP
> 基于 arc53/DocsGPT 二次开发 | 2026-07-20
> 目标：4周内完成可演示的求职作品集项目

---

## 一、当前 DocsGPT 代码复用分析

### ✅ 可直接复用（不需要修改）

| 模块 | 路径 | 复用理由 |
|------|------|---------|
| **文档解析管道** | `application/parser/file/` | 已支持 PDF/Markdown/DOCX/EPUB/HTML 等 15+ 格式，开箱即用 |
| **LLM 抽象层** | `application/llm/` | 支持 OpenAI/Anthropic/Google/本地模型，API Key 配置即可 |
| **向量存储** | `application/vectorstore/` | PGVector/FAISS 已实现，缩容到只用 PGVector |
| **Embeddings 加载器** | `application/vectorstore/embeddings_local.py` | SentenceTransformer 封装，只需换模型名 |
| **RAG 检索核心** | `application/retriever/classic_rag.py` | 向量检索 + Query Rewrite + Token Budget 完整实现 |
| **检索调度器** | `application/retriever/dispatcher.py` | 多源分发 + 结果融合，基础架构可用 |
| **Hybrid RAG** | `application/retriever/hybrid_rag.py` | RRF 融合 Vector + Keyword 已实现 |
| **Chunking 策略** | `application/parser/chunking_strategies.py` | 已有 recursive/markdown/semantic/parent_child 4 种策略 |
| **Prompt 渲染** | `application/api/answer/services/prompt_renderer.py` | 已支持 XML 文档标签 + 索引号 |
| **Agent 工厂** | `application/agents/agent_creator.py` | 可插拔注册新 Agent 类型 |
| **Agent 基类** | `application/agents/base.py` | Gen/Stream/Tool 标准接口 |
| **对话管理** | `application/api/answer/` + `storage/db/` | 完整的对话 CRUD + SSE 流式 |
| **前端对话 UI** | `frontend/src/conversation/` | React 19 + Tailwind，完整对话界面 |
| **前端 Source 管理** | `frontend/src/` sources 相关 | 文档上传/管理 UI |
| **Docker 部署** | `deployment/docker-compose.yaml` | 前后端 + Worker + PG + Redis 完整编排 |
| **数据库迁移** | `application/alembic/` | 已有 25 个迁移版本，Schema 成熟 |
| **任务队列** | `application/worker.py` | Celery 文档处理任务已完善 |

### 🔧 需要修改（保留架构，调整实现）

| 模块 | 原文件 | 改动内容 | 改动量 |
|------|--------|---------|--------|
| **Embeddings** | `vectorstore/embeddings_local.py` | 增加中文模型支持（BGE-M3 / m3e） | ~20 行 |
| **Chunking** | `parser/chunking_strategies.py` | 新增中文语义分块器 `ChineseSemanticChunker` | ~80 行 |
| **Query Rewrite** | `retriever/classic_rag.py` | 增加 HyDE 假设文档增强检索 | ~60 行 |
| **Prompt 模板** | `prompts/` 目录 | 新增中文 RAG Prompt + 引用增强 Prompt | 2 个文件 |
| **配置** | `core/settings.py` | 新增中文相关环境变量 | ~10 行 |
| **前端引用展示** | `conversation/ConversationBubble.tsx` | 增强 Sources 展示（页码/相关片段/高亮） | ~50 行 |
| **前端文档上传** | `frontend/src/` sources 相关 | 简化上传流程，增加中文提示 | ~30 行 |
| **Docker** | `deployment/docker-compose.yaml` | 简化服务，增加中文模型挂载 | ~20 行 |

### ❌ 需要删除或暂缓（非 MVP 范围）

| 模块 | 原因 | 处理方式 |
|------|------|---------|
| **Workflow Agent** | 可视化 DAG 编排，太复杂 | 保留代码但不暴露 |
| **Research Agent** | 多步深度研究，超 MVP 范围 | 保留代码但不暴露 |
| **Teams 功能** | 多用户团队协作 | 前端隐藏入口 |
| **OIDC/SSO 认证** | 企业单点登录 | 保留 simple_jwt 即可 |
| **SCIM** | 用户自动配置 | 删除路由注册 |
| **Device 管理** | 远程 CLI 设备 | 删除路由注册 |
| **MCP 工具** | 外部协议集成 | 保留代码不启用 |
| **Scheduler** | 定时任务 | 保留代码不启用 |
| **GraphRAG** | 知识图谱 | 暂缓，MVP 不需要 |
| **STT/TTS** | 语音功能 | 暂缓 |
| **Extensions** | ChatWoot/Widget | 暂缓 |
| **Admin 面板** | 管理后台 | 简化为基础配置页 |
| **30+ Agent 工具** | 大部分用不上 | 只保留 internal_search |
| **多种向量存储** | 7 种后端 | 只保留 PGVector |
| **多种 LLM 供应商** | 12+ 供应商 | 只保留 OpenAI + Anthropic |

---

## 二、MVP 整体架构

### 简化后的系统架构

```
┌────────────────────────────────────────────────────────┐
│                   Frontend (React + TS)                 │
│                                                         │
│  ┌──────────────────┐  ┌────────────────────────────┐  │
│  │   知识库管理       │  │   智能对话界面              │  │
│  │   - 文档上传       │  │   - 引用来源展示            │  │
│  │   - 文档列表       │  │   - 文档总结 Agent          │  │
│  │   - 处理状态       │  │   - Markdown 渲染           │  │
│  └──────────────────┘  └────────────────────────────┘  │
└───────────────────────────┬────────────────────────────┘
                            │ REST + SSE
                            ▼
┌────────────────────────────────────────────────────────┐
│                  Backend (Flask + Celery)                │
│                                                         │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │ 文档解析  │  │  RAG 检索     │  │  Agent 层         │ │
│  │ Pipeline  │  │  Pipeline     │  │                   │ │
│  │           │  │               │  │ - ClassicAgent    │ │
│  │ PDF/MD→   │  │ Query→Rewrite │  │ - SummaryAgent    │ │
│  │ Chunk→    │  │ →Vector      │  │   (新增)          │ │
│  │ Embed→    │  │ →Rerank?     │  │                   │ │
│  │ Store     │  │ →Prompt→LLM  │  │                   │ │
│  └──────────┘  └──────────────┘  └──────────────────┘ │
└───────────────────────────┬────────────────────────────┘
                            │
          ┌─────────────────┼─────────────────┐
          ▼                 ▼                  ▼
   ┌──────────────┐  ┌───────────┐  ┌──────────────┐
   │  PostgreSQL   │  │   Redis   │  │  LLM API      │
   │  + PGVector   │  │  (Cache/  │  │  (OpenAI/     │
   │               │  │   Queue)  │  │   Claude)     │
   └──────────────┘  └───────────┘  └──────────────┘
```

### 核心数据流：一次中文问答

```
用户上传 PDF "产品手册.pdf"
    │
    ▼
Celery Worker: 文档解析 → 中文语义分块 → BGE-M3 Embedding → PGVector 存储
    │
    ▼
用户提问: "产品的保修政策是什么？"
    │
    ▼
1. Query Rewrite (可选 HyDE): LLM 生成假设答案 → Embed
2. Vector Search: PGVector cosine_similarity Top-20
3. Token Budget: 去掉超限文档
4. Prompt 组装: 注入检索文档 + 引用编号
5. LLM 生成: GPT-4o / Claude 流式输出
    │
    ▼
返回: AI回答 + 引用来源 [文档名 + 页码 + 原文片段]
```

---

## 三、技术栈（精简版）

| 层级 | 技术 | 说明 |
|------|------|------|
| **后端框架** | Python 3.12 + Flask | DocsGPT 原有，不动 |
| **异步任务** | Celery + Redis | DocsGPT 原有，不动 |
| **数据库** | PostgreSQL 16 + PGVector | 主库 + 向量存储一体 |
| **Embedding** | BGE-M3 (BAAI/bge-m3) | 中文优化，1024d，免费本地 |
| **LLM** | OpenAI GPT-4o / Anthropic Claude | API 调用 |
| **前端** | React 19 + TypeScript + Tailwind CSS | DocsGPT 原有，不动 |
| **部署** | Docker Compose | DocsGPT 原有，简化 |

**不在 MVP 中使用的：**
- ~~ChromaDB / Milvus / Qdrant / FAISS / ES~~ → 只用 PGVector
- ~~LangGraph / LangChain~~ → 不引入新框架，用 DocsGPT 原生 Agent
- ~~MongoDB~~ → 不需要
- ~~Grafana / Prometheus~~ → 作品集不需要

---

## 四、4 周开发计划

### 📅 Week 1: 中文 RAG 全链路

> **目标：** 上传中文文档 → 中文提问 → 中文回答，端到端打通
> **这是 MVP 的核心，必须第一周完成。**

#### Day 1-2: 环境搭建 + 数据库

- [ ] Fork DocsGPT，清理不需要的模块
- [ ] Docker Compose 一键启动（PostgreSQL + Redis + Backend + Frontend）
- [ ] 配置 PGVector 作为唯一向量存储
- [ ] 配置 LLM API Key（OpenAI / Claude）
- [ ] 验证原版英文问答流程正常

#### Day 3-4: 中文 Embedding + 中文分块

- [ ] `embeddings_local.py` → 支持 `BAAI/bge-m3` 模型
  ```python
  # 改动量很小：EmbeddingsWrapper 已经接受任意 SentenceTransformer 模型名
  # 只需在 .env 中设置 EMBEDDINGS_NAME=BAAI/bge-m3
  ```
- [ ] `chunking_strategies.py` → 新增 `ChineseSemanticChunker`
  ```python
  class ChineseSemanticChunker(_BaseStrategyChunker):
      """基于 jieba 分词的中文语义分块器"""
      # 以中文标点（。！？）为句子边界
      # jieba 分词辅助语义判断
      # chunk_size=512 tokens, overlap=64 tokens
  ```
- [ ] 验证：上传中文 PDF → 分块结果可视化 → Embedding 维度正确

#### Day 5-6: Query Rewrite 增强 + 中文 Prompt

- [ ] `classic_rag.py` → 增加 HyDE 检索增强
  ```python
  def _hyde_embedding(self, question):
      """LLM 生成假设答案 → Embed → 与原问题向量融合检索"""
  ```
- [ ] `prompts/` → 创建中文 Prompt 模板
  ```
  chat_combine_default_cn.txt  ← 中文默认 RAG Prompt
  ```
- [ ] 端到端测试：中文问题 → 检索到相关中文文档 → 中文回答

#### Day 7: 调优 + 测试

- [ ] 准备 5-10 份中文测试文档（PDF/Markdown）
- [ ] 手动测试 20 个中文问题，记录检索命中率
- [ ] 调整 chunk_size、overlap、top_k 参数
- [ ] 提交 Git，打 Tag `v0.1-chinese-rag`

---

### 📅 Week 2: 引用来源 + 文档总结 Agent

> **目标：** AI 回答带引用来源；新增文档自动总结功能

#### Day 8-10: 引用来源系统

DocsGPT 已经有很好的基础：
- `format_docs_for_prompt()` 已生成 `<document index="1">` XML 标签
- API 响应已返回 `sources` 数组
- 前端已有 Sources 展示

需要增强的：

- [ ] **后端**：增强 chunk metadata 携带页码
  - 文档解析时提取页码信息（PDF 等格式支持）
  - `extra_info` 中存储 `page_number`
- [ ] **后端**：优化 Prompt 强制 LLM 标注引用
  ```
  在回答中使用 [1] [2] 标注信息来源。
  每个引用后面紧跟来源文档名，如 [1]《产品手册》第3页
  ```
- [ ] **前端**：增强 Sources 展示
  - 侧栏显示引用列表，包含：文档名 + 页码 + 原文片段
  - 点击引用 → 展开查看原文
  - 高亮相似度分数

#### Day 11-13: 文档总结 Agent

- [ ] `application/agents/summary_agent.py` → 新增
  ```python
  class SummaryAgent(BaseAgent):
      """文档总结 Agent
      
      功能：
      1. 用户上传文档 → Agent 自动读取全文
      2. 分块阅读（文档可能很长）
      3. 生成结构化总结：
         - 📄 文档摘要（200字）
         - 🎯 核心观点（3-5条）
         - 🔧 技术重点（如有）
         - ❓ 关键问题（如有）
      4. 支持追问：用户可对总结内容进一步提问
      """
  ```
- [ ] `agent_creator.py` → 注册 `"summary": SummaryAgent`
- [ ] **前端**：文档列表页增加 "📝 生成总结" 按钮
- [ ] **前端**：总结结果展示页面（结构化卡片）

> **Agent 实现思路（不引入 LangGraph）：**
> 使用 DocsGPT 原生的 `AgenticAgent` 模式（基于 tool-calling）：
> 1. LLM 收到 "总结这篇文档" 指令
> 2. Agent 调用 `read_document` 工具分段读取文档
> 3. Agent 调用 `generate_summary` 工具分段总结
> 4. Agent 合并子总结 → 输出最终结构化总结

#### Day 14: 集成测试 + Git 提交

- [ ] 上传 3 份不同类型文档 → 测试总结质量
- [ ] 测试引用来源准确性（人工核对）
- [ ] 提交 Git，打 Tag `v0.2-citation-summary`

---

### 📅 Week 3: 前端打磨 + 项目工程化

> **目标：** 前端体验完善 + README 初稿 + Docker 一键部署验证

#### Day 15-17: 前端体验完善

- [ ] **对话页改进**
  - 引用来源侧栏：美观的卡片式展示
  - Loading 状态优化（文档处理进度）
  - 空状态引导（"请先上传文档"）
  - 错误提示中文化
- [ ] **文档管理页改进**
  - 上传进度条
  - 处理状态标签（解析中 → 向量化中 → 就绪）
  - 文档总结入口
- [ ] **整体 UI**
  - 中文化界面文本
  - 简化导航（去掉 Teams/Workflow/Admin 等入口）
  - 保留暗色主题

#### Day 18-19: 配置简化 + Docker 优化

- [ ] `.env-template` → 精简到 MVP 必需配置（约 10 个变量）
  ```bash
  # 必填
  LLM_PROVIDER=openai          # openai | anthropic
  API_KEY=sk-xxx
  EMBEDDINGS_NAME=BAAI/bge-m3  # 中文 Embedding 模型
  # 可选
  CHUNK_SIZE=512
  CHUNK_OVERLAP=64
  RETRIEVER_TOP_K=5
  ```
- [ ] `docker-compose.yaml` → 简化
  - 去掉 MongoDB 依赖
  - 预下载 Embedding 模型到 volume
  - 确保 `docker compose up` 一键启动
- [ ] 在全新环境测试 Docker 部署（或虚拟机）

#### Day 20-21: README + Demo 准备

- [ ] **README.md**（作品集核心门面）
  ```
  # Enterprise Knowledge AI Assistant
  > 基于 DocsGPT 深度定制的企业知识库 AI 助手
  
  ## ✨ 核心特性
  - 🇨🇳 中文 RAG 全链路优化
  - 📎 AI 回答自动引用来源
  - 🤖 文档智能总结 Agent
  - 🐳 Docker 一键部署
  
  ## 🚀 快速开始
  ## 🏗️ 架构设计
  ## 📸 Demo 截图
  ## 🔧 技术栈
  ## 📖 开发日志
  ```
- [ ] 准备 Demo 截图（6-8 张）
  - 文档上传界面
  - 中文问答效果
  - 引用来源展示
  - 文档总结输出
  - Docker 启动截图
- [ ] 录制 3 分钟 Demo 视频（可选，加分项）

---

### 📅 Week 4: 测试 + 文档 + 发布

> **目标：** 代码质量验证 + 完善文档 + GitHub 发布

#### Day 22-24: 测试完善

- [ ] 核心流程手动测试清单
  ```
  □ 上传 PDF（中文）→ 解析成功 → 可检索
  □ 上传 Markdown → 解析成功 → 可检索
  □ 中文提问 → 检索命中 → 中文回答
  □ 英文提问 → 检索命中 → 英文回答
  □ 回答引用 [1] [2] → 点击可查看来源
  □ 文档总结 → 4 个维度输出完整
  □ 错误处理：上传损坏文件 → 友好提示
  □ 错误处理：LLM API 不可用 → 友好提示
  □ Docker 全新部署 → 一键启动成功
  ```
- [ ] 补充关键模块的单元测试
  - `test_chinese_chunker.py`
  - `test_summary_agent.py`
  - `test_citation_format.py`
- [ ] 修复发现的 Bug

#### Day 25-26: 文档完善

- [ ] `README.md` 终稿
- [ ] `README_CN.md` 中文版
- [ ] `docs/ARCHITECTURE.md` — 架构说明（附 ASCII 图）
- [ ] `docs/DEV_LOG.md` — 开发日志（为什么这样设计）
- [ ] `docs/DEMO.md` — Demo 演示脚本

#### Day 27-28: GitHub 发布

- [ ] 清理代码注释、去除调试日志
- [ ] 最终检查：敏感信息是否泄露（API Key 等）
- [ ] Git 最终提交，合并到 main
- [ ] 打 Tag `v1.0.0-mvp`
- [ ] GitHub Release 发布
- [ ] 更新简历中的项目链接

---

## 五、文件改动清单

### 新增文件（约 10 个）

```
DocsGPT/
├── application/
│   ├── agents/
│   │   └── summary_agent.py          # [新增] 文档总结 Agent
│   ├── parser/
│   │   └── chinese_chunker.py        # [新增] 中文语义分块器
│   └── retriever/
│       └── hyde_rewriter.py          # [新增] HyDE 检索增强
├── prompts/
│   ├── chat_combine_default_cn.txt   # [新增] 中文默认 Prompt
│   └── summary_agent.txt            # [新增] 总结 Agent Prompt
├── docs/
│   ├── ARCHITECTURE.md               # [新增] 架构文档
│   ├── DEV_LOG.md                    # [新增] 开发日志
│   └── DEMO.md                       # [新增] Demo 脚本
└── README_CN.md                      # [新增] 中文 README
```

### 修改文件（约 12 个）

```
DocsGPT/
├── README.md                          # [修改] 重写为作品集风格
├── .env-template                      # [修改] 精简配置项
├── deployment/
│   └── docker-compose.yaml            # [修改] 简化服务 + 模型挂载
├── application/
│   ├── core/settings.py               # [修改] 新增中文配置项
│   ├── agents/agent_creator.py        # [修改] 注册 SummaryAgent
│   ├── parser/chunking_strategies.py  # [修改] 注册 ChineseSemanticChunker
│   ├── retriever/classic_rag.py       # [修改] 集成 HyDE 增强
│   ├── api/answer/services/
│   │   └── prompt_renderer.py         # [修改] 增强引用格式
│   └── app.py                         # [修改] 删除不需要的 Blueprint
├── frontend/src/
│   ├── App.tsx                        # [修改] 简化路由
│   ├── conversation/
│   │   └── ConversationBubble.tsx     # [修改] 增强引用展示
│   └── components/
│       └── SourceCard.tsx             # [修改] 增强来源卡片
└── tests/
    ├── test_chinese_chunker.py        # [新增] 中文分块测试
    └── test_summary_agent.py          # [新增] 总结 Agent 测试
```

**总改动量预估：新增 ~500 行，修改 ~300 行**

---

## 六、简历呈现

### 项目一句话介绍

> 基于 DocsGPT（16K+ Star）深度定制的**企业知识库 AI 助手**。实现中文 RAG 全链路优化、AI 回答自动引用来源、文档智能总结 Agent，Docker 一键部署。

### 技术亮点话术

```
1. 中文 RAG 全链路优化
   - 集成 BGE-M3 中文 Embedding 模型 + jieba 中文语义分块
   - 实现 HyDE（假设文档嵌入）检索增强，提升中文检索命中率
   - 设计中文 Prompt 模板，优化 LLM 中文回答质量

2. AI 回答引用溯源
   - 答案自动标注引用编号，关联来源文档、页码、原文片段
   - 前端引用卡片展示，点击可查看检索到的原始文本
   - 有效降低模型幻觉，提升答案可信度

3. 文档总结 Agent
   - 基于 tool-calling 模式实现文档自动总结
   - 结构化输出：文档摘要、核心观点、技术重点、关键问题
   - 支持上传后自动触发 + 对总结内容追问

4. 工程化实践
   - 在 16K+ Star 开源项目上做手术式改造
   - 保留核心架构，精准修改 ~15 个文件、新增 ~10 个文件
   - Docker Compose 一键部署，完整 README + Demo
```

### 面试追问准备

| 追问 | 回答要点 |
|------|---------|
| "为什么选 DocsGPT 而不是从零搭建？" | 实际工作中更多是在现有系统上迭代而非从零开发。DocsGPT 提供了成熟的文档解析/RAG/Agent 基础设施，我聚焦在差异化改造上——这更贴近真实工作场景 |
| "中文 RAG 和英文 RAG 有什么区别？" | 主要区别：1) 分词方式不同（jieba vs 空格）；2) Embedding 模型需要中文训练语料；3) Chunk 边界判断不同（中文标点 vs 英文单词）；4) Prompt 需要用中文指令风格 |
| "HyDE 是什么？为什么有效？" | 假设文档嵌入：先让 LLM 生成一个假设答案，用这个答案的 Embedding 去检索。有效因为假设答案与真实文档在语义空间更接近，比直接用问题的短向量检索效果更好 |
| "Agent 总结怎么实现的？" | 基于 tool-calling：Agent 调用 read_document 工具分段读取长文档 → 每段生成子总结 → 合并所有子总结 → LLM 整理为结构化输出。本质是多步推理 + 工具调用的组合 |
| "这个项目最大的挑战？" | 在成熟开源项目上做改造——不能破坏现有架构，同时要在精准的切入点实现差异化价值。考验的是代码阅读能力和架构判断力 |

---

## 七、时间投入估算

| 周次 | 核心任务 | 预计时间 |
|------|---------|---------|
| Week 1 | 中文 RAG 全链路 | 30-35 小时 |
| Week 2 | 引用来源 + 总结 Agent | 25-30 小时 |
| Week 3 | 前端打磨 + 工程化 | 20-25 小时 |
| Week 4 | 测试 + 文档 + 发布 | 15-20 小时 |
| **总计** | | **90-110 小时** |

> 按每天 3-4 小时业余时间计算，4 周可完成。

---

> **计划制定日期：** 2026-07-20
> **基于：** arc53/DocsGPT（16K+ Stars，MIT License）
> **MVP 范围：** 中文 RAG + 引用来源 + 文档总结 Agent + Docker 部署
> **不在范围：** 多租户、复杂权限、审计日志、监控系统、GraphRAG、Workflow
