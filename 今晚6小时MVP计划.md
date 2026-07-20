# 🎯 今晚 6 小时 MVP 冲刺计划

> 目标：可演示、可写简历 | 原则：能跑 > 完美

---

## 核心策略：最小改动，最大效果

**关键发现：DocsGPT 现有能力已覆盖大部分需求，不需要大改代码！**

| 需求 | DocsGPT 现状 | 改动量 |
|------|-------------|--------|
| 中文 PDF 上传 | 已有 PDF 解析器 | **0 行** |
| 中文 Embedding | 用 OpenAI `text-embedding-3-small`（支持中文，无需下载模型） | **0 行** |
| 中文问答 | Prompt 已写 "Respond in the same language" | **1 个文件**（中文 Prompt 模板） |
| 回答引用来源 | `format_docs_for_prompt` 已生成 `<document index="n">` + sources 已在 API 返回 | **30 行**（Prompt 增强引用格式） |
| 文档总结 | 无 | **50 行**（新增 API 端点） |
| README | 已有 | **重写** |
| 架构图 | 无 | **生成文本图** |

**总代码量：约 100 行新代码 + 1 个中文 Prompt 文件**

---

## ⏱ 6 小时详细计划

### Hour 1（19:00-20:00）：环境搭建，DocsGPT 跑起来

```
任务：
□ 进入 DocsGPT 目录
□ 复制 .env-template 为 .env
□ 配置 API_KEY（用 DeepSeek 或 OpenAI）
□ 配置 EMBEDDINGS_NAME=openai_text-embedding-3-small
□ docker compose up -d
□ 验证：浏览器打开 localhost:5173，英文问答 OK
```

**关键配置（.env）：**
```bash
LLM_PROVIDER=openai
API_KEY=sk-your-key-here
EMBEDDINGS_NAME=openai_text-embedding-3-small
EMBEDDINGS_BASE_URL=https://api.openai.com/v1
EMBEDDINGS_KEY=sk-your-key-here
VECTOR_STORE=pgvector
```

**为什么用 OpenAI Embedding 而不是下载中文模型？**
- `text-embedding-3-small` 支持中文，效果不错
- 无需下载 2GB 模型文件，节省 30-60 分钟
- 零代码改动，改 env 即可
- 面试时可以解释："MVP 阶段用 API 快速验证，生产可切换本地 BGE-M3"

---

### Hour 2（20:00-21:00）：中文问答跑通 + 截图

```
任务：
□ 准备 2-3 份中文 PDF 测试文档
□ 上传中文 PDF → 等待处理完成
□ 测试中文问答 5-10 个问题
□ 如果中文回答质量不够好 → 创建中文 Prompt 模板
□ 截图：上传界面、问答效果
```

**需要创建的文件（仅 1 个）：**

`application/prompts/chat_combine_default_cn.txt`：
```
你是企业知识库AI助手。严格基于提供的文档回答问题。

## 回答规则
- 基于<documents>中的文档内容回答，在引用处标注 [文档名]
- 如果文档中没有答案，明确说"文档中未找到相关信息"
- 使用中文回答，格式清晰

## 文档
<documents>
{{ source.summaries }}
</documents>

用户问题：{{ question }}
```

> **如果默认 Prompt 中文回答已经 OK，这个文件可以跳过！**

---

### Hour 3（21:00-22:00）：引用来源展示增强

```
任务：
□ 验证 sources 已在前端展示（DocsGPT 原生支持）
□ 增强 Prompt 强制 LLM 输出 [1] [2] 引用格式
□ 前端 tweak：确保引用卡片好看
□ 截图：引用来源展示效果
```

**修改文件：** `application/prompts/chat_combine_default_cn.txt`（在上一步基础上）

在 Prompt 中加入引用格式要求：
```
## 引用规则
- 引用文档时使用 [编号] 格式，如 [1]、[2]
- 每个关键信息都要标注来源文档名
- 格式示例："根据《员工手册》[1]，年假为10天"
```

**前端改动（可选，约 10 行）：**
- `frontend/src/conversation/ConversationBubble.tsx` 
- 确保 sources 侧栏展开时能显示文档名 + 页码 + 原文 snippet

---

### Hour 4（22:00-23:00）：文档总结功能

```
任务：
□ 新增 /api/summary 端点（约 50 行）
□ 前端文档列表增加"生成总结"按钮（约 20 行）
□ 测试：上传文档 → 点击总结 → 查看结构化输出
□ 截图：总结功能效果
```

**新增文件 1：** `application/api/summary.py`（约 50 行）

```python
"""文档总结 API - MVP 版本"""
from flask import request, jsonify
from application.llm.llm_creator import LLMCreator
from application.core.settings import settings
from application.vectorstore.vector_creator import VectorCreator

def register_summary_routes(app):
    @app.route('/api/summary', methods=['POST'])
    def summarize_document():
        """总结指定文档源的内容"""
        data = request.get_json()
        source_id = data.get('source_id')
        
        # 从向量库读取文档所有 chunks
        docsearch = VectorCreator.create_vectorstore(
            settings.VECTOR_STORE, source_id, settings.EMBEDDINGS_KEY
        )
        # 用空查询获取所有文档
        all_chunks = docsearch.search(" ", k=50)
        full_text = "\n\n".join([
            c.get("text", c.page_content if hasattr(c, 'page_content') else str(c))
            for c in all_chunks
        ])[:8000]  # 截断到 8000 字符
        
        # LLM 总结
        llm = LLMCreator.create_llm(
            settings.LLM_PROVIDER, api_key=settings.API_KEY
        )
        prompt = f"""请对以下文档内容生成结构化总结：

{full_text}

请按以下格式输出：
## 📄 文档摘要
（200字以内）

## 🎯 核心观点
- 观点1
- 观点2
- 观点3

## 🔧 技术要点
（如有技术内容，列出关键技术点）

## ❓ 关键问题
（文档涉及的主要问题或注意事项）
"""
        summary = llm.gen(model=settings.LLM_NAME, messages=[
            {"role": "user", "content": prompt}
        ])
        return jsonify({"summary": summary, "source_id": source_id})
```

**修改文件 1：** `application/app.py` — 注册路由（+2 行）

```python
from application.api.summary import register_summary_routes
register_summary_routes(app)
```

**前端改动（可选，约 20 行）：**
- 在文档列表项增加"📝 总结"按钮
- 点击调用 `/api/summary` → 弹出模态框展示总结

> **如果时间不够，总结功能可以先用 curl 命令演示！**

---

### Hour 5（23:00-00:00）：README + 架构图

```
任务：
□ 重写 README.md（作品集风格）
□ 生成 ASCII 架构图
□ 整理截图到 docs/screenshots/
□ 确保 GitHub 仓库 README 好看
```

**README 结构（作品集重点）：**
```markdown
# Enterprise Knowledge AI Assistant

> 基于 DocsGPT (16K+ Stars) 二次开发 | AI应用工程师作品集项目

## ✨ Demo 预览
[4张截图]

## 🎯 项目亮点
- 🇨🇳 中文RAG全链路
- 📎 AI回答自动引用来源
- 🤖 一键文档智能总结
- 🐳 Docker 5分钟部署

## 🏗️ 架构
[ASCII 架构图]

## 🚀 快速开始
docker compose up -d

## 🔧 技术栈
## 📖 改造说明（为什么选 DocsGPT、改了什么）
## 📸 更多截图
```

---

### Hour 6（00:00-01:00）：收尾 + 简历更新

```
任务：
□ 端到端测试：上传→问答→引用→总结→截图
□ Git commit + push
□ 更新简历项目经历部分
□ 准备面试话术（3分钟项目介绍）
```

---

## 📁 文件改动总清单

### 新建文件（3 个）

| 文件 | 行数 | 说明 |
|------|------|------|
| `application/prompts/chat_combine_default_cn.txt` | 15 | 中文 Prompt 模板 |
| `application/api/summary.py` | 50 | 文档总结 API |

### 修改文件（3 个）

| 文件 | 改动 | 说明 |
|------|------|------|
| `.env` | 改 5 行 | API Key + Embedding 配置 |
| `application/app.py` | +2 行 | 注册 summary 路由 |
| `README.md` | 重写 | 作品集风格 |

### 不改的文件（全部复用 DocsGPT）

- 文档解析管道 ✅
- RAG 检索链路 ✅
- LLM 调用层 ✅
- 前端对话 UI ✅
- Docker Compose ✅
- 数据库 Schema ✅

---

## 🎤 面试话术（提前准备）

### 30 秒版本
> 我基于 DocsGPT 做了一个企业知识库 AI 助手。支持上传中文文档、AI 问答自动引用来源、一键生成文档总结。Docker 一键部署，从零到跑通只需要 5 分钟。

### 3 分钟版本
> 这个项目的目标不是重复造轮子，而是展示我能在一个成熟开源项目上做精准的二次开发。DocsGPT 本身提供了文档解析和 RAG 基础能力，我做了三个关键改造：第一，切换中文 Embedding 并设计了中文 Prompt 模板，让中文文档的检索和回答质量大幅提升；第二，增强了引用溯源系统，AI 回答中会标注信息来自哪个文档，降低了模型幻觉；第三，新增了文档总结 Agent，上传长文档后可以一键生成结构化摘要。整个项目只改动了不到 200 行代码，但效果很直观——这个"小切口、深改造"的思路，也是我理解的 AI 应用工程师的核心能力：不是写最多的代码，而是用最少的改动创造最大的价值。

---

## ⚠️ 风险预案

| 风险 | 概率 | 应对 |
|------|------|------|
| Docker 启动失败 | 中 | 直接用 Python 启动后端 + pnpm 启动前端 |
| OpenAI API 不可用 | 中 | 用 DeepSeek API（已有配置） |
| Embedding 处理慢 | 低 | 用小于 5 页的 PDF 测试 |
| 中文回答质量差 | 低 | 优化 Prompt 模板 |
| 前端改不动 | 中 | 前端不改，只在后端验证功能 |

---

> **总代码量：< 200 行 | 新建文件：2 个 | 修改文件：3 个 | 时间：6 小时**
