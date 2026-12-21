# 项目进度 · 工作台（Park Studio）

- 更新时间：2026-12-21 17:42
- 总体状态：**✅ 已安装、已启动、核心依赖齐全，Web 版可用；已配开机自启 + Git 关联 + 每周一自动更新（飞书通知）**
- 访问地址：<http://127.0.0.1:8792/>

## 一、已完成

| # | 事项 | 结果 / 证据 | 完成时间 |
|---|---|---|---|
| 1 | 源码获取 | `zinan92/park-studio` main 分支 tarball（46,423,778 字节 ≈ 44 MB）解压到 `E:\工作台\park-studio` | 12-21 17:03 |
| 2 | 代码核对 | `pyproject.toml`：v0.6.1，要求 Python ≥ 3.11，5 个核心依赖 | 17:03 |
| 3 | 独立虚拟环境 | `E:\工作台\park-studio\.venv`，Python 3.13.14，未装任何系统级软件 | 17:04 |
| 4 | 安装核心依赖 | `pip install -e .` 成功，fastapi / uvicorn / pyyaml / httpx / websockets / pydantic 等 21 个包 | 17:04 |
| 5 | 启动服务 | `serve --host 127.0.0.1 --port 8792`，8 项自检通过 | 17:05 |
| 6 | 首次初始化 | 自动生成 `C:\Users\Administrator\.park-studio\config.yaml` 与 `studio.db` | 17:06 |
| 7 | 项目归档 | README / 搭建记录 / 项目进度 / `start-park-studio.bat` | 17:12 |
| 8 | **yt-dlp 安装到 D 盘** | 新目录 `D:\yt-dlp`，`yt-dlp 2026.12.12`（`D:\yt-dlp\bin\yt-dlp.exe` + `yt_dlp` 模块） | 17:19 |
| 9 | **faster-whisper 安装到 D 盘** | 新目录 `D:\faster-whisper`，`faster-whisper 1.2.1` + `ctranslate2 4.9.4` / `av 19.1.0` / `onnxruntime 1.32.0` | 17:20 |
| 10 | 接入虚拟环境 | `.venv\Lib\site-packages\park_studio_extras.pth` 追加 `D:\faster-whisper`、`D:\yt-dlp`，venv 内可直接 `import faster_whisper / yt_dlp` | 17:20 |
| 11 | **修复 Windows 下 Chrome 识别** | `src/park_studio/deps.py::_detect_chrome()` 改为优先复用 `cdp.find_chrome_binary()`（含 Windows 路径），doctor 已识别 `C:\Program Files\Google\Chrome\Application\chrome.exe` | 17:21 |
| 12 | **配置调整** | `aiBackend: codex`、`transcribeEngine: faster-whisper`、`projectRoot: E:/工作台/projects`、`watchDir: E:/工作台/projects/Inbox`、`obsidianPath: E:/知识库/ai-knowledge-base` | 17:21 |
| 13 | 目录与知识库 | 新建 `E:\工作台\projects`、`E:\工作台\projects\Inbox`；知识库挂载成功（`mounted: true`，扫描到 4 个知识库文件夹） | 17:21 |
| 14 | 重启验证 | 服务重启后 `/api/health` 200；`active_ai.backend = codex`；`cutEnv`: `transcribe: faster_whisper`、`ready: true`、`fixes: []` | 17:22 |
| 15 | **关联 Git 上游** | `git init -b main`；`origin = https://github.com/zinan92/park-studio.git`；fetch/reset 到 `origin/main`（`4f4aa50`）；本地修复提交 `83a23e2`（deps.py）；仓库配置代理 `127.0.0.1:10808`；实测 `pull --rebase --autostash` → Already up to date | 17:33 |
| 16 | **开机自启** | 启动文件夹写入 `Park Studio Server.bat`（GBK 编码）→ 调用 `E:\工作台\start-park-studio-server.bat`（先探测健康接口，未运行才最小化拉起服务、不开浏览器）；冷启动实测：health 200，端口 8792 LISTENING（PID 25040） | 17:36 |
| 17 | **每周自动更新任务** | WorkBuddy 定时任务「Park Studio 工作台每周更新」（ID `2d857872-6191-4094-ab00-b80a2a989e4d`），`FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0`，ACTIVE，下次 2026-12-28 09:00；流程同 cheat-on-content：Git Bash 经 v2rayN 代理 `pull --rebase --autostash` → 有更新则报告提交并重启 8792 服务、健康检查 → 飞书 Webhook 推送（`AutoMedia` 开头 + 精确到秒时间戳） | 17:38 |
| 18 | **飞书通道验证** | 向同一个群机器人 Webhook 发送配置完成消息，返回 `{"code":0,"StatusMessage":"success"}`（消息时间 2026-12-21 17:35:28） | 17:35 |
| 19 | 重复进程清理 | 冷启动测试时出现 2 个 python 进程（6656/30452），已结束多余进程；之后由启动批处理拉起的 PID 25040 持续在线 | 17:36 |

## 二、环境体检（doctor）快照 · 17:21 复检

| 检查项 | 状态 | 说明 |
|---|---|---|
| Python 3.13.14（.venv） | OK | 满足 ≥ 3.11 |
| 核心 Python 依赖 | OK | fastapi / uvicorn / pyyaml / httpx / websockets 全部就绪 |
| 本地数据目录 + SQLite | OK | `C:\Users\Administrator\.park-studio\studio.db` |
| FFmpeg（必需） | OK | `D:\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.EXE` |
| faster-whisper（必需） | OK | 已装到 `D:\faster-whisper` |
| yt-dlp（必需） | OK | 已装到 `D:\yt-dlp`（经 venv 的 .pth 接入） |
| Node.js（可选） | OK | `C:\Users\Administrator\.workbuddy\binaries\node\versions\22.23.4-6\node.EXE` |
| Google Chrome（必需） | OK | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| 专用 Chrome CDP :9333 | INFO | 未启动（首次用时自动拉起，待实测） |
| Obsidian 库（可选） | OK | `E:\知识库\ai-knowledge-base`（已挂载，4 个文件夹） |
| AI 引擎 `codex` | OK ★当前默认 | Codex CLI 0.177.4，`~/.codex/auth.json` 已存在 |
| AI 引擎 `agy` | OK | Antigravity CLI 1.5.31（备用，可随时切换） |
| AI 引擎 `gemini` / `claude` | MISS | 未安装，不使用 |
| Gemini API Key | 未配置 | 不使用 |

## 三、当前配置要点（`~/.park-studio/config.yaml`）

| 配置 | 当前值 | 说明 |
|---|---|---|
| `aiBackend` | `codex` | 本机已登录 codex；如需改用 Antigravity 可改 `agy` |
| `transcribeEngine` | `faster-whisper` | 已装到 D 盘并接入 venv |
| `projectRoot` | `E:/工作台/projects` | 新建目录 |
| `watchDir` | `E:/工作台/projects/Inbox` | 原片监听目录 |
| `obsidianPath` | `E:/知识库/ai-knowledge-base` | 已挂载 |
| `onboardingDone` | `false` | 尚未走引导 |
| `chromePort` / `chromeProfile` | `9333` / `~/.park-studio/chrome-profile` | 默认值 |
| `platformTransportMode` | `cli_first` | 官方 CLI 优先，未就绪回退 CDP |

## 四、D 盘新增目录与虚拟环境接入

| 目录 | 内容 | 版本 |
|---|---|---|
| `D:\yt-dlp` | `bin\yt-dlp.exe`、`yt_dlp` 模块、dist-info | yt-dlp 2026.12.12 |
| `D:\faster-whisper` | `faster_whisper` 模块、ctranslate2、av、onnxruntime、tokenizers、huggingface_hub 等 | faster-whisper 1.2.1 |

接入方式：`E:\工作台\park-studio\.venv\Lib\site-packages\park_studio_extras.pth`，内容两行：

```text
D:\faster-whisper
D:\yt-dlp
```

> 说明：两个包的文件都在 D 盘；venv 只多了这个 40 字节的 `.pth` 索引文件。这样 Park Studio 启动的 Python 进程能直接导入它们。

## 五、进行中 / 待验证

- [ ] 页面各功能页（选题、剪辑、发布、运营、复盘、系统）逐一打开确认无报错
- [ ] 首次引导（打开工作台应弹出 onboarding：选平台、AI 引擎、剪辑 Agent）
- [ ] 专用 Chrome CDP（:9333）在 Windows 上实际拉起一次，验证隔离 Profile 可登录
- [ ] faster-whisper 实际转写一次：首次会下载 `small` 模型（约 460 MB，默认缓存到 `C:\Users\Administrator\.cache\huggingface`）
- [ ] yt-dlp 实际解析一条链接
- [ ] 数据持久化验证（重启服务后 `studio.db` 数据仍在）

## 六、待办清单

### P1（装上就能用必需）
- ~~补装 faster-whisper / yt-dlp~~ ✅ 已完成
- ~~切换 AI 引擎~~ ✅ 已完成（codex）
- ~~修正 Windows 路径~~ ✅ 已完成
- ~~修复 Chrome 检测~~ ✅ 已完成
- ~~挂载 Obsidian 库~~ ✅ 已完成

（P1 已清空）

### P2（体验与常驻）
- ~~配置开机自启~~ ✅ 已完成（启动文件夹 bat；无需 macOS launchd）
- ~~git 关联与自动更新~~ ✅ 已完成（origin=上游；每周一 09:00 自动拉取 + 飞书通知）
- [ ] 完成首次引导（`onboardingDone: false`）
- [ ] 12 平台登录态：使用专用 Chrome 扫码登录各平台
- [ ] （可选）把 faster-whisper 模型缓存改到 D 盘：设置 `HF_HOME=D:\faster-whisper\models`
- [ ] （可选）yt-dlp 如需命令行直接用：可把 `D:\yt-dlp\bin` 加入 PATH
- [ ] 注意：每周更新任务执行时需 v2rayN（`127.0.0.1:10808`）在运行；若代理不可用会退回直连 / GitHub API 检测并报告"需人工处理"

### 已知平台差异（上游为 macOS / Linux 设计）
- `scripts/build-macos-app.sh`、`desktop/macos/`、launchd 开机自启、`mlx-whisper`、`osascript` 通知：Windows 不可用
- `scripts/install.sh` 为 bash 脚本，Windows 下改用本项目的 `.venv` + `start-park-studio.bat`

## 七、关键位置速查

| 项 | 路径 |
|---|---|
| 源码 | `E:\工作台\park-studio` |
| 虚拟环境 | `E:\工作台\park-studio\.venv` |
| 数据 / 配置 | `C:\Users\Administrator\.park-studio\` |
| 一键启动 | `E:\工作台\start-park-studio.bat`（开浏览器）；`start-park-studio-server.bat`（后台，自启用） |
| 开机自启入口 | 启动文件夹 `Park Studio Server.bat` → 调用上面的 server 批处理 |
| 每周更新任务 | WorkBuddy 定时任务「Park Studio 工作台每周更新」（每周一 09:00，飞书通知） |
| yt-dlp（D 盘） | `D:\yt-dlp` |
| faster-whisper（D 盘） | `D:\faster-whisper` |
| 视频工程目录 | `E:\工作台\projects`（原片放 `Inbox`） |
| 知识库 | `E:\知识库\ai-knowledge-base` |
| 服务地址 | <http://127.0.0.1:8792/> |
| 健康接口 | <http://127.0.0.1:8792/api/health> |
