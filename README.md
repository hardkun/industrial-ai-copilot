# Industrial AI Copilot | 工业技术资料智能助手

Industrial AI Copilot 是一个面向工业技术资料管理、知识库问答和技术问题分析的 AI Copilot MVP 项目。项目使用 FastAPI + SQLite + 原生前端实现，演示从技术资料录入、Embedding 入库、RAG 问答，到技术问题 AI 分析和人工确认归档的完整闭环。

本项目不是生产级系统，当前定位是学习型、作品集型 MVP，用于展示工业场景下 AI 应用的基础工程链路。

## 项目简介

在工业设备维护、工艺管理、质量问题处理等场景中，技术资料通常分散在手册、标准、维修记录和现场经验中。Industrial AI Copilot 尝试用一个简单可运行的系统，把这些资料沉淀到本地知识库中，并通过 RAG 和 LLM 辅助工程人员进行资料查询和问题分析。

项目重点展示：

- 工业技术资料的结构化录入与管理
- 文本切分、Embedding 生成和向量相似度检索
- 基于资料的 RAG 问答
- 技术问题记录、AI 分析、人工确认归档
- 工程风险提示与人工确认闭环

## 适用场景

- 工业设备维护知识库
- 压力容器、泵站、电机、管道等技术资料查询
- 质量问题、故障现象、现场异常的记录与分析
- 工程师经验沉淀和复用
- AI 工业应用 MVP 原型展示

## 核心功能

### 1. 技术资料管理

- 新增技术资料
- 查询资料列表
- 查询资料详情
- 删除资料
- 新增资料后自动切分正文
- 调用 Embedding API 生成向量
- 保存切分结果到 `document_chunks`

### 2. RAG 知识库问答

- 用户输入问题
- 生成 query embedding
- 从 SQLite 中读取所有 chunks
- 使用余弦相似度计算相关性
- 选取 top_k 资料片段
- 调用 OpenAI-compatible LLM 生成回答
- 返回答案和引用来源

### 3. 技术问题记录 CRUD

- 创建 issue
- 查询 issue 列表
- 查询 issue 详情
- 更新 issue
- 删除 issue
- 支持按 status、category 筛选

### 4. AI 分析技术问题

- 对指定 issue 调用 LLM 分析
- 写回：
  - `ai_summary`
  - `ai_possible_causes`
  - `ai_suggestions`
  - `risk_notice`
- 分析完成后将 `status` 更新为 `resolved`
- 风险提示强调最终处理需由工程人员结合图纸、标准和现场情况确认

### 5. 人工确认归档

- 工程人员填写最终确认结果
- 保存 `human_confirmed_result`
- 将 issue 状态更新为 `archived`
- 形成“AI 辅助分析 + 人工确认”的闭环

### 6. 原生前端演示页

- 技术资料录入
- RAG 问答
- issue 创建与列表刷新
- AI 分析
- 人工确认归档

## 技术栈

### 后端

- Python
- FastAPI
- SQLite
- OpenAI Python SDK
- python-dotenv
- uvicorn

### AI 能力

- OpenAI-compatible Embedding API
- OpenAI-compatible Chat Completions API
- 默认示例使用硅基流动兼容接口：
  - Embedding base url: `https://api.siliconflow.cn/v1`
  - Embedding model: `BAAI/bge-m3`

### 前端

- 原生 HTML
- 原生 CSS
- 原生 JavaScript
- VS Code Live Server

## 项目结构

```text
Industrial AI Copilot/
├── backend/
│   ├── crud/
│   │   ├── chunks.py
│   │   ├── documents.py
│   │   └── issues.py
│   ├── routers/
│   │   ├── documents.py
│   │   ├── issues.py
│   │   └── rag.py
│   ├── schemas/
│   │   ├── documents.py
│   │   ├── issues.py
│   │   └── rag.py
│   ├── services/
│   │   ├── ai_analysis_service.py
│   │   ├── chat_service.py
│   │   ├── chunk_service.py
│   │   ├── embedding_service.py
│   │   └── rag_service.py
│   ├── utils/
│   │   └── similarity.py
│   ├── .env.example
│   ├── config.py
│   ├── db.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── .env.example
├── .gitignore
└── README.md
```

## 后端接口列表

### 基础接口

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | 健康检查 |
| GET | `/db/status` | 检查数据库表是否初始化 |

### Documents

| Method | Path | Description |
| --- | --- | --- |
| POST | `/documents` | 新增资料，自动切分并生成 embedding |
| GET | `/documents` | 获取资料列表 |
| GET | `/documents/{document_id}` | 获取资料详情 |
| DELETE | `/documents/{document_id}` | 删除资料，并删除对应 chunks |

### RAG

| Method | Path | Description |
| --- | --- | --- |
| POST | `/rag/ask` | 基于知识库进行问答 |

### Issues

| Method | Path | Description |
| --- | --- | --- |
| POST | `/issues` | 创建技术问题 |
| GET | `/issues` | 获取技术问题列表，支持 status、category 筛选 |
| GET | `/issues/{issue_id}` | 获取技术问题详情 |
| PATCH | `/issues/{issue_id}` | 更新技术问题 |
| DELETE | `/issues/{issue_id}` | 删除技术问题 |
| POST | `/issues/{issue_id}/analyze` | 调用 LLM 分析技术问题 |
| POST | `/issues/{issue_id}/confirm` | 人工确认并归档 |

## 本地运行步骤

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd Industrial-AI-Copilot
```

### 2. 创建后端虚拟环境

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 4. 配置环境变量

复制示例文件：

```bash
copy .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

然后在 `.env` 中填写自己的 API Key 和模型配置。

### 5. 启动后端

```bash
uvicorn main:app --reload
```

后端地址：

```text
http://127.0.0.1:8000
```

API 文档：

```text
http://127.0.0.1:8000/docs
```

### 6. 打开前端

使用 VS Code Live Server 打开：

```text
frontend/index.html
```

推荐地址：

```text
http://127.0.0.1:5500/frontend/index.html
```

如果 Live Server 根目录直接指向 `frontend`，则访问：

```text
http://127.0.0.1:5500/index.html
```

## 环境变量说明

示例文件见 `.env.example` 或 `backend/.env.example`。

```env
EMBEDDING_API_KEY=your_embedding_api_key_here
EMBEDDING_BASE_URL=https://api.siliconflow.cn/v1
EMBEDDING_MODEL=BAAI/bge-m3

LLM_API_KEY=your_llm_api_key_here
LLM_BASE_URL=https://api.siliconflow.cn/v1
LLM_MODEL=your_chat_model_name_here

DATABASE_PATH=app.db
CORS_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:5501,http://localhost:5501
```

说明：

- `EMBEDDING_API_KEY`：Embedding API Key，不要提交到 GitHub
- `EMBEDDING_BASE_URL`：OpenAI-compatible Embedding API 地址
- `EMBEDDING_MODEL`：Embedding 模型名
- `LLM_API_KEY`：Chat Completions API Key，不要提交到 GitHub
- `LLM_BASE_URL`：OpenAI-compatible Chat API 地址
- `LLM_MODEL`：聊天模型名
- `DATABASE_PATH`：SQLite 数据库路径
- `CORS_ORIGINS`：允许访问后端的前端地址

## 演示流程

1. 启动后端服务。
2. 用 Live Server 打开前端页面。
3. 在“技术资料录入”区域提交一段工业技术资料。
4. 后端自动切分文本，生成 embedding，并保存到 `document_chunks`。
5. 在“RAG 知识库问答”区域输入问题，查看 answer 和 sources。
6. 在“技术问题记录”区域创建 issue。
7. 在“AI 分析与人工确认”区域输入 issue id，点击 AI 分析。
8. 查看 AI 生成的问题摘要、可能原因、处理建议和风险提示。
9. 填写人工确认结果，点击人工确认归档。
10. issue 状态更新为 `archived`，形成闭环。

## 项目亮点

- 聚焦工业技术资料和现场问题处理场景，不是泛泛的聊天机器人。
- 实现了从资料录入到 RAG 问答的完整最小链路。
- 使用 SQLite 保存原始资料、切分片段和技术问题记录，便于学习和本地演示。
- AI 分析结果不会直接作为最终结论，而是配合工程风险提示和人工确认。
- 保留人工确认归档环节，体现工业场景中“AI 辅助、人负责”的原则。
- 技术栈简单，适合初学者理解、运行和二次扩展。

## 后续优化方向

- 增加用户登录和权限控制。
- 增加资料编辑、批量导入和文件上传。
- 引入更可靠的向量数据库或 SQLite 向量扩展。
- 增加 chunk 去重、重排和引用定位能力。
- 增加 issue 与 documents 的关联推荐。
- 增加更严格的 prompt 模板和 JSON 输出校验。
- 增加测试用例、日志系统和异常监控。
- 优化前端交互体验，引入更完整的状态提示和结果导出。
- 支持 Docker 部署和生产环境配置。

## 注意事项

- 本项目是 MVP，不应直接用于生产环境。
- AI 输出仅供技术参考，最终处理应由工程人员结合图纸、标准和现场情况确认。
- `.env`、数据库文件和真实 API Key 不应提交到 GitHub。
