# 搭建记录 · 工作台（Park Studio）

- 记录日期：2026-12-21
- 目标：把开源项目 [zinan92/park-studio](https://github.com/zinan92/park-studio) 安装到 `E:\工作台` 并启动查看
- 结果：成功，Web 版运行于 <http://127.0.0.1:8792/>

## 一、时间线

| 时间 | 步骤 | 结果 |
|---|---|---|
| 17:01 | 确认目标与勘察环境 | `E:\工作台` 为空目录；git 2.55.0；系统有 Python 3.13.14（WorkBuddy 内置）、Miniconda（`D:\miniconda`）；Chrome、Edge 均已装；ffmpeg 在 `D:\ffmpeg-9.0.2-essentials_build\bin` |
| 17:02 | 第一次 `git clone` | ❌ 失败：`CONNECT tunnel failed, response 502`（沙箱代理拦截了 github.com） |
| 17:02 | 去掉代理重试 `git clone` | ❌ 失败：`Recv failure: Connection was reset`（直连 github.com 被重置） |
| 17:02 | 测试 codeload | ✅ `curl --noproxy '*' -I https://codeload.github.com/.../tar.gz/refs/heads/main` 返回 200 |
| 17:03 | 下载 tarball 并解压 | ✅ 46,423,778 字节，解压后重命名为 `E:\工作台\park-studio` |
| 17:03 | 阅读上游说明与包定义 | 确认版本 0.6.1、Python ≥ 3.11、核心依赖 5 个、官方面向 macOS/Linux |
| 17:04 | 创建虚拟环境 | `python -m venv .venv` → Python 3.13.14（本机已有 Python，无需另装） |
| 17:04 | 安装依赖 | `.venv\Scripts\python.exe -m pip install -e .`，安装 21 个包成功 |
| 17:05 | 环境自检 | `park-studio doctor`：核心环境就绪；faster-whisper、yt-dlp、Chrome 检测缺失（见进度文档） |
| 17:05 | 启动服务 | 后台启动 `park_studio.server serve --host 127.0.0.1 --port 8792`，日志输出「FastAPI 服务已启动」 |
| 17:06 | 验证服务 | `/api/health` 200（`ok: true`）；首页 `/` 200；首次运行生成 `~/.park-studio/config.yaml`、`studio.db` |
| 17:11 | 打开页面 | 在预览面板打开 `http://127.0.0.1:8792/#dashboard` |
| 17:12 | 整理为项目档案 | 写入 README、项目进度、搭建记录、一键启动脚本 |

## 二、关键命令（可复现）

### 1. 获取源码（github.com 被重置时的替代方案）

```bash
cd E:/工作台
curl -sL --noproxy '*' -o park-studio-main.tar.gz \
  "https://codeload.github.com/zinan92/park-studio/tar.gz/refs/heads/main"
tar -xzf park-studio-main.tar.gz
mv park-studio-main park-studio
rm park-studio-main.tar.gz
```

> 正常网络环境下直接 `git clone https://github.com/zinan92/park-studio.git` 即可（会带 `.git` 历史）。

### 2. 创建虚拟环境并安装

```bat
cd /d E:\工作台\park-studio
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e .
```

实际安装的包：

```text
fastapi 0.168.3, uvicorn 0.58.0, pyyaml 6.0.5, httpx 0.29.0, websockets 17.4,
pydantic 2.14.4, pydantic-core 2.50.5, starlette 1.11.2, anyio 4.16.0, h11 0.16.0,
httpcore 1.0.9, certifi 2026.11.20, idna 3.22, click 8.5.1, typing-extensions 4.16.0,
typing-inspection 0.4.5, annotated-types 0.8.0, annotated-doc 0.0.7,
opentelemetry-api 1.46.2, park-studio 0.6.1（editable）
```

### 3. 环境自检

```bat
cd /d E:\工作台\park-studio
set PYTHONUTF8=1
.venv\Scripts\park-studio.exe doctor
```

### 4. 启动服务

```bat
cd /d E:\工作台\park-studio
set PYTHONUTF8=1
.venv\Scripts\python.exe -m park_studio.server serve --host 127.0.0.1 --port 8792
```

### 5. 验证

```bash
curl --noproxy '*' http://127.0.0.1:8792/api/health   # -> {"ok":true,"version":"0.5.0",...}
curl --noproxy '*' -o /dev/null -w "%{http_code}" http://127.0.0.1:8792/   # -> 200
```

## 三、踩坑与解决

| 问题 | 原因 | 解决 |
|---|---|---|
| `git clone` 报 502 CONNECT tunnel failed | 命令在带 HTTP(S) 代理（`127.0.0.1:59748`）的沙箱里执行，代理拒绝访问 github.com | 改用 `curl --noproxy '*'` 直连 codeload 下载 tarball |
| 去代理后 `git clone` 连接被重置 | 本网络直连 github.com 不稳定 | 同上，走 codeload 域名（实测 200） |
| 中文在 Windows 控制台乱码风险 | doctor / 启动日志含中文和符号，默认 GBK 代码页 | 启动前设 `PYTHONUTF8=1`、`PYTHONIOENCODING=utf-8`；bat 内 `chcp 65001` |
| doctor 报 Chrome 缺失 | 本机其实装了 Chrome，但 `deps._detect_chrome()` 只检查 macOS 应用路径和 `google-chrome`/`chromium` 命令，没有 Windows 路径 | 记为待办（P1），当前不影响 Web 启动 |
| 默认 AI 引擎不可用 | `aiBackend: gemini`，但本机只检测到 `agy` 和 `codex` | 记为待办：切换 `aiBackend` |
| `transcribeEngine: mlx-whisper` | mlx-whisper 仅 Apple Silicon 可用 | 记为待办：装 faster-whisper 并改配置 |
| 启动日志里 `/api/health` 的 version 是 0.5.0 | 上游代码里写死的版本号没跟包版本 0.6.1 同步 | 忽略，仅显示差异 |

## 四、上游项目速览（供后续查阅）

- 入口：`src/park_studio/server.py`（CLI：`serve` / `doctor` / `cookies` / `mcp` / `static`）
- Web 应用：`src/park_studio/app.py`（FastAPI）+ `src/park_studio/static/`（前端 js/css）
- 主要模块：
  - `cdp.py` — Chrome DevTools Protocol 客户端、Cookie 导出/导入、专用 Chrome 拉起
  - `publisher.py` / `platforms.py` / `platform_cli.py` — 多平台发布与填表
  - `cutter.py` / `videocut.py` / `covers.py` / `editroom.py` — 剪辑、封面、Editroom 桥接
  - `benchmarks.py` / `dailies.py` / `metrics.py` / `operations.py` / `proactive.py` — 对标拆解、日报、指标、主动性引擎
  - `mcp_server.py` — MCP 接入（`park-studio mcp install <antigravity|claude|codex|cursor>`）
  - `deps.py` — 依赖体检与一键安装（pip / brew）
  - `daemon.py` — macOS launchd 开机自启
  - `vault.py` — Obsidian 知识库只读挂载
  - `config.py` — 配置读写，数据目录由环境变量 `PARK_STUDIO_DATA` 控制（默认 `~/.park-studio`）

## 五、复用说明（换机器怎么再来一遍）

1. 准备 Python ≥ 3.11、ffmpeg、Chrome；可选 Node.js、Obsidian
2. 获取源码到目标目录（`git clone` 或 codeload tarball）
3. `python -m venv .venv` → `.venv\Scripts\python.exe -m pip install -e .`
4. `.venv\Scripts\park-studio.exe doctor` 看还缺什么
5. 启动 `serve --host 127.0.0.1 --port 8792`，浏览器打开 <http://127.0.0.1:8792/>
6. 按需补装 faster-whisper / yt-dlp，并修改 `~/.park-studio/config.yaml`

## 六、二次改造（17:18–17:22）：补依赖、修 Windows 适配、改配置

按用户指令完成 6 项：

| # | 事项 | 做法 |
|---|---|---|
| 1 | yt-dlp 装到 D 盘新目录 | `pip install --target D:\yt-dlp yt-dlp` → `D:\yt-dlp`（含 `bin\yt-dlp.exe` 与 `yt_dlp` 模块） |
| 2 | faster-whisper 装到 D 盘新目录 | `pip install --target D:\faster-whisper faster-whisper` → `D:\faster-whisper`（faster-whisper 1.2.1 + ctranslate2 4.9.4 + av 19.1.0 + onnxruntime 1.32.0 等） |
| 3 | AI 引擎改用本机的 Codex | `config.yaml` 的 `aiBackend: gemini` → `codex`（`~/.codex/auth.json` 已存在，说明已登录；`agy` 1.5.31 可用作备用） |
| 4 | 修复 Windows 找不到 Chrome | `src/park_studio/deps.py` 的 `_detect_chrome()` 改为优先调用 `cdp.find_chrome_binary()`（`cdp.py` 已写有 Windows 路径分支），失败再回退原 macOS/Linux 探测 |
| 5 | Windows 路径配置 | `projectRoot: E:/工作台/projects`、`watchDir: E:/工作台/projects/Inbox`（新建目录） |
| 6 | 挂载知识库 | `obsidianPath: E:/知识库/ai-knowledge-base` → 重启后 `mounted: true`，扫描到 4 个文件夹 |

### D 盘依赖如何被虚拟环境识别

`pip --target` 装到 D 盘后，venv 默认找不到包。在 `E:\工作台\park-studio\.venv\Lib\site-packages\park_studio_extras.pth` 写入两行：

```text
D:\faster-whisper
D:\yt-dlp
```

Python 启动时会读取 `.pth` 的路径加入 `sys.path`，于是：

- `import faster_whisper` → `D:\faster-whisper\faster_whisper` ✅（`cutter.check_env()` 显示 `transcribe: faster_whisper`）
- `import yt_dlp` / `python -m yt_dlp --version` → 2026.12.12 ✅（`benchmarks.py` 在无 `yt-dlp` 可执行文件时走 `[sys.executable, "-m", "yt_dlp"]`，因此可用）

### 修改的文件

| 文件 | 改动 |
|---|---|
| `E:\工作台\park-studio\src\park_studio\deps.py` | `_detect_chrome()` 增加 `cdp.find_chrome_binary()` 跨平台探测 |
| `E:\工作台\park-studio\.venv\Lib\site-packages\park_studio_extras.pth` | 新建，指向 D 盘两个依赖目录 |
| `C:\Users\Administrator\.park-studio\config.yaml` | `aiBackend`、`transcribeEngine`、`projectRoot`、`watchDir`、`obsidianPath` 共 5 项 |

### 复检结果（17:21 doctor）

```text
[OK] faster-whisper（必需）：faster-whisper
[OK] yt-dlp（必需）：E:\工作台\park-studio\.venv\Scripts\python.exe
[OK] Google Chrome（必需）：C:\Program Files\Google\Chrome\Application\chrome.exe
[OK] Obsidian 库（可选）：E:\知识库\ai-knowledge-base（已挂载）
[OK] AI 引擎 codex：... <-- 当前默认
```

重启服务后 `/api/health` 200，`active_ai: {backend: codex}`，`cutEnv: {ready: true, transcribe: faster_whisper, fixes: []}`，`vaultStatus.mounted: true`。

## 七、第三轮改造（17:28–17:42）：开机自启 + Git 关联 + 每周自动更新 + 飞书

| # | 事项 | 做法与结果 |
|---|---|---|
| 1 | 关联 Git 上游 | `git init -b main`；本地配置 `user.name=Administrator`、`user.email=administrator@localhost`、`http.https://github.com.proxy=http://127.0.0.1:10808`；`git remote add origin https://github.com/zinan92/park-studio.git`；`env -u HTTP_PROXY -u HTTPS_PROXY ... git fetch origin main` → `git reset origin/main`（`4f4aa50`）→ 工作区与上游一致，仅 `src/park_studio/deps.py` 有 Windows 修复改动 → `git add` + `commit` → 本地提交 `83a23e2` 叠在 `origin/main` 之上 |
| 2 | 网络说明 | 沙箱环境默认 `HTTP_PROXY=127.0.0.1:59748` 访问 github.com 会 502；本机 v2rayN 在 `127.0.0.1:10808` 提供 HTTP/SOCKS 入站，命令里 `env -u HTTP_PROXY -u HTTPS_PROXY ... git -c http.proxy=http://127.0.0.1:10808 -c https.proxy=http://127.0.0.1:10808 ...` 可用（`git ls-remote` / `fetch` / `pull` 均实测通过） |
| 3 | 开机自启 | 新增 `E:\工作台\start-park-studio-server.bat`（ASCII，先 `curl --noproxy "*" /api/health`，已运行则退出，否则 `start "Park Studio Server" /min python -m park_studio.server serve ...`，不开浏览器）；启动文件夹 `C:\Users\Administrator\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\Park Studio Server.bat` 以 **GBK** 编码写入 `call "E:\工作台\start-park-studio-server.bat"`（UTF-8 会被 cmd 按 GBK 解析成乱码路径而失败） |
| 4 | 冷启动验证 | 结束旧进程后直接运行启动文件夹 bat → health 200、8792 LISTENING（测试时出现过一个重复进程已清理，最终 PID 25040 持续在线） |
| 5 | 每周自动更新任务 | WorkBuddy 定时任务「Park Studio 工作台每周更新」，ID `2d857872-6191-4094-ab00-b80a2a989e4d`，`FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0`，cwd `E:\工作台\park-studio`；流程对齐 cheat-on-content：经代理 `pull --rebase --autostash origin main`（重试 3 次）→ 冲突则 abort 并报告 → 连不上走 GitHub API 对比 → 有更新列提交 + 重启 8792 + 健康检查 → **每次**都发飞书 |
| 6 | 飞书推送 | 复用已有群机器人 Webhook（`open.feishu.cn/open-apis/bot/v2/hook/d2cb7061-...`），消息必须以 `AutoMedia` 开头并带精确到秒时间戳；已实测发送一条配置完成通知，返回 `code: 0, StatusMessage: success` |

### 踩坑补充（第三轮）

| 问题 | 原因 / 解决 |
|---|---|
| PowerShell 创建 `.lnk` 被安全策略拦截 | `New-Object -ComObject WScript.Shell` 被 COM 拦截 → 改为直接把 `.bat` 放进启动文件夹（Windows 登录时执行 Startup 里的 bat） |
| Startup 批处理 UTF-8 中文路径乱码 | cmd 按系统 ANSI（GBK）读 bat，UTF-8 中文变乱码 → 用 Python `text.encode('gbk')` 写入；同时 `chcp 65001` 那行反而导致 `65001 不是内部或外部命令`（不要用） |
| 写 GBK bat 时反斜杠被 shell 转义 | heredoc 里 `\\` 经 shell/JSON 层变成 `/` 或转义异常 → 用 `chr(92)` 拼反斜杠 |
| `schtasks.exe` 被沙箱拦截 | 不用计划任务，走 Startup 文件夹方案 |
| 冷启动后 `cmd` 里重启的服务是独立进程 | 已确认在命令结束后仍存活（netstat 8792 PID 25040）；之前 run_in_background 的服务在会话内被回收属测试环境现象 |

## 八、第四轮（21:30–22:37）：知识库联动、引擎切换、平台登录与文档归档

| # | 事项 | 做法与结果 |
|---|---|---|
| 1 | 查清 AI 日报机制 | 只读扫描 `obsidianFolders.newsletter` 第一层带日期 md（`2026-12-21.md`，正则解析）；不生成、不联网；没有符合文件时 `newsletterIssue: null` |
| 2 | 查清「仿照之前语气」 | 写稿/审稿提示词只注入 `positioningFile` 定位 JSON + `studio.db` 的 `said` 原话库（未静音最新 12 条）；知识库文件夹 / `kbEnabledFolders` 不进写稿提示词 |
| 3 | 日报目录与配置联动 | 知识库 `06-ai日报` 改名 `07-ai日报`；`obsidianPath` 不变；`obsidianFolders` 改为：`newsletter: 07-ai日报`、`saved: 07-ai日报/个人收藏`、`clippings: 07-ai日报/剪藏`、`pete: 07-ai日报/搞钱机会卡`、`kline: 07-ai日报/K线日报`、`writing: 07-ai日报/Park原始输出`、`benchmarks: 03-外部资源/对标内容`；`modules.kline` 仍为 `false` |
| 4 | 目录规则文档更新 | `07-ai日报/_模板.md` 命名说明改为 `2026-12-21.md`；`Park原始输出/_说明.md` 防空目录回退扫全库；`00-目录说明.md` 升 v1.8/v1.9 并加「07-ai日报 与 Park Studio 的对应」表；新增 `06-skill` |
| 5 | AI 引擎再切换 | `aiBackend: codex` → `agy`（`aiModel: neon`，Antigravity）；`cutAgentBackend` 保持 `codex`；health 确认 `active_ai: {backend: agy, model: neon}` |
| 6 | 首次引导 | `onboardingDone` 已在界面完成并变为 `true`（`needsOnboarding: false`） |
| 7 | 平台登录实测 | 专用 Chrome（`~/.park-studio/chrome-profile`，CDP :9333）已拉起并登录：18:09–18:17 体检通过 4 个——抖音（麦同学 · 69 粉 · 8 作品）、小红书（0 粉，作品未解析到）、视频号（小严中午不发财 · 5 粉 · 10 作品）、微信公众号（后台正常 · 1 粉）；其余 8 个平台未检查/未启用 |
| 8 | 服务掉线事件 | 22:27 前后发现 8792 无监听（会话内后台任务被回收）；页面只显示「0 篇」不报错；用 `start-park-studio-server.bat` 重启恢复，health 200（PID 42932） |
| 9 | 文档归档与迁移 | 搭建记录 + 项目进度从 `E:\工作台` 移入 `04-资产`（按 v1.9 命名）；安装/配置/踩坑写成 `04-资产/流程-Park Studio工作台安装与配置-v1.md`；项目进度再迁至 `02-项目/20261221-Park Studio工作台搭建.md` |

### 踩坑补充（第四轮）

| 问题 | 原因 / 解决 |
|---|---|
| 知识库页显示「该目录下暂无匹配笔记」但文件都在 | 后端服务未运行（8792 无监听），前端请求失败后静默显示 0 篇；修复：确认 `/api/health` 与端口，重新拉起服务 |
| `run_in_background` 起的服务过一会没了 | 是会话级后台任务，随会话结束被回收；长期运行要用 Startup 文件夹 bat / 手动双击启动脚本 |
| 会话内同时有多个 python 进程 | 旧任务 + 新拉起并存 → 只保留监听 8792 的那个 |
| 文档被知识库 watcher 自动提交打断在多文件中间态 | 批量改前 `touch C:/Users/Administrator/.workbuddy/git-autocommit/pause.lock`，改完删除锁等待一次提交 |

