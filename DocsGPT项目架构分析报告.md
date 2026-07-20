# DocsGPT 项目架构分析报告

> 分析日期：2026-07-20 | 版本：基于 `main` 分支浅克隆
> 仓库：https://github.com/arc53/DocsGPT | Stars: 16k+

---

## 一、项目目录说明

```
DocsGPT/                                  # 项目根目录
├── application/                          # 🔧 后端 — Flask REST API + Celery Worker
│   ├── agents/                           #   Agent 系统（6 种 Agent 类型 + 30+ 工具 + Workflow 引擎）
│   │   ├── agent_creator.py              #     Agent 工厂
│   │   ├── agentic_agent.py              #     tool-calling Agent（OpenAI function-call 风格）
│   │   ├── classic_agent.py              #     经典 RAG Agent
│   │   ├── workflow_agent.py            #     可视化 Workflow 编排 Agent
│   │   ├── research_agent.py            #     深度研究 Agent（多步推理）
│   │   ├── headless_runner.py           #     无头执行器（Webhook/Scheduler 共用）
│   │   ├── scheduler_utils.py           #     调度工具集
│   │   ├── default_tools.py             #     默认工具注册
│   │   ├── tool_executor.py            #     三阶段工具执行器（propose→execute→confirm）
│   │   ├── tools/                        #     30+ 内置工具
│   │   │   ├── api_tool.py              #       API 调用工具
│   │   │   ├── internal_search.py       #       内部文档搜索
│   │   │   ├── read_document.py         #       文档读取/解析
│   │   │   ├── read_webpage.py          #       网页抓取
│   │   │   ├── memory.py                #       持久化记忆
│   │   │   ├── code_executor.py         #       代码执行（沙箱）
│   │   │   ├── brave.py / duckduckgo.py #       网络搜索
│   │   │   ├── wiki.py                  #       Wiki 读写
│   │   │   ├── notes.py / todo_list.py  #       笔记/待办
│   │   │   ├── postgres.py              #       PostgreSQL 查询
│   │   │   ├── telegram.py / ntfy.py    #       消息通知
│   │   │   ├── mcp_tool.py              #       MCP 协议工具
│   │   │   ├── scheduler.py             #       任务调度
│   │   │   ├── artifact_generator.py    #       产物生成
│   │   │   └── remote_device.py         #       远程设备控制
│   │   └── workflows/                    #     Workflow 执行引擎
│   │       ├── workflow_engine.py       #       DAG 执行引擎
│   │       ├── node_agent.py            #       节点 Agent
│   │       └── cel_evaluator.py         #       CEL 条件表达式求值
│   ├── api/                             #   API 路由层（Flask Blueprints）
│   │   ├── answer/                      #     核心问答 API (/api/answer)
│   │   │   ├── routes/answer.py         #       答案生成（含 tool continuation）
│   │   │   ├── routes/search.py         #       搜索端点
│   │   │   ├── routes/stream.py         #       SSE 流式重连
│   │   │   └── services/                #       服务层
│   │   │       ├── stream_processor.py  #         流处理编排
│   │   │       ├── prompt_renderer.py   #         Prompt 渲染
│   │   │       ├── conversation_service.py #     对话管理
│   │   │       └── compression/         #         上下文压缩（Token 窗口管理）
│   │   ├── user/                        #     用户资源 API
│   │   │   ├── agents/                  #       Agent CRUD + 分享 + 导入导出
│   │   │   ├── sources/                 #       文档源管理 + 上传 + 检索测试
│   │   │   ├── conversations/           #       对话管理
│   │   │   ├── tools/                   #       工具配置 + MCP
│   │   │   ├── workflows/              #        Workflow 管理
│   │   │   ├── schedules/              #        定时任务
│   │   │   ├── teams/                  #        团队管理
│   │   │   ├── prompts/                #        Prompt 模板
│   │   │   ├── models/                 #        自定义模型 (BYOM)
│   │   │   ├── analytics/              #        使用分析
│   │   │   └── attachments/            #        附件管理
│   │   ├── admin/                       #     管理后台 (/api/admin)
│   │   ├── v1/                          #     OpenAI 兼容 API (/v1/chat/completions)
│   │   ├── oidc/                        #     OIDC/SSO 认证
│   │   ├── scim/                        #     SCIM 2.0 自动配置
│   │   ├── devices/                     #     远程 CLI 设备配对
│   │   ├── internal/                    #     内部端点（Worker 回调）
│   │   ├── events/                      #     SSE 事件发布
│   │   └── connector/                   #     OAuth 连接器回调
│   ├── core/                            #   核心配置
│   │   ├── settings.py                  #     全局配置（Pydantic Settings，70+ 配置项）
│   │   ├── model_registry.py           #      模型注册表
│   │   ├── model_yaml.py               #      模型 YAML 加载
│   │   ├── logging_config.py           #      日志配置（OpenTelemetry）
│   │   ├── db_uri.py                    #      DB URI 标准化
│   │   └── url_validation.py           #      URL 安全验证
│   ├── llm/                             #   LLM 抽象层
│   │   ├── llm_creator.py               #     LLM 工厂（支持 BYOM 模型注册表解析）
│   │   ├── base.py                      #     LLM 基类（token 追踪 + fallback）
│   │   ├── openai.py                    #     OpenAI 实现
│   │   ├── anthropic.py                 #     Anthropic Claude 实现
│   │   ├── google_ai.py                #     Google Gemini 实现
│   │   ├── groq.py / novita.py         #     Groq / Novita
│   │   ├── llama_cpp.py                #     本地 LlamaCpp
│   │   ├── open_router.py              #     OpenRouter
│   │   ├── sagemaker.py                #     AWS SageMaker
│   │   ├── premai.py                   #     PremAI
│   │   ├── handlers/                    #     响应解析 Handler
│   │   │   ├── openai.py               #       OpenAI 响应解析
│   │   │   ├── google.py               #       Google 响应解析
│   │   │   └── handler_creator.py      #       Handler 工厂
│   │   └── providers/                   #     供应商插件注册（12+ 个）
│   ├── retriever/                       #   检索器系统
│   │   ├── dispatcher.py               #     多源分发调度器（按 retriever 类型分组）
│   │   ├── classic_rag.py              #     经典向量检索
│   │   ├── hybrid_rag.py               #     混合检索（RRF 融合 Vector + Keyword）
│   │   ├── graph_rag.py               #     知识图谱检索
│   │   ├── retriever_creator.py        #     检索器工厂
│   │   └── stages/prescreen.py         #     预筛选阶段（候选→精选）
│   ├── parser/                          #   文档解析管道
│   │   ├── document_reader.py           #     文档读取器（多种格式）
│   │   ├── embedding_pipeline.py       #     嵌入管道（断点续传 + 心跳）
│   │   ├── chunking.py / chunking_strategies.py # 分块策略
│   │   ├── file/                        #     文件解析器（15+ 格式）
│   │   │   ├── bulk.py                  #       批量文件读取
│   │   │   ├── docling_parser.py       #       Docling 通用解析
│   │   │   ├── docs_parser.py          #       DOCX 解析
│   │   │   ├── epub_parser.py          #       EPUB 解析
│   │   │   ├── html_parser.py          #       HTML 解析
│   │   │   ├── markdown_parser.py      #       Markdown 解析
│   │   │   ├── pptx_parser.py          #       PPTX 解析
│   │   │   ├── image_parser.py         #       图片 OCR 解析
│   │   │   ├── audio_parser.py         #       音频转录
│   │   │   ├── json_parser.py          #       JSON 解析
│   │   │   ├── rst_parser.py           #       RST 解析
│   │   │   ├── tabular_parser.py       #       CSV/XLSX 解析
│   │   │   └── openapi3_parser.py      #       OpenAPI3 规范解析
│   │   ├── remote/                      #     远程数据源
│   │   │   ├── web_loader.py            #       Web 页面
│   │   │   ├── crawler_loader.py       #       Web 爬虫
│   │   │   ├── sitemap_loader.py       #       Sitemap
│   │   │   ├── github_loader.py        #       GitHub 仓库
│   │   │   ├── reddit_loader.py        #       Reddit
│   │   │   ├── s3_loader.py            #       AWS S3
│   │   │   └── telegram.py             #       Telegram
│   │   └── connectors/                  #     OAuth 连接器
│   │       ├── confluence/              #       Confluence
│   │       ├── google_drive/           #       Google Drive
│   │       └── share_point/            #       SharePoint
│   ├── vectorstore/                     #   向量存储（7 种后端）
│   │   ├── faiss.py                     #     FAISS（本地）
│   │   ├── pgvector.py                 #     PGVector
│   │   ├── qdrant.py                   #     Qdrant
│   │   ├── milvus.py                   #     Milvus
│   │   ├── mongodb.py                  #     MongoDB Atlas
│   │   ├── elasticsearch.py            #     Elasticsearch
│   │   ├── lancedb.py                  #     LanceDB
│   │   ├── embeddings_local.py         #     本地嵌入（HuggingFace）
│   │   └── vector_creator.py           #     向量存储工厂
│   ├── graphrag/                        #   GraphRAG 知识图谱
│   │   ├── extraction.py               #     LLM 驱动的实体/关系抽取
│   │   └── store.py                    #     图存储（PGVector 节点+关系表）
│   ├── storage/                         #   持久化层
│   │   ├── db/                          #     PostgreSQL（40+ 仓库类）
│   │   │   ├── models.py               #       SQLAlchemy Core 表定义（25+ 表）
│   │   │   ├── bootstrap.py            #       自动建库 + Alembic 迁移
│   │   │   ├── engine.py               #       数据库引擎
│   │   │   ├── session.py              #       会话管理
│   │   │   ├── source_config.py        #       源配置（Pydantic 模型）
│   │   │   └── repositories/           #       仓库层（类型化 CRUD）
│   │   ├── local.py                    #     本地文件存储
│   │   └── s3.py                       #     S3 存储
│   ├── streaming/                       #   SSE 流式基础设施
│   │   ├── broadcast_channel.py        #     Redis PubSub 广播
│   │   ├── event_replay.py            #     事件回放（断线重连）
│   │   ├── message_journal.py          #     消息日志
│   │   └── sse_keepalive.py           #     SSE 心跳
│   ├── sandbox/                         #   代码执行沙箱
│   │   ├── jupyter_gateway.py          #     Jupyter Gateway
│   │   ├── daytona.py                  #     Daytona
│   │   └── artifacts_capture.py       #     产物捕获
│   ├── stt/                             #   语音转文字
│   │   ├── faster_whisper_stt.py       #     Faster Whisper
│   │   └── openai_stt.py              #     OpenAI Whisper API
│   ├── tts/                             #   文字转语音
│   │   ├── elevenlabs.py              #     ElevenLabs
│   │   └── google_tts.py              #     Google TTS
│   ├── security/                        #   安全模块
│   │   ├── encryption.py              #     AES-CBC 凭证加密
│   │   └── safe_url.py                #     URL 验证 + DNS Rebinding 防护
│   ├── templates/                       #   Jinja2 模板引擎
│   ├── alembic/                         #   DB 迁移（25 个版本）
│   ├── worker.py                        #   Celery Worker 任务（8 种）
│   ├── app.py                          #   Flask 应用入口
│   ├── celery_init.py                  #   Celery 初始化
│   └── version.py                      #   版本号
├── frontend/                            # 🎨 前端 — React 19 + TypeScript 6 + Vite 8
│   └── src/
│       ├── App.tsx                      #   根组件 + 路由
│       ├── conversation/               #    对话页面
│       ├── agents/                     #    Agent Builder（AgentCard/AgentsList/Workflow）
│       ├── admin/                      #    管理后台
│       ├── settings/                   #    设置页面
│       ├── components/                 #    通用组件（Navigation/UploadToast 等）
│       ├── api/                        #    API 客户端
│       │   ├── client.ts              #      Axios 实例
│       │   └── endpoints.ts           #      端点定义
│       ├── events/                    #      SSE 事件订阅
│       ├── hooks/                     #     自定义 Hooks
│       └── locale/                    #      国际化
├── extensions/                         # 🔌 扩展
│   ├── chatwoot/                      #    ChatWoot 集成
│   └── react-widget/                  #    可嵌入 React 聊天组件
├── deployment/                         # 🚀 部署配置
│   ├── docker-compose.yaml            #    主 Docker Compose
│   ├── docker-compose-dev.yaml        #    开发环境
│   ├── docker-compose-local.yaml      #    本地 LLM 环境
│   └── k8s/                           #    Kubernetes 配置
├── tests/                              # 🧪 测试（300+ 文件）
│   ├── e2e/                           #    Playwright E2E 测试
│   ├── integration/                   #    集成测试
│   ├── api/                           #    API 测试
│   ├── agents/                        #    Agent 测试
│   ├── llm/                           #    LLM 测试
│   ├── parser/                        #    解析器测试
│   ├── retriever/                     #    检索器测试
│   ├── vectorstore/                   #    向量存储测试
│   ├── storage/db/repositories/       #    仓库层测试
│   └── worker/                        #    Worker 测试
├── scripts/                            # 📜 运维脚本
│   ├── db/                            #    数据库迁移/回填
│   ├── e2e/                           #    E2E 测试工具
│   └── grant_admin.py                #    管理员授权
├── docs/                               # 📖 文档
├── prompts/                            # 💬 Prompt 模板文件
│   ├── chat_combine_default.txt       #    默认 RAG Prompt
│   ├── chat_combine_creative.txt      #    创意模式 Prompt
│   ├── chat_combine_strict.txt        #    严格模式 Prompt
│   └── agentic/                       #    Agentic 模式 Prompt
├── setup.sh / setup.ps1               # 一键安装脚本
└── .env-template                       # 环境变量模板
```

---

## 二、后端启动流程

```
┌─────────────────────────────────────────────────────────────────────┐
│                      DocsGPT 后端启动全流程                           │
└─────────────────────────────────────────────────────────────────────┘

1. 环境加载
   ├── dotenv.load_dotenv()                   # 加载 .env 文件
   ├── platform.system() == "Windows"
   │   └── pathlib.PosixPath = pathlib.WindowsPath  # Windows 兼容
   └── setup_logging()                         # 初始化 OpenTelemetry 日志

2. 数据库自举 (ensure_database_ready)
   ├── AUTO_CREATE_DB=True (默认)
   │   ├── 连接 PostgreSQL → 探测目标 DB 是否存在
   │   ├── 如果是 InvalidCatalogName (3D000)
   │   │   ├── 连接 postgres 维护库
   │   │   ├── CREATE DATABASE <name> (AUTOCOMMIT)
   │   │   └── 处理并发竞争 (DuplicateDatabase)
   │   └── 如果缺少 CREATEDB 权限 → 报错退出
   └── AUTO_MIGRATE=True (默认)
       ├── 读取 alembic.ini → 定位迁移脚本
       ├── 检查当前版本 vs head 版本
       ├── 如果已是最新 → 跳过
       └── 否则 → alembic upgrade head (25 个迁移)

3. 默认工具验证
   └── validate_default_chat_tools()
       └── 验证 DEFAULT_CHAT_TOOLS 环境变量中的工具配置合法

4. Flask 应用创建
   ├── app = Flask(__name__)
   ├── 注册 8 个 Blueprint:
   │   ├── user       (/api/user/*)          # 用户资源管理
   │   ├── answer     (/api/answer)          # 问答核心
   │   ├── events     (/api/events/*)         # SSE 事件
   │   ├── internal   (/api/internal/*)       # Worker 内部回调
   │   ├── connector  (/api/connector/*)      # OAuth 回调
   │   ├── devices    (/api/devices/*)        # 远程设备
   │   ├── oidc       (/api/auth/oidc/*)      # SSO 登录
   │   ├── scim       (/scim/v2/*)            # 用户自动配置
   │   └── v1         (/v1/*)                 # OpenAI 兼容 API
   ├── 注册 Admin Namespace (Flask-RESTX)
   └── Celery 配置 (Broker/Backend/Mongo)

5. 认证初始化
   ├── AUTH_TYPE == "simple_jwt" | "session_jwt" | "oidc"
   │   ├── 读取/生成 JWT_SECRET_KEY (.jwt_secret_key)
   │   └── simple_jwt → 预生成 local token
   └── AUTH_TYPE == "oidc"
       └── 验证 OIDC_ISSUER / OIDC_CLIENT_ID / OIDC_FRONTEND_URL

6. 中间件注册 (按 Flask 注册顺序执行)
   ├── _bind_log_context          # 绑定 activity_id + endpoint
   ├── enforce_stt_request_size_limits  # STT 文件大小检查
   ├── authenticate_request       # JWT/Device/OIDC/SCIM 解密验证
   │   ├── /v1/*          → 跳过 (API key 认证)
   │   ├── /api/devices/* → Device session token
   │   ├── /api/auth/oidc/* → 跳过 (登录流程)
   │   └── 其他           → JWT 解码 + RBAC 角色解析
   ├── _bind_user_id_to_log_context  # 绑定 user_id
   └── after_request → CORS 头

7. 路由端点
   ├── GET  /              → 重定向到 localhost:5173 (前端)
   ├── GET  /api/health    → {"status": "ok"}
   └── GET  /api/config    → 认证类型/GraphRAG/Hybrid 可用性

8. Worker 进程 (独立进程)
   ├── celery -A application.app.celery worker
   ├── 队列: docsgpt (默认) + parsing (解析)
   ├── Beat Scheduler: RedBeat (Redis-backed)
   └── 任务注册:
       ├── ingest                  # 文件上传嵌入
       ├── ingest_remote           # 远程数据源
       ├── ingest_connector_task   # OAuth 连接器
       ├── reingest_source_task    # 增量重新索引
       ├── extract_graph           # GraphRAG 抽取
       ├── agent_webhook_worker    # Agent Webhook
       ├── parse_document          # 文档解析
       ├── reembed_wiki_page       # Wiki 页面重嵌入
       ├── convert_source_to_wiki  # 源→Wiki 转换
       ├── sync_worker             # 定时同步
       ├── mcp_oauth               # MCP OAuth
       └── attachment_worker       # 附件处理
```

### 每次请求的完整生命周期

```
HTTP Request
  → _bind_log_context (activity_id)
  → enforce_stt_request_size_limits
  → authenticate_request
      ├── JWT 验证
      ├── OIDC session 吊销检查
      └── RBAC 角色解析 (resolve_roles)
  → _bind_user_id_to_log_context
  → Route Handler (如 /api/answer)
  → after_request (CORS)
  → _reset_log_context (teardown)
→ HTTP Response
```

---

## 三、前端启动流程

```
┌─────────────────────────────────────────────────────────────────────┐
│                     DocsGPT 前端启动全流程                            │
└─────────────────────────────────────────────────────────────────────┘

1. Vite 开发服务器启动
   ├── npm run dev → vite
   ├── 读取 .env.development
   │   └── VITE_API_HOST=http://localhost:7091
   └── 端口: 5173

2. React 应用挂载 (App.tsx)
   ├── useDarkTheme()              # 暗色主题检测
   ├── <AuthWrapper>
   │   ├── useTokenAuth()          # JWT/OIDC 认证流程
   │   │   ├── oidcFailed?        → 显示 SSO 登录按钮
   │   │   ├── isAuthLoading?     → 显示 Spinner
   │   │   └── 认证成功            → <EventStreamProvider>
   │   └── useDataInitializer()    # 加载用户数据
   │       ├── GET /api/config     # 获取部署配置
   │       ├── GET /api/user/me    # 用户信息
   │       ├── GET /api/user/agents  # Agent 列表
   │       ├── GET /api/user/sources # 文档源列表
   │       └── GET /api/user/prompts # Prompt 模板
   └── <Routes>
       ├── /                          → <Conversation /> (首页对话)
       ├── /c/:conversationId         → <Conversation /> (指定对话)
       ├── /agents/:agentId/c/:id     → <Conversation /> (Agent 对话)
       ├── /settings/*                → <Setting />
       ├── /teams                     → <Teams />
       ├── /agents/*                  → <Agents />
       ├── /admin/*                   → <Admin /> (RBAC 控制)
       ├── /share/:identifier         → <SharedConversation />
       └── /shared/agent/:agentId     → <SharedAgentGate />

3. 对话页 (Conversation) 核心流程
   ├── 用户输入 → POST /api/answer
   │   ├── 请求体: {question, history, conversation_id, chunks, agent_id, ...}
   │   └── 响应: {answer, sources, conversation_id, tool_calls, thought}
   ├── SSE 事件订阅 (EventStreamProvider)
   │   ├── source.ingest.*   → 文档上传进度 Toast
   │   ├── attachment.*      → 附件处理进度
   │   ├── graph.extract.*   → GraphRAG 构建进度
   │   └── tool.approval.*   → 工具审批通知
   └── Tool Continuation (多轮工具调用)
       └── POST /api/answer + tool_actions → 继续对话

4. 技术栈一览
   ├── React 19 + TypeScript 6.0
   ├── Vite 8.0 (构建)
   ├── Redux Toolkit (状态管理)
   ├── React Router 7 (路由)
   ├── Tailwind CSS 4 + Radix UI + Shadcn (UI)
   ├── ReactFlow (Workflow Builder)
   ├── react-force-graph-2d (GraphRAG 可视化)
   ├── Chart.js (Analytics 图表)
   ├── react-markdown + rehype-katex (Markdown 渲染)
   ├── i18next (国际化)
   └── Vitest + Playwright (测试)
```

---

## 四、RAG 完整链路

```
用户问题: "什么是 GraphRAG？"
    │
    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 1. Query 处理                                                           │
│                                                                          │
│ POST /api/answer {                                                      │
│   question: "什么是 GraphRAG？",                                         │
│   history: [...],         # 对话历史                                    │
│   conversation_id: "xxx", # 会话ID                                       │
│   agent_id: "yyy",        # Agent ID                                    │
│   active_docs: "zzz",     # 激活的文档源                                 │
│   chunks: 2,              # 检索chunk数                                  │
│   retriever: "classic"    # 检索器类型                                   │
│ }                                                                        │
│     │                                                                    │
│     ▼                                                                    │
│ StreamProcessor.build_agent()                                            │
│   ├── 解析 agent_config (从 DB 加载 Agent 配置)                          │
│   ├── 解析 per-source retrieval config (如有)                             │
│   ├── 加载 conversation history                                         │
│   ├── 解析 active_docs (文档源列表)                                       │
│   └── 构建 Agent 实例 (AgentCreator)                                     │
│     │                                                                    │
│     ▼                                                                    │
│ Query Rephrase (Condense)                                                │
│   ├── IF chat_history 存在 AND chunks > 0 AND vectorstores 存在          │
│   │   └── LLM.gen(model, messages=[                                      │
│   │       {role: "system", content: "Given conversation history,         │
│   │         rephrase to standalone search query..."},                    │
│   │       {role: "user", content: "什么是 GraphRAG？"}                    │
│   │     ])                                                               │
│   │   → "GraphRAG 是什么？它和传统 RAG 有什么区别？"                      │
│   │   (token_usage.source = "rag_condense")                              │
│   └── ELSE → 使用原始问题                                                │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 2. Dispatcher (检索调度)                                                 │
│                                                                          │
│ Dispatcher.search(query)                                                 │
│   ├── _build_groups(): 按 retriever 类型分组 sources                     │
│   │   ├── ClassicRAG  sources → "classic" 组                            │
│   │   ├── HybridRAG   sources → "hybrid" 组                             │
│   │   └── GraphRAG    sources → "graphrag" 组                           │
│   │                                                                      │
│   ├── _budget_for_group(): 分配 Token 预算                               │
│   │   ├── 1 组    → 全部 doc_token_limit (默认 50000)                    │
│   │   └── N 组    → 平均分配 (余数给前面的组)                             │
│   │                                                                      │
│   └── 对每个组:                                                           │
│       ├── 构建 Retriever 实例 (per_source_retrieval 配置注入)             │
│       ├── retriever.search() → docs                                      │
│       ├── _run_stages(): 后处理 (prescreen 预筛选/rerank)                 │
│       └── 合并结果 + Token Budget 截断                                    │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 3. Vector Search (ClassicRAG._get_data)                                 │
│                                                                          │
│ 对每个 vectorstore:                                                      │
│   ├── src_k = max(chunks_per_source, prescreen.candidate_k)              │
│   ├── k = min(max(src_k * 2, 20), 500)   # over-fetch 2x，最少 20       │
│   ├── docsearch.search(question, k)       # 向量相似度检索               │
│   │   ├── PGVector:  cosine_similarity + score_threshold                │
│   │   ├── FAISS:     IndexFlatIP / IndexIVFFlat                        │
│   │   ├── Qdrant:    /points/search API                                │
│   │   ├── Milvus:    collection.search()                               │
│   │   └── ...                                                           │
│   ├── 结果处理:                                                          │
│   │   ├── 去重 (元数据)                                                   │
│   │   ├── 添加 labels (filename, title, source, chunk_id)               │
│   │   ├── Token Budget 累计检查                                          │
│   │   └── 达到 doc_token_limit * 0.9 → 停止                              │
│   └── 返回: [{text, filename, title, source, score?, score_kind?}, ...]  │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 4. HybridRAG 增强 (如选择 hybrid)                                        │
│                                                                          │
│ HybridRetriever._fetch_candidates()  # 重写 ClassicRAG 的候选获取        │
│   ├── vector_hits = docsearch.search(q, k)      # 向量检索              │
│   ├── keyword_hits = docsearch.keyword_search(q, k)  # 关键词检索       │
│   └── fuse_with_scores(vector_hits, keyword_hits)  # RRF 融合           │
│       ├── 公式: RRF(d) = Σ 1/(60 + rank_i(d))                          │
│       ├── 排名: 按 Fused Score 降序                                      │
│       └── 返回: [(doc, fused_score), ...]                               │
│                                                                          │
│ GraphRAGRetriever (如选择 graphrag)                                      │
│   ├── 查询 GraphStore.get_entities(question)                            │
│   ├── 查询 GraphStore.get_chunks_for_entities(entity_ids)               │
│   └── 返回: 知识图谱相关的 chunk 列表                                     │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 5. Context Compression (可选)                                            │
│                                                                          │
│ CompressionOrchestrator                                                  │
│   ├── TokenCounter: 计算上下文 token 数                                  │
│   ├── ThresholdChecker: 是否超过阈值 (model max_tokens * 0.8)           │
│   ├── MessageBuilder: 构建压缩消息                                       │
│   │   ├── 保留: system prompt + 检索文档                                 │
│   │   ├── 截断: 最早的历史消息 (FIFO)                                     │
│   │   └── 摘要: 被截断部分生成 LLM 摘要                                   │
│   └── 返回: 压缩后的 messages 列表                                        │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 6. Prompt 构建                                                           │
│                                                                          │
│ PromptRenderer.render(prompt_template, {                                 │
│   docs: format_docs_for_prompt(retrieved_docs),  # 格式化检索文档        │
│   question: "什么是 GraphRAG？",                                         │
│   history: [...],                                # 对话历史              │
│   passthrough: {...}                             # 动态参数注入          │
│ })                                                                       │
│                                                                          │
│ Prompt 模板 (chat_combine_default.txt):                                   │
│ ┌──────────────────────────────────────────────────────────────────┐     │
│ │ You are an AI assistant. Answer the question based on the        │     │
│ │ provided documents. If you cannot find the answer, say so.       │     │
│ │                                                                   │     │
│ │ Documents:                                                        │     │
│ │ {docs}                                                            │     │
│ │                                                                   │     │
│ │ Question: {question}                                              │     │
│ │                                                                   │     │
│ │ Answer:                                                           │     │
│ └──────────────────────────────────────────────────────────────────┘     │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 7. LLM Generation                                                        │
│                                                                          │
│ AgenticAgent / ClassicAgent                                              │
│   ├── agent.gen(model, messages, tools, ...)                             │
│   │   ├── OpenAI:      client.chat.completions.create(stream=True)       │
│   │   ├── Anthropic:   client.messages.create(stream=True)               │
│   │   ├── Google:      client.models.generate_content(stream=True)       │
│   │   └── ...                                                           │
│   │                                                                      │
│   ├── Tool Calling Loop (AgenticAgent):                                  │
│   │   ┌─────────────────────────────────────────────┐                   │
│   │   │ while pending_tool_calls:                   │                   │
│   │   │   ├── LLM 返回 tool_call                     │                   │
│   │   │   ├── ToolExecutor.propose(call_id, ...)    │                   │
│   │   │   ├── ToolExecutor.execute(call_id, ...)    │                   │
│   │   │   ├── ToolExecutor.confirm(call_id, ...)    │                   │
│   │   │   └── 结果注入 messages → 继续 LLM          │                   │
│   │   └─────────────────────────────────────────────┘                   │
│   │                                                                      │
│   ├── Response Handler (解析供应商格式)                                   │
│   │   ├── OpenAI Handler:  content + tool_calls + reasoning              │
│   │   └── Google Handler:  parts + functionCall                         │
│   │                                                                      │
│   └── Token Usage 追踪                                                   │
│       ├── prompt_tokens + generated_tokens                               │
│       ├── source = "agent_stream"                                        │
│       ├── request_id (流级别关联)                                         │
│       └── INSERT INTO token_usage                                       │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ 8. Answer 返回                                                           │
│                                                                          │
│ SSE Stream / JSON Response:                                              │
│ {                                                                        │
│   "answer": "GraphRAG 是一种融合知识图谱的 RAG 方法...",                  │
│   "sources": [                                                           │
│     {                                                                    │
│       "text": "...",         # 检索到的原文                              │
│       "filename": "graphrag-paper.pdf",                                  │
│       "title": "GraphRAG: ...",                                          │
│       "source": "source-uuid",                                           │
│       "score": 0.87,         # 相似度分数 (可选)                          │
│       "score_kind": "cosine" # 分数类型                                  │
│     }                                                                    │
│   ],                                                                     │
│   "conversation_id": "xxx",  # 持久化的会话ID                             │
│   "tool_calls": [...],       # 工具调用记录                              │
│   "thought": "..."           # 思考过程 (可选)                           │
│ }                                                                        │
└─────────────────────────────────────────────────────────────────────────┘
```

### 关键流程总结

| 环节 | 核心组件 | 关键文件 |
|------|---------|---------|
| **Query 处理** | StreamProcessor → build_agent() | `api/answer/services/stream_processor.py` |
| **Query Rewrite** | ClassicRAG._rephrase_query() | `retriever/classic_rag.py:119` |
| **检索调度** | Dispatcher.search() | `retriever/dispatcher.py:284` |
| **向量搜索** | VectorCreator → PGVector/Faiss/... | `vectorstore/vector_creator.py` |
| **混合融合** | HybridRetriever RRF k=60 | `retriever/hybrid_rag.py:28` |
| **图检索** | GraphStore 实体/关系遍历 | `graphrag/store.py` |
| **上下文压缩** | CompressionOrchestrator | `api/answer/services/compression/orchestrator.py` |
| **Prompt 构建** | PromptRenderer + Jinja2 Templates | `api/answer/services/prompt_renderer.py` |
| **LLM 调用** | LLMCreator → Handler → 流式解析 | `llm/llm_creator.py` + `llm/handlers/` |
| **答案返回** | SSE Stream + Source Citations | `api/answer/routes/answer.py` |

---

## 五、使用的大模型接口

### 5.1 LLM 供应商一览

| 供应商 | 实现文件 | 环境变量 KEY | 特点 |
|--------|---------|-------------|------|
| **OpenAI** | `llm/openai.py` | `API_KEY` | GPT-4o/GPT-4/GPT-3.5, streaming |
| **Anthropic Claude** | `llm/anthropic.py` | `ANTHROPIC_API_KEY` | Claude Opus/Sonnet/Haiku, tool-use |
| **Google Gemini** | `llm/google_ai.py` | `GOOGLE_API_KEY` | Gemini 2.5/2.0, 1M context |
| **Groq** | `llm/groq.py` | `GROQ_API_KEY` | 高速推理 (Llama/Mixtral) |
| **Novita** | `llm/novita.py` | `NOVITA_API_KEY` | 多模型 API 聚合 |
| **OpenRouter** | `llm/open_router.py` | `OPENROUTER_API_KEY` | 多供应商网关 |
| **LlamaCpp** | `llm/llama_cpp.py` | `LLM_PATH` | 本地 GGUF 模型 |
| **Ollama** | 通过 OpenAI Compatible | `OLLAMA_API_KEY` | 本地模型 (openai_compatible) |
| **AWS SageMaker** | `llm/sagemaker.py` | `SAGEMAKER_ENDPOINT` | AWS 托管模型 |
| **PremAI** | `llm/premai.py` | `PREMAI_API_KEY` | 企业 AI 平台 |
| **HuggingFace** | 通过 OpenAI Compatible | `HUGGINGFACE_API_KEY` | TGI/IEI 端点 |
| **DocsGPT Cloud** | `llm/docsgpt_provider.py` | - | 官方托管服务 |
| **自定义 BYOM** | `llm/providers/openai_compatible.py` | 用户配置 | OpenAI 兼容 API |

### 5.2 模型解析架构

```
LLMCreator.create_llm(type, api_key, user_api_key, decoded_token, model_id, ...)
    │
    ├── 1. 插件查找: PROVIDERS_BY_NAME[type]
    │       { "openai": Provider, "anthropic": Provider, ... }
    │
    ├── 2. 模型注册表解析 (ModelRegistry)
    │       ├── model_id 存在?
    │       │   ├── source == "builtin"  → 使用内置配置
    │       │   └── source == "user"     → BYOM 用户自定义
    │       │       ├── model.api_key    → 覆盖默认 API key
    │       │       ├── model.base_url   → 自定义端点 (安全验证)
    │       │       └── model.upstream_model_id → 映射到供应商模型名
    │       └── model_id 不存在 → 使用默认
    │
    ├── 3. URL 安全验证 (BYOM)
    │       ├── validate_user_base_url() → 检查 SSRF/DNS Rebinding
    │       └── pinned_httpx_client()    → IP 绑定防 DNS 重绑定
    │
    └── 4. 构建 LLM 实例
            ├── capabilities 注入 (支持 vision/tool_calling/streaming)
            └── _canonical_model_id 用于 token_usage 归因
```

### 5.3 Embedding 模型

| 选项 | 配置 | 说明 |
|------|------|------|
| **HuggingFace 本地** | `EMBEDDINGS_NAME=huggingface_sentence-transformers/all-mpnet-base-v2` | 默认，768 维 |
| **OpenAI Embeddings** | `EMBEDDINGS_NAME=openai_text-embedding-3-small` | 远程 API |
| **自定义远程** | `EMBEDDINGS_BASE_URL=...` + `EMBEDDINGS_KEY=...` | OpenAI 兼容端点 |

### 5.4 Token Usage 追踪

每个 LLM 调用都记录到 `token_usage` 表，支持按 `source` 分类：

| source 值 | 含义 |
|-----------|------|
| `agent_stream` | 主对话流（默认） |
| `rag_condense` | Query 改写 |
| `graph_extraction` | GraphRAG 实体抽取 |
| `title` | 对话标题生成 |
| `compression` | 上下文压缩摘要 |
| `fallback` | 模型降级回退 |

---

## 六、数据库设计

### 6.1 数据库选型

| 数据库 | 用途 | 说明 |
|--------|------|------|
| **PostgreSQL 16** | 主数据库（用户数据） | 通过 Alembic 管理 25 个迁移版本 |
| **Redis 6** | 缓存 / 消息队列 / Celery Broker | 3 个 DB: 0=Broker, 1=Result, 2=Cache |
| **MongoDB** (可选) | 旧版向量存储/传统支持 | 逐步迁移到 PGVector |
| **7 种向量存储** | 向量检索 | PGVector/Qdrant/Milvus/FAISS/... |

### 6.2 核心表结构（25+ 张表）

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          核心业务表 (16 张)                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  users                    agents                   sources              │
│  ─────────                ──────                   ───────               │
│  id (UUID PK)             id (UUID PK)             id (UUID PK)          │
│  user_id (TEXT UNIQUE)    user_id (TEXT FK)        user_id (TEXT FK)     │
│  email (TEXT)             name (TEXT)              name (TEXT)            │
│  agent_preferences (JSONB) description (TEXT)      language (TEXT)       │
│  tool_preferences (JSONB)  agent_type (TEXT)        date (TIMESTAMPTZ)    │
│  active (BOOL)            status (TEXT)            model (TEXT)          │
│  created_at / updated_at  agent_type (TEXT)        type (TEXT)           │
│                            key (CITEXT UNIQUE)     config (JSONB)        │
│                            slug (CITEXT)            retriever (TEXT)     │
│                            image (TEXT)            sync_frequency (TEXT) │
│                            source_id (FK→sources)  tokens (TEXT)         │
│                            extra_source_ids (UUID[]) file_path (TEXT)    │
│                            chunks (INT)            remote_data (JSONB)   │
│                            retriever (TEXT)        directory_structure   │
│                            prompt_id (FK→prompts)  file_name_map (JSONB) │
│                            tools (JSONB)           metadata (JSONB)      │
│                            json_schema (JSONB)                           │
│                            models (JSONB)                                │
│                            default_model_id (TEXT)                      │
│                            folder_id (FK→folders)                       │
│                            workflow_id (FK→workflows)                   │
│                            limited_token_mode (BOOL)                   │
│                            token_limit (INT)                            │
│                            shared (BOOL)                                │
│                            shared_token (CITEXT UNIQUE)                │
│                            incoming_webhook_token (CITEXT UNIQUE)      │
│                            last_used_at                                 │
│                                                                          │
│  conversations           conversation_messages    prompts                │
│  ─────────────           ────────────────────    ───────                 │
│  id (UUID PK)            id (UUID PK)            id (UUID PK)            │
│  user_id (TEXT FK)       conversation_id (FK)   user_id (TEXT FK)       │
│  agent_id (FK→agents)    user_id (TEXT)          name (TEXT)             │
│  name (TEXT)             position (INT UNIQUE)   content (TEXT)          │
│  api_key (TEXT)          prompt (TEXT)           created_at / updated_at │
│  is_shared_usage (BOOL)  response (TEXT)                                 │
│  shared_token (TEXT)     thought (TEXT)                                 │
│  shared_with (TEXT[])    sources (JSONB)                                │
│  visibility (TEXT)       tool_calls (JSONB)                             │
│  compression_metadata    attachments (UUID[])                           │
│  date (TIMESTAMPTZ)     model_id (TEXT)                                │
│  created_at / updated_at message_metadata (JSONB)                      │
│                           feedback (JSONB)                              │
│                           status (TEXT)           # pending|streaming    │
│                           request_id (TEXT)       # 流级别关联           │
│                                                                          │
│  workflows               workflow_nodes          workflow_edges          │
│  ─────────               ──────────────          ──────────────          │
│  id (UUID PK)            id (UUID PK)            id (UUID PK)            │
│  user_id (TEXT FK)       workflow_id (FK)        workflow_id (FK)        │
│  name (TEXT)             graph_version (INT)     graph_version (INT)     │
│  description (TEXT)      node_id (TEXT)           edge_id (TEXT)         │
│  current_graph_version   node_type (TEXT)         from_node_id (FK)      │
│                           title (TEXT)            to_node_id (FK)        │
│                           config (JSONB)          source_handle (TEXT)   │
│                           position (JSONB)        target_handle (TEXT)   │
│                                                   config (JSONB)         │
│                                                                          │
│  user_custom_models      attachments             artifacts               │
│  ──────────────────      ───────────             ─────────                │
│  id (UUID PK)            id (UUID PK)            id (UUID PK)             │
│  user_id (TEXT FK)       user_id (TEXT FK)       user_id (TEXT FK)       │
│  upstream_model_id (TEXT) filename (TEXT)        conversation_id (FK)    │
│  display_name (TEXT)     upload_path (TEXT)      workflow_run_id (FK)    │
│  description (TEXT)      mime_type (TEXT)        kind (TEXT)             │
│  base_url (TEXT)         size (BIGINT)           title (TEXT)            │
│  api_key_encrypted (TEXT) content (TEXT)         current_version (INT)   │
│  capabilities (JSONB)    token_count (INT)                                 │
│  enabled (BOOL)          metadata (JSONB)        artifact_versions        │
│                                                  ────────────────         │
│  schedules               schedule_runs           artifact_id (FK)         │
│  ─────────               ─────────────           version (INT)            │
│  id (UUID PK)            id (UUID PK)            mime_type (TEXT)         │
│  user_id (TEXT)          schedule_id (FK)        filename (TEXT)          │
│  agent_id (FK→agents)    user_id (TEXT)          storage_path (TEXT)      │
│  trigger_type (TEXT)     agent_id (FK)          size (BIGINT)            │
│  instruction (TEXT)      status (TEXT)           sha256 (TEXT)            │
│  cron (TEXT) / run_at    output (TEXT)           spec (JSONB)             │
│  timezone (TEXT)         prompt_tokens (INT)     produced_by (JSONB)      │
│  tool_allowlist (JSONB)  generated_tokens (INT)                          │
│  model_id (TEXT)         conversation_id (FK)                           │
│  token_budget (INT)      message_id (FK)                                │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                     辅助/基础设施表 (9 张)                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  teams                team_members         team_resource_grants          │
│  ─────                ────────────         ────────────────────          │
│  id (UUID PK)         team_id (FK)         id (UUID PK)                  │
│  name (TEXT)          user_id (TEXT)       team_id (FK)                  │
│  slug (CITEXT UNIQUE) role (TEXT)          resource_type (TEXT)          │
│  owner_id (TEXT)      source (TEXT)        resource_id (UUID)             │
│                                             owner_id (TEXT)              │
│  token_usage          user_logs            stacks_logs                   │
│  ───────────          ─────────            ───────────                   │
│  id (BIGINT PK)       id (BIGINT PK)       id (BIGINT PK)                │
│  user_id (TEXT)       user_id (TEXT)       activity_id (TEXT)            │
│  api_key (TEXT)       endpoint (TEXT)      endpoint (TEXT)               │
│  agent_id (UUID)      data (JSONB)         level (TEXT)                  │
│  prompt_tokens (INT)  timestamp            user_id (TEXT)                │
│  generated_tokens                            query (TEXT)                │
│  source (TEXT)                              stacks (JSONB)              │
│  request_id (TEXT)                         timestamp                    │
│  model_id (TEXT)                                                         │
│                                                                          │
│  task_dedup           webhook_dedup        tool_call_attempts            │
│  ──────────           ─────────────        ──────────────────            │
│  idempotency_key (PK) idempotency_key(PK) call_id (TEXT PK)             │
│  task_name (TEXT)     agent_id (UUID)      message_id (FK)               │
│  task_id (TEXT)       task_id (TEXT)       user_id (TEXT)                │
│  result_json (JSONB)  response_json (JSONB) agent_id (UUID)              │
│  status (TEXT)                             tool_name (TEXT)              │
│  attempt_count (INT)                       action_name (TEXT)            │
│  lease_owner_id (TEXT)                    arguments (JSONB)             │
│  lease_expires_at                          result (JSONB)                │
│                                            error (TEXT)                  │
│  ingest_chunk_progress                    status (TEXT)                  │
│  ─────────────────────                                               │
│  source_id (UUID PK)                     message_events                │
│  total_chunks (INT)                      ──────────────                │
│  embedded_chunks (INT)                   message_id (FK PK)            │
│  last_index (INT)                        sequence_no (INT PK)          │
│  attempt_id (TEXT)                       event_type (TEXT)             │
│  status (TEXT)                           payload (JSONB)               │
│                                                                          │
│  devices              device_audit_log    device_auto_approve_patterns  │
│  ───────              ────────────────    ────────────────────────────  │
│  id (TEXT PK)         id (BIGINT PK)      id (BIGINT PK)                │
│  user_id (TEXT)       device_id (FK)      device_id (FK)                │
│  name (TEXT)          user_id (TEXT)      user_id (TEXT)                │
│  token_hash (TEXT)    agent_id (TEXT)     pattern (TEXT)                │
│  approval_mode (TEXT) invocation_id (TEXT)                              │
│  status (TEXT)        action/command                                    │
│                       decision/exit_code                               │
│                       stdout/stderr SHA256                             │
│                                                                          │
│  app_metadata         user_roles           auth_events                   │
│  ────────────         ──────────           ───────────                   │
│  key (TEXT PK)        user_id (TEXT PK)    id (UUID PK)                  │
│  value (TEXT)         role (TEXT PK)       user_id (TEXT)                │
│                       source (TEXT PK)     event (TEXT)                  │
│                       granted_by (TEXT)    ip (TEXT)                     │
│                                            user_agent (TEXT)            │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 6.3 关键设计模式

| 模式 | 应用 | 说明 |
|------|------|------|
| **UUID 主键** | 所有核心表 | `gen_random_uuid()` 代替 SERIAL |
| **user_id 触发器** | 所有子表 | BEFORE INSERT 自动创建 users 行 |
| **CITEXT 类型** | agent.key, agent.slug, team.slug, agent.shared_token | 大小写不敏感唯一索引 |
| **JSONB 配置** | agents.tools, sources.config, messages.sources | 灵活 schema，避免频繁 DDL |
| **幂等性** | task_dedup, webhook_dedup | idempotency_key 去重 + lease 分布式锁 |
| **软删除/状态机** | devices.status, conversations.visibility | 逻辑删除而非物理删除 |
| **多态分享** | team_resource_grants | 一张表支持 4 种资源类型（agent/source/prompt/tool） |
| **版本化** | artifacts.current_version, workflows.graph_version | 追加写，永不覆盖 |

---

## 七、可以改造成 Enterprise Knowledge AI Assistant 的地方

基于对该项目的深入分析，识别出以下高价值改造点：

### 7.1 核心 RAG 增强

| 改造点 | 现状 | 改造方向 | 价值 |
|--------|------|---------|------|
| **Reranker 重排序** | 仅有 prescreen 预筛选框架（`stages/prescreen.py`），实际 PrescreenStage 留空 | 实现 Cohere Rerank / BGE-Reranker / LLM-as-Reranker，在 Vector Search 后二次精排 | ⭐⭐⭐⭐⭐ |
| **中文分块优化** | `chunking_strategies.py` 支持 fixed/semantic/recursive，但对中文无特殊处理 | 集成 jieba/pkuseg 分词 + 中文专用分块逻辑 + 中文重叠窗口策略 | ⭐⭐⭐⭐ |
| **中文 Embedding** | 默认 `all-mpnet-base-v2`（英文模型） | 支持 BGE-M3 / m3e / text2vec 等中文模型，保持 EMBEDDINGS 配置灵活性 | ⭐⭐⭐⭐ |
| **Query 改写增强** | 简单的 history → rephrase 单步 llm.gen() | 引入 HyDE（假设文档嵌入）、Multi-Query Retrieval、Step-Back Prompting | ⭐⭐⭐⭐ |
| **多语言检索** | 语言字段预留（sources.language）但未使用 | 实现跨语言检索（中文问题→英文文档），利用多语言 Embedding | ⭐⭐⭐ |

### 7.2 企业级功能缺失

| 改造点 | 现状 | 改造方向 | 价值 |
|--------|------|---------|------|
| **审计日志增强** | 仅有 stack_logs + user_logs，颗粒度不够 | 结构化审计日志（谁在何时访问了哪篇文档，得到了什么回答），合规导出 | ⭐⭐⭐⭐⭐ |
| **文档权限细粒度** | 仅 source 级别 + Teams 级别分享 | 文档级 ACL（文件夹/标签权限），继承自外部系统（如 SharePoint labels） | ⭐⭐⭐⭐⭐ |
| **数据脱敏** | 无 | LLM 调用前 PII 检测 + 脱敏（姓名/电话/身份证/银行卡），可配置脱敏策略 | ⭐⭐⭐⭐⭐ |
| **多租户隔离** | Teams 表存在但功能简单 | 完整的多租户数据隔离（Database-per-tenant 或 Row-Level Security） | ⭐⭐⭐⭐ |
| **SLA/Usage 配额** | 仅有 token_limit/request_limit 字段 | 多级配额管理（每日/每月/每用户），配额预警通知 | ⭐⭐⭐⭐ |
| **单点登录增强** | OIDC 已支持，SCIM 自动配置已实现 | SAML 2.0 支持，Azure AD 快速配置文档 | ⭐⭐⭐ |
| **内容安全** | 无 | 输入/输出内容安全检测（敏感词/有害内容过滤），多级审核流程 | ⭐⭐⭐⭐ |

### 7.3 知识管理增强

| 改造点 | 现状 | 改造方向 | 价值 |
|--------|------|---------|------|
| **知识图谱深化** | GraphRAG 已有实体/关系抽取基础 | 图谱可视化增强（D3.js 交互图）、图谱问答（GraphQA）、时序知识更新 | ⭐⭐⭐⭐ |
| **标签/分类体系** | sources.metadata JSONB 预留 | 自动标签分类（LLM 驱动）+ 人工标注 + 分类树管理 | ⭐⭐⭐ |
| **知识新鲜度管理** | sync_frequency 字段存在 + last_sync | 文档过期提醒、知识版本对比、变更通知推送 | ⭐⭐⭐ |
| **FAQ/知识库自动生成** | 无 | 从文档自动提取 FAQ 对、生成知识卡片、批量导出 | ⭐⭐⭐ |
| **多知识库联合检索** | Dispatcher 已支持多源分组 | 跨知识库联邦检索 + 结果融合排序 | ⭐⭐⭐⭐ |

### 7.4 交互体验增强

| 改造点 | 现状 | 改造方向 | 价值 |
|--------|------|---------|------|
| **对话质量评估** | conversation_messages.feedback (JSONB) 预留 | 自动评估（RAGAS 指标）+ 人工反馈 → 持续优化循环 | ⭐⭐⭐⭐⭐ |
| **检索调试面板** | retrieval_test 端点存在 | 可视化检索过程（展示每个 chunk 的相似度分数、排序逻辑、被采纳/丢弃原因） | ⭐⭐⭐⭐ |
| **批量问答** | 无 | 批量上传问题列表 → 批量生成答案 → 导出报告 | ⭐⭐⭐ |
| **引用高亮** | sources 在 UI 中展示 | 答案内联引用（脚注样式）、点击跳转到源文档精确位置 | ⭐⭐⭐ |

### 7.5 部署与运维

| 改造点 | 现状 | 改造方向 | 价值 |
|--------|------|---------|------|
| **监控仪表板** | Analytics 页面存在，OpenTelemetry 已集成 | 增强的 RAG 性能监控（检索延迟/命中率/LLM 延迟分布），Grafana Dashboard | ⭐⭐⭐⭐ |
| **灾备方案** | 无 | PG 流复制 + 向量索引备份 + 多 AZ 部署方案 | ⭐⭐⭐ |
| **灰度发布** | 无 | Prompt 版本 A/B Testing、模型切换灰度 | ⭐⭐⭐ |

---

## 八、二次开发路线规划

### 🎯 总体策略

以 **"Enterprise Knowledge AI Assistant（企业知识 AI 助手）"** 为目标，分 4 个阶段、8 周完成关键改造，产出可演示的作品集项目。

```
Week 1-2: 🔧 基础设施 —— 中文适配 + Reranker
Week 3-4: 🚀 核心增强 —— 多知识库 + 引用系统 + 评估体系
Week 5-6: 🏢 企业特性 —— 权限细粒度 + 审计 + 数据脱敏
Week 7-8: 🎨 产品打磨 —— 调试面板 + 监控 + 文档
```

---

### 📅 Phase 1: 中文企业 RAG 基础 (Week 1-2)

**目标：** 让 DocsGPT 能高质量处理中文企业文档

#### Task 1.1: 中文 Embedding + 分块优化
- [ ] 集成 BGE-M3 (BAAI/bge-m3) 中文 Embedding 模型
  - 在 `vectorstore/embeddings_local.py` 添加 BGE 加载路径
  - 更新 `EMBEDDINGS_NAME` 配置支持 `bge-m3` 选项
- [ ] 实现中文专用分块策略
  - 在 `parser/chunking_strategies.py` 添加 `ChineseSemanticChunker`
  - 使用 jieba 分词计算语义边界
  - 配置化中文字符数/Token 估算比例
- [ ] 中文 Prompt 模板
  - 创建 `prompts/chat_combine_default_cn.txt`
  - 创建 `prompts/agentic/default_cn.txt`
  - 适配中文指令风格

#### Task 1.2: Reranker 重排序
- [ ] 实现 BGE-Reranker-v2-m3 集成
  - 新建 `retriever/stages/reranker.py`
  - 实现 `BGERerankerStage`（继承现有 Stage 接口）
  - 在 `build_prescreen_stages` 中注册
- [ ] 实现 LLM-based Reranker（如 GPT-4o 做 pointwise ranking）
  - 支持 `retrieval.reranker = "llm"` 配置
- [ ] 更新 `SourceConfig` 添加 `reranker` 字段
- [ ] 添加 Reranker 前后效果对比测试

---

### 📅 Phase 2: 知识库增强 + 引用系统 (Week 3-4)

**目标：** 支持多知识库检索、答案内联引用、自动评估

#### Task 2.1: 多知识库联合检索
- [ ] 增强 Dispatcher 跨源融合策略
  - 实现加权融合（按 source 权重）
  - 实现按标签过滤检索范围
- [ ] 知识库分类标签系统
  - 新增 `source_tags` 表或复用 `sources.metadata`
  - API 支持 `filter_tags: ["技术文档", "产品手册"]`
- [ ] 跨语言检索（中文问题→英文文档→中文回答）
  - Query 翻译 + 多路召回 + LLM 整合

#### Task 2.2: 内联引用系统
- [ ] 后端改造
  - Prompt 添加引用编号（`[1]`, `[2]`）
  - 答案中标记引用位置
  - API 响应添加 `citations: [{id: 1, source: ..., text: ..., position: ...}]`
- [ ] 前端改造
  - 答案中引用编号高亮渲染
  - 点击引用 → 展开原文弹窗
  - 侧边面板展示所有引用来源

#### Task 2.3: RAG 质量评估体系
- [ ] 集成 RAGAS 评估框架
  - 新建 `tests/evaluation/ragas_evaluator.py`
  - 指标: Faithfulness, Answer Relevancy, Context Recall, Context Precision
- [ ] 评估数据集管理
  - 支持上传 QA 对作为 ground truth
  - 批量评估 + 报告生成

---

### 📅 Phase 3: 企业特性 (Week 5-6)

**目标：** 权限管理、安全合规、审计追踪

#### Task 3.1: 文档级权限 + 数据脱敏
- [ ] 细粒度权限
  - 扩展 `team_resource_grants` 支持 `access_level = "restricted"`
  - 检索时过滤无权文档
  - 前端展示权限设置 UI
- [ ] PII 数据脱敏
  - 新建 `security/pii_detector.py`
  - 支持规则引擎（正则） + LLM 驱动检测
  - 检索结果 → 脱敏 → LLM → 答案脱敏检查

#### Task 3.2: 审计日志增强
- [ ] 结构化审计事件
  - 使用现有 `auth_events` 模式扩展
  - 记录: 谁在何时查询了什么文档、LLM 消耗、答案反馈
- [ ] 审计报告导出
  - CSV/PDF 导出
  - 按用户/时间段/知识库筛选

#### Task 3.3: 内容安全
- [ ] 输入安全检测
  - 敏感词过滤（可配置词库）
  - Prompt Injection 检测
- [ ] 输出安全检测
  - 有害内容检测
  - 企业机密信息泄露检测

---

### 📅 Phase 4: 产品打磨 + 文档 (Week 7-8)

**目标：** 可视化调试工具、监控仪表板、完整文档

#### Task 4.1: 检索可视化调试面板
- [ ] 后端 API
  - 增强 `/api/user/sources/retrieval_test` 返回详细过程
  - 每步耗时、chunk 相似度分数、Reranker 前后对比
- [ ] 前端调试面板
  - 搜索词分析（分词结果 + Embedding 可视化）
  - Chunk 候选列表（相似度排序 + 选中/丢弃标记）
  - 最终 Prompt 预览

#### Task 4.2: 监控仪表板
- [ ] Grafana Dashboard 模板
  - RAG 关键指标: 检索延迟 P50/P95/P99、LLM 延迟、Token 消耗趋势
  - 知识库指标: 文档数量、Embedding 状态、同步状态
  - 用户指标: 活跃用户、查询量、反馈分布
- [ ] 告警规则
  - 检索延迟超过阈值
  - Embedding 失败率告警
  - LLM 调用错误率告警

#### Task 4.3: 文档与部署
- [ ] 完整部署文档
  - Docker 一键部署（中文优化版）
  - Kubernetes Helm Chart
  - 环境变量配置指南
- [ ] 用户使用手册
  - 知识库创建与管理
  - Agent 配置指南
  - API 文档（OpenAPI 3.0）

---

### 📊 预期产出

| 阶段 | 核心产出 | 新增文件（估） | 技术亮点 |
|------|---------|---------------|---------|
| Phase 1 | 中文 RAG 基础 | ~10 文件 | BGE-M3 Embedding, jieba 分块, BGE-Reranker |
| Phase 2 | 知识库 + 引用 | ~15 文件 | RRF 融合增强, 内联引用, RAGAS 评估 |
| Phase 3 | 企业特性 | ~15 文件 | PII 脱敏, 细粒度权限, 审计日志 |
| Phase 4 | 产品打磨 | ~10 文件 | 检索可视化, Grafana, 完整文档 |
| **总计** | | **~50 文件** | **企业级 RAG 全栈改造** |

### 🏆 作品集价值

完成上述改造后，项目将展示以下能力：

1. **RAG 核心能力** — 向量检索、RRF 融合、Reranker、GraphRAG
2. **企业级架构** — 多租户、权限模型、审计、安全
3. **中文 NLP** — 分词、中文 Embedding、中文 Prompt 工程
4. **工程化实践** — 测试驱动、可观测性、容器化部署
5. **产品思维** — 调试工具、用户体验、文档完整性

---

> **报告生成时间：** 2026-07-20
> **分析覆盖文件数：** 250+ Python / 100+ TypeScript / 25+ Alembic / 40+ Repository
> **关键技术栈：** Flask + Celery + PostgreSQL + Redis + React 19 + Vite 8 + Tailwind CSS 4
