# 复盘本（fupanben）· A 股学习错题本

面向大学生散户的「投资决策复盘」网页小项目：记录为什么买、错在哪、下次怎么改。
不接实时行情、不做真实交易、不荐股，只做个人学习记录。

## 极简技术栈（已大幅削减）

| 项 | 选型 | 说明 |
|---|---|---|
| 语言 | 只用 Python 3.10+ | 不需要 Node.js |
| 后端 | FastAPI + Uvicorn | 同时提供页面和 API |
| 页面 | Jinja2 模板 | 不需要 Vue/React/打包工具 |
| 数据库 | SQLite | Python 内置，不需要装数据库服务 |
| 登录 | JWT（PyJWT）+ pbkdf2（hashlib 内置） | 满足注册/登录/校验 |
| 图表 | ECharts | 优先本地 vendor，缺失时回退 CDN |
| AI | requests 直调 DeepSeek API | key 只放后端 .env，失败自动降级 |
| 部署 | 单容器 Docker / docker-compose | 可选，本机直接跑也行 |

依赖 8 个：fastapi、uvicorn、jinja2、python-multipart、PyJWT、requests、python-dotenv、akshare（大盘指数数据）。

## 目录结构

```
fupanben/
├── app/
│   ├── main.py              # 入口：页面路由 + 挂载 API
│   ├── config.py            # 环境变量配置
│   ├── db.py                # SQLite 连接与建表
│   ├── auth.py              # 密码哈希 + JWT + 登录校验
│   ├── schemas.py           # 请求/响应模型
│   ├── routers/
│   │   ├── auth.py          # 注册/登录/我的
│   │   ├── records.py       # 错题记录 + 检查清单
│   │   ├── stats.py         # 统计聚合
│   │   └── ai.py            # AI 周报 + 财报分析接口
│   ├── services/
│   │   ├── ai_service.py    # DeepSeek 周报（含降级）
│   │   └── financials.py      # 巨潮资讯财报检索 + AI 解读
│   ├── skills/
│   │   └── analyze-stock-trend/  # 财报研判 skill（SKILL.md + references）
│   ├── templates/           # 9 个页面模板
│   └── static/              # css / js / vendor
├── scripts/fetch_echarts.sh # 下载 ECharts 到本地（离线演示）
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── run.sh
└── run.bat
```

## 如何运行

### Linux / macOS

```bash
cd /home/narcissu/项目/fupanben
cp -n .env.example .env        # 周报不填 key 也能跑（走本地统计降级）
bash run.sh                 # 自动建虚拟环境、装依赖、启动
# 打开 http://127.0.0.1:8000
```

### Windows

需要 Python 3.10 或以上（安装时勾选 Add Python to PATH）。在项目目录打开 PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
notepad .env
python -m uvicorn app.main:app --reload --port 8000
```

也可以直接双击 `run.bat`（或在该目录的命令提示符执行 `run.bat`）。打开
`http://127.0.0.1:8000`。Windows 下如果没有安装 `pdftotext`（Poppler），记录、统计、
AI 周报可以正常使用，但财报分析会提示无法提取 PDF；使用 Docker 方案则镜像已内置该工具。

### Docker（Windows / macOS / Linux 通用）

先安装并启动 Docker Desktop（Windows/macOS）或 Docker Engine（Linux）。在项目根目录：

```bash
cp -n .env.example .env          # 已存在 .env 时不会覆盖，里面填 DEEPSEEK_API_KEY
docker compose up -d --build     # 首次构建需要几分钟
# 打开 http://127.0.0.1:8000
```

常用命令：`docker compose logs -f app` 查看日志，`docker compose down` 停止，修改代码后
再次执行 `docker compose up -d --build` 重建。如果 8000 端口被占用，把
`docker-compose.yml` 中 ports 改为 `"8001:8000"`，然后访问 `http://127.0.0.1:8001`。
数据库文件位于宿主机的 `data/app.db`，通过数据卷映射到容器内。

离线图表（校内网络访问不了 CDN 时执行一次）：

```bash
bash scripts/fetch_echarts.sh
```

## 页面（对应 R1 的 5 页以上要求）

`/register` `/login` `/` `/records` `/records/new` `/records/{id}` `/records/{id}/edit` `/market` `/stats` `/financials` `/profile`

## 接口（对应 R2）

- `POST /api/auth/register` `POST /api/auth/login` `GET/PATCH /api/auth/me`
- `GET/POST /api/records` `GET/PUT/DELETE /api/records/{id}`
- `GET/POST/DELETE /api/checklist`
- `GET /api/stats/overview`
- `POST /api/ai/weekly-report`
- `GET/POST /api/ai/financials/{symbol}`（巨潮资讯公告检索 + AI 财报研判，仅财报模式）
- `POST /api/ai/market-analysis`（大盘指数研判：AkShare 取数 + 指标计算 + AI 大盘模式）
- `GET /api/health`

## 下一步建议

1. 先跑通：注册 → 记一笔 → 统计 → AI 周报。
2. 核心定位是“决策复盘”，不接行情、不做模拟盘：股票代码可用于检索定期报告，不展示价格，依赖最少、演示最稳。
3. 边界测试：空输入、断网、重复提交、超长文本、特殊字符（前端已带 esc 转义和按钮防重复提交）。

## 类目提醒

个人主体不能做股票信息服务/证券投资咨询。本项目定位为学习复盘工具，页面明确
「不构成投资建议」，AI 提示词禁止预测和荐股；最终类目以微信后台可选为准。

## A 股财报分析

本地需安装 pdftotext（Ubuntu 可用 sudo apt install poppler-utils），Docker 已包含。
登录后打开 /financials，输入 600519、000001.SZ 或 920001.BJ。
GET /api/ai/financials/{symbol} 检索巨潮资讯滚动 12 个月内公开的中文定期报告，
排除摘要和英文版。股票目录按小时、公告按 10 分钟在进程内缓存。
POST 同一路径自动提取最近最多 8 份报告前 18 页中含财务指标的页面（每份最多 4800 字符），
把标题、公告日期及节选发给 DeepSeek，不发送个人记录。需配置 DEEPSEEK_API_KEY，调用会消耗额度。
财报解读采用 app/skills/analyze-stock-trend 的「仅财报模式」方法论（系统提示 = skill 全文 + 数据口径参考），只输出经营质量、边际变化、风险、条件情景与跟踪清单，不判断股价与估值。
无法提取的报告不参与分析。原文仍可阅读。周报的本地降级不适用于财报。

## 大盘分析

登录后打开 /market，选择指数（上证/深证/创业板/沪深300/中证500/科创50）和时间段（6个月/1年/2年）。
后端用 AkShare（新浪源）取指数日线，计算区间收益、近3/6/12个月收益、20/52周均线及斜率、
年化波动、最大回撤、量能比，再按 analyze-stock-trend 的「大盘模式」交给 DeepSeek 生成研判
（方向+证据强度、指标表、条件性判断、风险与反证、跟踪清单）。市场广度与估值分位无免费可靠
数据源时如实缺失。数据源为免费第三方接口，可能延迟或偶发不可用；不构成投资建议。
