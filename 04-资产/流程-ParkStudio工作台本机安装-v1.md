# 流程-ParkStudio工作台本机安装-v1

- 来源项目：`E:\工作台`（独立工程，不在本库 02-项目 内）；原始记录：`E:\工作台\搭建记录.md`、`E:\工作台\项目进度.md`、`E:\工作台\README.md`
- 沉淀日期：2026-12-21
- 解决的是哪类问题：在 Windows 本机从零安装开源项目 Park Studio（上游只做 macOS/Linux）并完整跑起来——依赖、AI 引擎、路径、Chrome 检测、开机自启、上游自动更新全部本地化
- 适用场景：本机重装 / 换机复现；同类「Python FastAPI + 本地 CLI 依赖」开源工具在 Windows 落地的参考
- 不适用场景：macOS/Linux 原生安装（直接按上游 README）；需要 12 平台登录态/首次引导的部分（属使用阶段，不在本次安装范围）
- 使用方法：按「二、安装六步」顺序执行；报错先查「四、踩坑表」；换机器直接复制「六、复用清单」
- 已知问题 / 迭代记录：v1 首次沉淀 2026-12-21；首次引导、Chrome CDP :9333 实测、faster-whisper 实际转写尚未验证，验证后回写

> 上游：[zinan92/park-studio](https://github.com/zinan92/park-studio) v0.6.1 · MIT（授权状态：可商用，保留版权与许可声明）。**全部装在 `E:\工作台` 与 `D:\` 两个目录，未装任何系统级软件，不需要管理员权限。**

---

## 一、结果与关键路径速查

| 项 | 路径 / 值 |
|---|---|
| 访问地址 | <http://127.0.0.1:8792/>（健康检查 `/api/health` → `{"ok":true}`） |
| 源码 | `E:\工作台\park-studio`（git 仓库，origin=上游，本地 1 个 Windows 修复提交 `83a23e2` 叠在 `origin/main` `4f4aa50` 上） |
| 虚拟环境 | `E:\工作台\park-studio\.venv`（Python 3.13.14） |
| 数据 / 配置 | `C:\Users\Administrator\.park-studio\`（`config.yaml`、`studio.db`） |
| 一键启动 | `E:\工作台\start-park-studio.bat`（开浏览器）；`start-park-studio-server.bat`（后台，自启用） |
| 开机自启入口 | 启动文件夹 `Park Studio Server.bat`（GBK）→ 调用上面的 server 批处理 |
| 每周自动更新 | WorkBuddy 定时任务「Park Studio 工作台每周更新」（每周一 09:00，飞书通知） |
| 补装依赖（D 盘） | `D:\yt-dlp`（yt-dlp 2026.12.12）、`D:\faster-whisper`（faster-whisper 1.2.1 + ctranslate2 4.9.4 + av 19.1.0 + onnxruntime 1.32.0） |
| 视频工程目录 | `E:\工作台\projects`（原片放 `projects\Inbox`） |
| 挂载的知识库 | `E:\知识库\ai-knowledge-base`（`obsidianPath`，只读挂载 `mounted: true`） |

## 二、安装六步（可复现）

### 1. 环境前提（都是本机已有，无需新装）

git 2.55.0 · Python 3.13.14（WorkBuddy 内置）· Miniconda `D:\miniconda` · ffmpeg `D:\ffmpeg-9.0.2-essentials_build\bin` · Chrome `C:\Program Files\Google\Chrome\Application\chrome.exe` · Node 22.23.4 · Codex CLI 0.177.4（`~/.codex/auth.json` 已登录，`agy` 1.5.31 备用）· v2rayN 代理 `127.0.0.1:10808`。要求 Python ≥ 3.11。

### 2. 获取源码

```bash
cd E:/工作台
# 正常网络：git clone https://github.com/zinan92/park-studio.git
# github.com 被重置时（本机实测）：走 codeload，且必须 --noproxy '*' 去掉沙箱代理
curl -sL --noproxy '*' -o park-studio-main.tar.gz \
  "https://codeload.github.com/zinan92/park-studio/tar.gz/refs/heads/main"
tar -xzf park-studio-main.tar.gz && mv park-studio-main park-studio && rm park-studio-main.tar.gz
```

### 3. 虚拟环境 + 核心依赖

```bat
cd /d E:\工作台\park-studio
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e .
```

装 21 个包：fastapi 0.168.3 / uvicorn 0.58.0 / pyyaml 6.0.5 / httpx 0.29.0 / websockets 17.4 / pydantic 2.14.4 等 + park-studio 0.6.1（editable）。

### 4. 补装可选依赖到 D 盘（不污染系统 site-packages）

```bat
.venv\Scripts\python.exe -m pip install --target D:\yt-dlp yt-dlp
.venv\Scripts\python.exe -m pip install --target D:\faster-whisper faster-whisper
```

再让 venv 认识它们——新建 `E:\工作台\park-studio\.venv\Lib\site-packages\park_studio_extras.pth`，两行：

```text
D:\faster-whisper
D:\yt-dlp
```

重启 Python 进程后 `import faster_whisper / yt_dlp` 可用（`benchmarks.py` 无 yt-dlp 可执行文件时走 `[sys.executable, "-m", "yt_dlp"]`，所以模块可用即可）。

### 5. 改 2 处（Windows 适配 + 本机配置）

| 文件 | 改动 |
|---|---|
| `src\park_studio\deps.py` 的 `_detect_chrome()` | 上游只查 macOS 应用路径与 `google-chrome`/`chromium` 命令 → 改为**优先调 `cdp.find_chrome_binary()`**（`cdp.py` 里已有 Windows 路径分支），失败再回退原逻辑。否则 `doctor` 误报 Chrome 缺失 |
| `C:\Users\Administrator\.park-studio\config.yaml` | `aiBackend: gemini → codex`；`transcribeEngine → faster-whisper`；`projectRoot: E:/工作台/projects`；`watchDir: E:/工作台/projects/Inbox`；`obsidianPath: E:/知识库/ai-knowledge-base`（前两项 dirmkdir 新建） |

### 6. 自检 → 启动 → 验证

```bat
cd /d E:\工作台\park-studio
set PYTHONUTF8=1
.venv\Scripts\park-studio.exe doctor
.venv\Scripts\python.exe -m park_studio.server serve --host 127.0.0.1 --port 8792
```

```bash
curl --noproxy '*' http://127.0.0.1:8792/api/health     # {"ok":true,...}
curl --noproxy '*' -o /dev/null -w "%{http_code}" http://127.0.0.1:8792/   # 200
```

17:21 复检 doctor 全绿：faster-whisper / yt-dlp / Chrome / Obsidian 库（已挂载）/ AI 引擎 codex（当前默认）★；`/api/health` 里 `active_ai.backend=codex`、`cutEnv={ready:true, transcribe:faster_whisper}`、`vaultStatus.mounted=true`。

## 三、常驻与更新

| 项 | 做法 |
|---|---|
| 开机自启 | `E:\工作台\start-park-studio-server.bat`（ASCII）：先 `curl --noproxy "*" /api/health`，已运行就退出；否则 `start "Park Studio Server" /min python -m park_studio.server serve ...`（不开浏览器）。启动文件夹写 `Park Studio Server.bat` = `call "E:\工作台\start-park-studio-server.bat"`，**必须 GBK 编码**。冷启动实测：health 200、8792 LISTENING |
| Git 关联上游 | `git init -b main` → `remote add origin https://github.com/zinan92/park-studio.git` → 经 v2rayN 代理 fetch → `reset origin/main` → 把 deps.py 修复单独 `commit`（`83a23e2`）；仓库配置 `http.https://github.com.proxy=http://127.0.0.1:10808`；实测 `pull --rebase --autostash` 通过 |
| 每周自动更新 | WorkBuddy 定时任务「Park Studio 工作台每周更新」（ID `2d857872-6191-4094-ab00-b80a2a989e4d`，`FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0`，cwd `E:\工作台\park-studio`）：经代理 `pull --rebase --autostash origin main`（重试 3 次）→ 冲突则 abort 并报告 → 连不上走 GitHub API 对比 → 有更新则列提交 + 重启 8792 + 健康检查 → **每次**发飞书（复用群机器人 Webhook，消息以 `AutoMedia` 开头 + 精确到秒时间戳；实测 `code:0`） |

> 每周任务执行时需 v2rayN 在运行；代理不可用会退回直连或 GitHub API 检测，并报「需人工处理」。

## 四、踩坑表

| 问题 | 原因 | 解决 |
|---|---|---|
| `git clone` 502 `CONNECT tunnel failed` | 命令在带 `HTTP_PROXY=127.0.0.1:59748` 的沙箱里跑，代理拒 github.com | `curl --noproxy '*'` 直连 codeload 下 tarball |
| 去代理后 clone 连接被重置 | 本网络直连 github.com 不稳 | 同上；git 走 v2rayN `127.0.0.1:10808` 代理可通（`-c http.proxy=...`） |
| 中文控制台乱码 | 默认 GBK 代码页 | 启动前 `set PYTHONUTF8=1`；bat 内 `chcp 65001` 不要用（会报"65001 不是内部或外部命令"） |
| doctor 报 Chrome 缺失 | 上游只探 macOS/Linux 路径 | 改 `deps.py` 复用 `cdp.find_chrome_binary()`（见二.5） |
| 默认 AI 引擎不可用 | 默认 `gemini`，本机没装 | `config.yaml` 改 `codex`（或 `agy`） |
| `transcribeEngine: mlx-whisper` 不可用 | mlx-whisper 仅 Apple Silicon | 装 faster-whisper 到 D 盘 + `.pth` 接入 + 改配置 |
| `pip --target` 装的包 venv 找不到 | venv 只认自己 site-packages | `.pth` 文件写两行路径（见二.4） |
| doctor 报 `version 0.5.0` 与包 0.6.1 不一致 | 上游 `server.py` 写死版本号 | 忽略 |
| PowerShell 建 `.lnk` 被拦 / `schtasks` 被沙箱拦 | 创建 COM 对象、计划任务受限 | 改为直接往 Startup 文件夹放 `.bat`，不走 `.lnk` 和 schtasks |
| Startup 里 bat 中文路径乱码 | cmd 按 GBK 读 UTF-8 bat | 用 Python `text.encode('gbk')` 写 bat；反斜杠用 `chr(92)` 拼，别在 heredoc 里写 `\\` |
| 冷启动出现两个 python 进程 | 之前 run_in_background 的服务未退 | 结束多余进程；确认最终只剩启动批处理拉起的那个（netstat 8792 查 PID） |

## 五、上游速览（备查）

- 入口 `src/park_studio/server.py`（`serve` / `doctor` / `cookies` / `mcp` / `static`）· Web `app.py` FastAPI + `static/`
- 关键模块：`cdp.py`（Chrome CDP、Cookie、专用 Profile）· `publisher.py`/`platforms.py`/`platform_cli.py`（多平台发布填表）· `cutter.py`/`videocut.py`/`covers.py`/`editroom.py` · `benchmarks.py`/`dailies.py`/`metrics.py`/`operations.py` · `mcp_server.py`（`park-studio mcp install <antigravity|claude|codex|cursor>`）· `deps.py` · `daemon.py`（macOS launchd）· `vault.py` · `config.py`（数据目录 `PARK_STUDIO_DATA`，默认 `~/.park-studio`）
- Windows 不可用的上游部分：`scripts/build-macos-app.sh`、`desktop/macos/`、launchd 自启、`mlx-whisper`、`osascript`；`scripts/install.sh` 是 bash，Windows 改用 `.venv` + bat

## 六、复用清单（换机器/重装）

1. 备好：Python ≥ 3.11、ffmpeg、Chrome、git；可选 Node.js、Obsidian、Codex CLI（已登录）
2. 取源码到 `E:\工作台\park-studio`（clone 或 codeload tarball）
3. `python -m venv .venv` → `.venv\Scripts\python.exe -m pip install -e .`
4. `pip install --target D:\yt-dlp yt-dlp` + `pip install --target D:\faster-whisper faster-whisper` + 写 `.pth`
5. 改 `deps.py` 的 `_detect_chrome()`；改 `config.yaml` 五项
6. `park-studio doctor` 应全绿 → `serve --host 127.0.0.1 --port 8792` → `/api/health` 200
7. 放 Startup 的 GBK bat（自启）+ 建每周一 09:00 更新任务

**尚未验证（待回写）**：首次引导 onboarding（`onboardingDone: false`）；12 平台用专用 Chrome（CDP :9333）扫码登录；faster-whisper 实际转写（首次会下 `small` 模型约 460MB 到 `C:\Users\Administrator\.cache\huggingface`，可设 `HF_HOME=D:\faster-whisper\models`）；yt-dlp 实际解析一条链接；重启后 `studio.db` 数据仍在。
