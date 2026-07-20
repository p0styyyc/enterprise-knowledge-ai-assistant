# 🏭 Enterprise Knowledge AI Assistant

> **AI 应用工程师 作品集项目** | 基于 [DocsGPT](https://github.com/arc53/DocsGPT) (16K+ ⭐) 深度二次开发

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-blue" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.0-green" alt="Flask">
  <img src="https://img.shields.io/badge/React-19-blue" alt="React">
  <img src="https://img.shields.io/badge/PostgreSQL-16-PGVector" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker-Ready-blue" alt="Docker">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/Status-MVP-brightgreen" alt="Status">
</p>

---

## ✨ 项目简介

一个面向企业场景的 **中文智能知识库助手**。上传 PDF/Markdown 文档后，用自然语言提问，AI 基于文档内容精准回答，自动标注引用来源，支持一键生成文档总结。

**核心理念：不重复造轮子，在成熟开源项目上做精准的二次开发。**

---

## 🎯 Demo 预览

> 📸 截图位置（启动后补充）

| 功能 | 说明 | 截图 |
|------|------|------|
| 🇨🇳 中文问答 | 上传中文PDF → 中文提问 → 中文回答 | `docs/screenshots/1-chinese-qa.png` |
| 📎 引用来源 | 回答中标注 [文档名]，点击可查看原文 | `docs/screenshots/2-citations.png` |
| 🤖 文档总结 | 一键生成结构化摘要 + 核心观点 | `docs/screenshots/3-summary.png` |
| 🐳 Docker 部署 | 一条命令启动全部服务 | `docs/screenshots/4-docker.png` |

---

## 🚀 5 分钟快速开始

```bash
# 1. 克隆项目
git clone <your-fork-url>
cd DocsGPT

# 2. 配置环境变量
cp .env-template .env
# 编辑 .env: 填入 LLM API Key

# 3. 一键启动
docker compose up -d

# 4. 打开浏览器
# 前端: http://localhost:5173
# 后端: http://localhost:7091
```

**配置说明** (`.env` 关键项):

```bash
LLM_PROVIDER=openai                    # LLM 供应商
OPENAI_BASE_URL=https://api.xxx.com/v1 # API 地址（支持 DeepSeek 等）
OPENAI_API_KEY=sk-xxx                  # API Key
LLM_NAME=deepseek-chat                 # 模型名
EMBEDDINGS_NAME=huggingface_BAAI/bge-small-zh-v1.5  # 中文 Embedding
VECTOR_STORE=pgvector                  # 向量存储
```

---

## 🏗️ 系统架构

```
┌──────────────────────────────────────────────────────────────┐
│                     Frontend (React 19)                       │
│  ┌─────────────┐  ┌──────────────────┐  ┌────────────────┐  │
│  │  文档管理     │  │   智能对话         │  │  文档总结       │  │
│  │  - 上传/列表  │  │   - 引用标注      │  │   - 一键生成    │  │
│  │  - 处理状态   │  │   - 来源展示      │  │   - 结构化输出  │  │
│  └─────────────┘  └──────────────────┘  └────────────────┘  │
└────────────────────────────┬─────────────────────────────────┘
                             │ REST + SSE
                             ▼
┌──────────────────────────────────────────────────────────────┐
│                    Backend (Flask + Celery)                   │
│                                                               │
│  ┌──────────┐   ┌──────────────┐   ┌──────────────────┐    │
│  │ 文档解析  │   │  RAG 检索     │   │  Agent 层         │    │
│  │ Pipeline  │   │  Pipeline     │   │                   │    │
│  │           │   │               │   │  - ClassicAgent   │    │
│  │ PDF/MD→   │   │ Query→Rewrite │   │  - 文档总结Agent  │    │
│  │ Chunk→    │   │ →VectorSearch │   │  (新增 50行)     │    │
│  │ Embed→    │   │ →Prompt→LLM   │   │                   │    │
│  │ Store     │   │ →Answer       │   │                   │    │
│  └──────────┘   └──────────────┘   └──────────────────┘    │
└────────────────────────────┬─────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          ▼                  ▼                   ▼
   ┌───────────┐   ┌──────────────┐   ┌──────────────┐
   │ PostgreSQL │   │    Redis     │   │   LLM API    │
   │ + PGVector │   │  (Cache/Q)   │   │  (DeepSeek/  │
   │            │   │              │   │   OpenAI)    │
   └───────────┘   └──────────────┘   └──────────────┘
```

### RAG 问答流程

```
用户提问: "公司的年假政策是什么？"
    │
    ▼
1. Query Rewrite: LLM 结合对话历史改写成独立查询
    │
    ▼
2. Vector Search: BGE Embedding → PGVector cosine_similarity → Top-K chunks
    │
    ▼
3. Prompt 拼接: 检索文档 + 引用标注指令 → 完整 Prompt
    │
    ▼
4. LLM Generation: DeepSeek/GPT-4o 流式生成答案
    │
    ▼
5. Response: 答案 + 引用来源 [文档名] + 原文片段
```

---

## 💡 核心功能

### 1. 🇨🇳 中文 RAG 全链路

| 组件 | 方案 | 说明 |
|------|------|------|
| Embedding | `BAAI/bge-small-zh-v1.5` | 中文优化，仅 100MB，SentenceTransformer 本地运行 |
| LLM | DeepSeek-Chat / GPT-4o | 通过 OpenAI 兼容 API 调用 |
| Prompt | 中文专用模板 | `chat_combine_default_cn.txt`，强制中文回答 + 引用标注 |
| Chunk | DocsGPT 原生递归分块 | 段落→句子→Token 三级 fallback |

### 2. 📎 引用来源溯源

AI 回答中自动标注信息出处：
```
根据《员工手册》[员工手册.pdf]，年假为每年10天。
其中工作满1年不足10年的员工享受5天[考勤制度.pdf]。
```

前端侧栏展示完整引用列表：文档名 + 原文片段 + 相似度分数。

### 3. 🤖 文档总结 Agent

```
POST /api/summary  {"source_id": "xxx"}

→ 输出：
## 📄 文档摘要
## 🎯 核心观点
## 🔧 技术要点
## ❓ 关键问题
```

实现方式：读取文档全部 chunks → 拼接 → LLM 结构化总结。约 50 行 Python 代码。

### 4. 🐳 Docker 一键部署

```bash
docker compose up -d  # 启动 PostgreSQL + Redis + Backend + Worker + Frontend
```

---

## 🔧 技术栈

| 层级 | 技术 | 选型理由 |
|------|------|---------|
| **后端框架** | Python 3.12 + Flask | DocsGPT 原生，成熟稳定 |
| **异步任务** | Celery + Redis | 文档处理异步化，不阻塞 API |
| **数据库** | PostgreSQL 16 + PGVector | 业务数据 + 向量存储一体化 |
| **Embedding** | BGE-small-zh-v1.5 (100MB) | 中文优化，免费本地运行 |
| **LLM** | DeepSeek / OpenAI / Anthropic | 通过兼容 API 灵活切换 |
| **前端** | React 19 + TypeScript + Tailwind CSS | DocsGPT 原生 |
| **部署** | Docker Compose | 5 服务编排，一键启动 |

---

## 📂 项目结构（改动部分）

```
DocsGPT/
├── .env                          # [改] MVP 配置（中文Embedding + DeepSeek API）
├── application/
│   ├── app.py                    # [改] +2行：注册 summary 路由
│   ├── api/
│   │   └── summary.py            # [新] 文档总结 API（50行）
│   └── prompts/
│       └── chat_combine_default_cn.txt  # [新] 中文 Prompt 模板
├── README.md                     # [改] 重写为作品集风格
├── README_UPSTREAM.md            # [留] DocsGPT 原始 README
└── docs/
    └── screenshots/              # [新] Demo 截图
```

**总改动量：新增 3 个文件，修改 2 个文件，约 150 行代码。**

---

## 🎓 开发思路（面试重点）

### 为什么选 DocsGPT 而不是从零搭建？

> 实际 AI 应用工程师的工作更多是在现有系统上迭代，而非从零开发。DocsGPT 提供了成熟的文档解析/RAG/Agent 基础设施（15+ 文档格式、7 种向量存储、12 种 LLM 供应商），我聚焦在**差异化改造**上——这更贴近真实工作场景。

### 改了什么？为什么？

| 改造点 | 原因 | 代码量 |
|--------|------|--------|
| 中文 Embedding | 原默认英文模型对中文检索差 | **0 行**（改 env 配置） |
| 中文 Prompt 模板 | 引导 LLM 使用中文 + 标注引用 | 30 行 |
| 文档总结 API | 展示 Agent 能力（多步推理） | 50 行 |
| 引用格式增强 | 降低幻觉，提升可信度 | Prompt 内实现 |

### 技术决策

- **用 OpenAI 兼容 API 而非本地模型**：MVP 阶段优先验证功能，生产环境可切换本地模型降本
- **用 PGVector 而非 FAISS**：与 PostgreSQL 一体化，减少运维复杂度
- **不引入 LangChain/LangGraph**：DocsGPT 原生 Agent 框架已足够，减少依赖
- **不做前端大改**：DocsGPT 前端已成熟，MVP 聚焦后端差异化

---

## 📋 未来规划（不在 MVP 范围）

- [ ] LangGraph 多步推理 Agent
- [ ] HyDE 检索增强
- [ ] BGE-Reranker 重排序
- [ ] 知识图谱 GraphRAG
- [ ] 多知识库联合检索
- [ ] Grafana 监控面板

---

## 📄 License

MIT © 2026 | 基于 [arc53/DocsGPT](https://github.com/arc53/DocsGPT)
