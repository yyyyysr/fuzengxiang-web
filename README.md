# 书魂永不散藏园 · 傅增湘藏书家智能体网站

以 **LLM Wiki** 为数据层和知识存储层的傅增湘（1872—1949）藏书家智能体网站：沿着一卷可以“滚着看”的长卷，认识这位近代藏书家如何访书、辨书、校书、护书和传书；每一句史实都能点开出处，回到原文的那一段。导览角色“小傅”基于 RAG 回答问题，并展示检索步骤与依据。

- 在线体验：<http://106.55.11.173:8600>
- 完整知识库（原文整理、wiki、索引与处理流水线）：[yyyyysr/wiki-knowledge-base](https://github.com/yyyyysr/wiki-knowledge-base)

## 效果预览

| | |
| --- | --- |
| ![首页](docs/screenshots/01-home.jpg) 首页：暮色藏园、伦明咏傅增湘诗逐字浮现 | ![藏园长卷](docs/screenshots/02-scroll.jpg) 藏园长卷：滚动横向展卷，每幕附前因后果 |
| ![年谱影院](docs/screenshots/04-life-cinema.jpg) 认识傅增湘：六个篇章的年谱影院 | ![故事放映](docs/screenshots/05-story-cinema.jpg) 藏园故事：逐幕放映，每幕标注出处 |
| ![白话小故事](docs/screenshots/06-tales.jpg) 更多藏园小故事：白话讲述、附人物简介 | ![史料侦探](docs/screenshots/07-case.jpg) 史料侦探：先读原文史料，再下判断 |
| ![双鉴书架](docs/screenshots/08-shelf.jpg) 双鉴书架：按经史子集上架的具体版本 | ![书林往来](docs/screenshots/09-network.jpg) 书林往来：气泡大小即资料中的提及次数 |
| ![小傅问答](docs/screenshots/10-xiaofu.jpg) 小傅问答：检索知识库后带编号出处作答 | ![知识库后台](docs/screenshots/11-admin.jpg) 知识库后台：大模型整理资料，补充 wiki 词条 |

<p align="center"><img src="docs/screenshots/12-mobile.jpg" width="260" alt="移动端"><br>移动端适配</p>

## 功能

| 栏目 | 路由 | 内容与交互 |
| --- | --- | --- |
| 首页 | `/` | 暮色藏园主视觉；七幕“藏园长卷”随滚动横向行进，点画中线索看场景卡；栏目入口与印鉴图带 |
| 认识傅增湘 | `/life` | 生平概览；“傅增湘的五大主要贡献”翻卡；六个篇章的年谱影院（开卷仪式、篇章烟墙转场、滚轮翻年）与可按主题筛选的列表模式；“同一个数字，不同的说法” |
| 藏园故事 | `/stories` | 十个重点故事的全屏水墨逐幕放映（粒子氛围、逐字旁白、小傅逐幕引导），放映后读故事全文、故事里的人与史料小注；十八个白话“藏园小故事”；“校一页《通典》”用真实批校认校勘符号 |
| 史料侦探 | `/cases` | 五份卷宗：读案情 → 读原文史料 → 在两种解释间判断并给每条史料标注倾向 → 对照研究者结论与逐条解读 |
| 双鉴书架 | `/shelf` | 按经、史、子、集上架的具体版本与傅氏影印项目；书籍卡列出递藏、校勘、影印等关系及出处 |
| 书林往来 | `/network` | 人物、书籍、项目、机构、地点五类节点；有出处的关系 / 同见一事 / 页面互相提及三种连线；气泡大小为资料中的提及次数；提及排行 |
| 藏园图像 | `/gallery` | 印鉴、书法、信札、题跋、书影的瀑布流与大图浏览 |
| 知识页 / 原文 | `/wiki/:id`、`/doc/:id` | wiki 词条（目录、档案、关系、反链）；原文阅读页高亮被引用段落 |
| 全站检索 | `/search`、`Ctrl+K` | 知识页与原文段落全文检索（繁简通用）；快速跳转面板 |
| 小傅 | 全站右下角 | RAG 问答：展示实体识别、关键词与向量检索、出处补全等步骤，回答带可点击编号；识别“某栏目怎么玩”类问题并按网站说明作答 |
| 知识库后台 | `/admin/wiki` | 需管理口令：填写词条、勾选原文段落或上传资料（txt/md/docx/pdf），大模型按维护规范起草带出处的页面，预览编辑后写入知识库并增量重建索引与向量；支持撤回 |

## 系统架构

```mermaid
flowchart LR
  subgraph KB["知识库（wiki-knowledge-base）"]
    RAW["原始资料<br/>论文 PDF · RTF · 图像"] -->|"MinerU 版面解析 / OCR"| CORPUS["整理全文 corpus<br/>段落锚点 ^b0001"]
    CORPUS -->|"LLM 摄入，按 AGENTS.md 规范"| WIKI["LLM Wiki<br/>人物·书籍·事件·故事·疑案·玩法"]
    CORPUS --> IDX
    WIKI -->|"s05_index"| IDX["kb.sqlite FTS5<br/>pages / graph / timeline JSON"]
    IDX -->|"s07_embed + ONNX"| VEC["向量 embeddings.npy<br/>bge-small-zh ONNX 编码器"]
  end
  IDX -.->|"scripts/sync_kb.py"| BUNDLE["本仓库 kb/<br/>运行所需部分"]
  VEC -.-> BUNDLE
  WIKI -.-> BUNDLE
  subgraph APP["网站（本仓库）"]
    UI["React SPA<br/>Vite · framer-motion · d3-force"] -->|"/api/*"| API["FastAPI"]
    API --> KBR["kb.py 数据读取"]
    API --> RAG["rag.py 检索问答"]
    API --> ADM["wiki_admin.py 后台补充"]
  end
  BUNDLE --> KBR
  BUNDLE --> RAG
  RAG -->|"OpenAI 兼容接口"| LLM["大模型<br/>DeepSeek 等"]
  ADM --> LLM
  ADM -->|"写入 wiki，增量重建"| BUNDLE
```

小傅的一次问答：

```mermaid
flowchart LR
  Q["问题"] --> E["实体识别<br/>别名 / 繁简归一"]
  E --> G{"网站使用问题？"}
  G -->|是| GUIDE["召回 guide 玩法页"]
  G -->|否| S["IDF 关键词检索<br/>wiki 页 + 原文块"]
  S --> V["ONNX 向量召回"]
  V --> X["沿 wiki 出处链接<br/>补入原文段落"]
  X --> F["RRF 融合 · 同文去重"]
  GUIDE --> F
  F --> A["大模型生成，带 [n] 出处<br/>（未配 key 时摘编作答）"]
```

## 快速开始

需要 **Node.js 18+** 与 **Python 3.10+**。仓库已自带运行所需的知识库数据（`kb/`），克隆后补充 `.env` 即可运行：

```bash
git clone https://github.com/yyyyysr/fuzengxiang-web.git
cd fuzengxiang-web
cp .env.example .env        # Windows：copy .env.example .env；填写大模型 key（不填也能运行，小傅改用摘编模式）
```

| 系统 | 生产模式（整站 http://127.0.0.1:8000） | 开发模式（后端 :8000 + 前端热更新 :5173） | 强制重新构建前端 |
| --- | --- | --- | --- |
| Windows | 双击 `start.bat`，或 PowerShell 执行 `.\start.ps1` | `.\start.ps1 -Dev` | `.\start.ps1 -Build` |
| macOS | 双击 `start.command`，或终端执行 `./start.sh` | `./start.sh --dev` | `./start.sh --build` |
| Linux | `./start.sh` | `./start.sh --dev` | `./start.sh --build` |

首次运行会自动创建 Python 虚拟环境 `.venv` 并安装 `server/requirements.txt`、安装前端依赖并构建，之后直接启动。想用已有的 Python 环境，设置环境变量 `KB_PYTHON` 指向其解释器。macOS / Linux 若提示无执行权限：`chmod +x start.sh start.command`；macOS 首次双击 `start.command` 被拦截时，在“系统设置 → 隐私与安全性”中选择“仍要打开”。

## 配置（.env）

| 变量 | 说明 |
| --- | --- |
| `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL` | 任意 OpenAI 兼容接口（如 DeepSeek `https://api.deepseek.com`）；也读取 `DEEPSEEK_API_KEY`、`DEEPSEEK_BASE_URL`、`DEEPSEEK_MODEL`。不填时小傅以“资料检索摘编”模式回答，同样检索、同样带出处 |
| `ADMIN_TOKEN` | 知识库后台 `/admin/wiki` 的管理口令；不填则后台停用 |
| `ADMIN_DATA` | 后台写入记录的保存目录（默认 `kb/data/admin`） |
| `KB_ROOT` | 知识库位置，默认用仓库自带的 `kb/`；改用完整知识库（克隆 wiki-knowledge-base）时填写其路径 |
| `ENABLE_DENSE` | `1` 启用 ONNX 向量召回（默认），`0` 关闭 |
| `PORT` / `HOST` | 服务端口与监听地址（默认 `8000`、`127.0.0.1`） |

## 知识库与数据

`kb/` 是完整知识库中网站运行时读取的部分（约 300 MB）：

| 目录 | 内容 |
| --- | --- |
| `kb/wiki/` | LLM Wiki 页面：人物、书籍、著述项目、机构、地点、事件、故事、疑案、概念、网站玩法、文献摘要；维护规范见 `kb/wiki/AGENTS.md` |
| `kb/data/export/` | 前端与接口用 JSON：`documents.json`、`docs/<id>.json`（逐段原文）、`wiki/pages.json`、`graph.json`、`timeline.json` 等 |
| `kb/data/index/` | `kb.sqlite`（FTS5 全文检索）、`embeddings.npy` 与 `onnx/`（向量与查询编码器） |
| `kb/assets/` | 印鉴、书法、信札、书影等图像及文献插图 |
| `kb/pipeline/kb/` | 后台补充时用于重新导出 wiki 的模块 |

wiki 正文中的 `[[cnki-0130#^b0045|过往繫年 p.6]]` 指向某篇文献的某一段，网站渲染为“§ 出处”按钮，点开即在抽屉中显示原文并可跳转全文高亮。

更新知识库的两种方式：

1. **网站后台**：设置 `ADMIN_TOKEN` 后在 `/admin/wiki` 补充词条，写入 `kb/wiki/` 并自动重建索引与向量。
2. **完整知识库**：在 [wiki-knowledge-base](https://github.com/yyyyysr/wiki-knowledge-base) 中按其 README 编辑 wiki、重跑 `pipeline/s05_index.py`，再在本仓库执行 `python scripts/sync_kb.py --src <知识库路径>` 同步到 `kb/`。

## 部署

`deploy/` 提供 Linux 服务器部署：`package.ps1` 构建前端并打包代码与 `kb/`；`install.sh` 在服务器上解包到 `/opt/fuzengxiang`、创建虚拟环境、注册 systemd 服务（默认端口 8600）、生成后台管理口令（`/etc/fuzengxiang.env`），后台补充的词条保存在 `/opt/fuzengxiang/admin-data`，重新部署后自动恢复；`remote.py` 是基于 SSH 的上传与远程执行助手（凭据经环境变量传入）。

```powershell
.\deploy\package.ps1
python deploy\remote.py put deploy\out\fuzengxiang-deploy.tar.gz /tmp/fuzengxiang-deploy.tar.gz
python deploy\remote.py put deploy\install.sh /tmp/fzx-install.sh
python deploy\remote.py sudo "bash /tmp/fzx-install.sh /tmp/fuzengxiang-deploy.tar.gz 8600"
```

## 目录结构

```text
fuzengxiang-web/
├── server/              FastAPI 后端
│   ├── app.py           路由：数据接口、/api/chat（SSE 流式问答）、知识库后台接口、静态资源
│   ├── kb.py            读取导出数据与 kb.sqlite，按 wiki 小节解析故事、疑案、小故事、关系图
│   ├── rag.py           检索问答：实体识别 → IDF 检索 → 向量召回 → 出处补全 → RRF 融合 → 大模型 / 摘编
│   ├── wiki_admin.py    知识库后台：资料检索、大模型起草与校验、写入、增量重建、撤回
│   ├── llm.py           OpenAI 兼容客户端
│   ├── config.py        环境变量
│   └── requirements.txt
├── web/                 Vite + React + TypeScript 前端（src/pages 各栏目，public 插画与小傅形象）
├── kb/                  运行所需的知识库数据（见上文）
├── scripts/sync_kb.py   从完整知识库同步 kb/
├── deploy/              打包、服务器安装与 SSH 助手
├── docs/screenshots/    效果截图
├── start.bat / start.ps1        Windows 启动
├── start.sh / start.command     macOS、Linux 启动
└── AGENTS.md            给 AI 协作者的维护说明
```

## 技术栈

- 前端：React 18、TypeScript、Vite、framer-motion、Lenis 平滑滚动、d3-force 关系图、react-markdown
- 后端：FastAPI、SQLite FTS5（trigram）、jieba、OpenCC 繁简归一、onnxruntime + tokenizers（bge-small-zh 查询编码）
- 知识库：MinerU 版面解析与 OCR、LLM Wiki（Markdown + YAML frontmatter，Obsidian 兼容）
- 大模型：任意 OpenAI 兼容接口，默认 DeepSeek

## 内容说明

网站文字依据整理入库的论文、图书摘录、档案与图像，史实以原文为准，引用均标注出处；不同材料说法不一致时并列呈现。页面中的大幅水墨插画为依据史料情境绘制的示意插画，“藏园图像”栏目展示的是资料中的真实图像。小傅是当代导览角色，不代表傅增湘本人发言。知识库收录的文献版权归原作者及出版方所有，仅供学习研究使用。

## License

[MIT](LICENSE)
