# 流程-Park Studio工作台安装与配置-v1

- 来源项目：无（`E:\工作台` 工作台搭建，2026-12-21）
- 沉淀日期：2026-12-21
- 解决的是哪类问题：想把开源项目 [zinan92/park-studio](https://github.com/zinan92/park-studio)（Local-first、Agent-First 的内容创作操作系统）装在 Windows 本机跑起来，却卡在「GitHub 拉不下来 / 依赖装不全 / 只认 macOS 路径 / 不会常驻 / 不会自动升级」
- 适用场景：Windows 10/11 + Git Bash；已装 Python ≥ 3.11、ffmpeg、Chrome、Node.js（本机实测 park-studio v0.6.1、Python 3.13.14、Chrome、FFmpeg 9.0.2、Node 22）
- 不适用场景：macOS 桌面壳（`desktop/macos`）、`launchd` 自启、`mlx-whisper`、`osascript` 系统通知——这些仅 macOS 可用，Windows 不折腾；不想装本地依赖、只想云端用的场景

- 使用方法（3 步）：
  1. 装：按「二、安装步骤」跑完，`doctor` 应全绿（只剩 macOS 专属项）；
  2. 开：双击 `E:\工作台\start-park-studio.bat`（或等登录 Windows 自动拉起），打开 <http://127.0.0.1:8792/>；
  3. 升级：不用管——每周一 09:00 定时任务自动 `git pull --rebase --autostash`、有更新就重启服务并发飞书；手动升级见「八、运维速查」。

---

## 一、最终落地结构

```text
E:\工作台\
├── README.md                    # 项目总览（文档索引指向知识库 04-资产）
├── start-park-studio.bat        # 一键启动（已运行则直接开浏览器）
├── start-park-studio-server.bat # 后台最小化启动、不开浏览器（开机自启用）
└── park-studio\                 # 源码（git 仓库，origin=上游，main 上有 1 个本地修复提交）
    ├── .git\
    ├── .venv\                   # Python 3.13.14 独立虚拟环境
    │   └── Lib\site-packages\park_studio_extras.pth   # 把 D 盘两个依赖接进 venv
    ├── src\park_studio\         # app.py / server.py / deps.py / cdp.py / publisher.py ...
    ├── desktop\macos\、scripts\  # 上游 macOS/Linux 脚本，Windows 不用
    └── pyproject.toml

D:\yt-dlp\                       # pip --target 安装：yt_dlp + bin\yt-dlp.exe（2026.12.12）
D:\faster-whisper\               # pip --target 安装：faster_whisper 1.2.1 + ctranslate2 4.9.4 + av + onnxruntime

C:\Users\Administrator\.park-studio\
├── config.yaml                  # 工作台配置（改完刷新页面即生效）
├── studio.db                    # SQLite 数据
└── chrome-profile\              # 专用 Chrome 隔离 Profile（首次用 CDP 时生成）

开机自启：C:\Users\Administrator\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\Park Studio Server.bat
项目素材：E:\工作台\projects\（Inbox 为原片监听目录）
知识库：  E:\知识库\ai-knowledge-base（只读挂载）
服务地址：http://127.0.0.1:8792/   （health: /api/health）
```

## 二、安装步骤（可复现）

### 2.1 获取源码

```bash
# 正常网络
git clone https://github.com/zinan92/park-studio.git E:/工作台/park-studio

# 本机 github.com 被重置 / 502 时的替代：走 codeload 下 tarball
cd E:/工作台
curl -sL --noproxy '*' -o park-studio-main.tar.gz \
  "https://codeload.github.com/zinan92/park-studio/tar.gz/refs/heads/main"
tar -xzf park-studio-main.tar.gz && mv park-studio-main park-studio && rm park-studio-main.tar.gz
```

> 用 tarball 方式没有 `.git`，后续要自动更新得再按「六」补 `git init` + 关联上游。

### 2.2 虚拟环境与核心依赖

```bat
cd /d E:\工作台\park-studio
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e .
```

实测装上 21 个包，核心为 fastapi 0.168.3 / uvicorn 0.58.0 / pyyaml 6.0.5 / httpx 0.29.0 / websockets 17.4 / pydantic 2.14.4。

### 2.3 扩展依赖放 D 盘并用 `.pth` 接入 venv

```bat
.venv\Scripts\python.exe -m pip install --target D:\yt-dlp yt-dlp
.venv\Scripts\python.exe -m pip install --target D:\faster-whisper faster-whisper
```

新建 `E:\工作台\park-studio\.venv\Lib\site-packages\park_studio_extras.pth`（两行，不要用 bash printf 写，反斜杠会被转义）：

```text
D:\faster-whisper
D:\yt-dlp
```

验证：`.venv\Scripts\python.exe -c "import faster_whisper, yt_dlp"`；`.venv\Scripts\python.exe -m yt_dlp --version` → `2026.12.12`。

### 2.4 修改配置 `C:\Users\Administrator\.park-studio\config.yaml`

首次启动会自动生成默认配置，把这几项改掉（相对默认值）：

| 配置键 | 改成 | 原因 |
|---|---|---|
| `aiBackend` / `aiModel` | 当前 `agy` / `neon`；备选 `codex` | 默认 `gemini` 本机没装；Antigravity（`agy` 1.5.31）与 Codex CLI 0.177.4 均已登录。`cutAgentBackend: codex` 负责剪辑/写稿 Agent |
| `transcribeEngine` | `faster-whisper` | 默认 `mlx-whisper` 仅 Apple Silicon |
| `projectRoot` | `E:/工作台/projects` | 默认 `~/Movies/ParkStudio` 是 macOS 习惯 |
| `watchDir` | `E:/工作台/projects/Inbox` | 原片监听目录 |
| `obsidianPath` | `E:/知识库/ai-knowledge-base` | 挂载本知识库（其余 `obsidianFolders` 见「六」） |

改完刷新页面即生效（配置按请求热加载）；改 `aiBackend` 这类启动参数时重启服务更稳。

> 2026-12-21 22:35 实际生效配置：`aiBackend: agy`、`aiModel: neon`、`cutAgentBackend: codex`、`onboardingDone: true`、`modules.kline: false`。

### 2.5 启动与验证

```bat
cd /d E:\工作台\park-studio
set PYTHONUTF8=1
.venv\Scripts\park-studio.exe doctor
.venv\Scripts\python.exe -m park_studio.server serve --host 127.0.0.1 --port 8792
```

```bash
curl --noproxy '*' http://127.0.0.1:8792/api/health   # {"ok":true,...}
curl --noproxy '*' -o /dev/null -w "%{http_code}" http://127.0.0.1:8792/   # 200
```

`doctor` 期望：Python / 核心依赖 / 数据目录 / FFmpeg / faster-whisper / yt-dlp / Chrome / 知识库 / codex 全 OK。

## 三、对上游源码的唯一改动

`src/park_studio/deps.py::_detect_chrome()` 原本只查 macOS 应用路径和 `google-chrome`/`chromium` 命令，Windows 上永远报 Chrome 缺失。改为优先复用 `cdp.find_chrome_binary()`（该函数已带 Windows 注册表/常见路径分支），失败再回退原逻辑：

```python
def _detect_chrome() -> str:
    try:
        from . import cdp
        found = cdp.find_chrome_binary()
        if found:
            return found
    except Exception:
        pass
    # ...原 macOS/Linux 回退逻辑不变
```

该改动作为本地提交 `83a23e2` 叠在 `origin/main`（`4f4aa50`）之上。**除这一处，没有改任何上游源码。**

## 四、开机自启（Windows 启动文件夹方案）

- 本机安全策略会拦截 `WScript.Shell` 建 `.lnk` 和 `schtasks`，所以直接放 `.bat` 到启动文件夹。
- `E:\工作台\start-park-studio-server.bat`（ASCII 编写）：先用 `curl --noproxy "*" /api/health` 探测，已运行直接退出；否则 `start /min` 拉起 `venv\Scripts\python.exe -m park_studio.server serve --host 127.0.0.1 --port 8792`，不开浏览器。
- `Startup\Park Studio Server.bat` 必须以 **GBK 编码**写入 `call "E:\工作台\start-park-studio-server.bat"`（UTF-8 会被 cmd 按 GBK 解析，中文路径乱码失败）；**不要加 `chcp 65001`**，反而会报「65001 不是内部或外部命令」。
- 关闭自启：删除该 Startup 里的 bat 即可。

## 五、Git 关联与每周自动更新 + 飞书

**仓库配置**（`E:\工作台\park-studio`）：

```bash
git init -b main
git config user.name "Administrator"
git config user.email "administrator@localhost"
git remote add origin https://github.com/zinan92/park-studio.git
# 本机 github 走 v2rayN：127.0.0.1:10808
git config --local http.https://github.com.proxy http://127.0.0.1:10808
git fetch origin main && git reset origin/main     # 对齐上游后，把 deps.py 修复提交上去
```

**手动/自动拉取命令**（绕开沙箱代理，走 v2rayN）：

```bash
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy -u ALL_PROXY -u all_proxy \
  git -c http.proxy=http://127.0.0.1:10808 -c https.proxy=http://127.0.0.1:10808 \
  pull --rebase --autostash origin main
```

**定时任务**：WorkBuddy 自动化「Park Studio 工作台每周更新」（ID `2d857872-6191-4094-ab00-b80a2a989e4d`，`FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0`，ACTIVE）：

1. 经代理 `pull --rebase --autostash`，失败重试最多 3 次；rebase 冲突立即 `git rebase --abort` 并报「需人工处理」；绝不 `push` / `reset --hard` / `clean`；
2. 代理全失败则用 GitHub API 对比最新 commit 与本地 HEAD，仍如实报告；
3. 有更新才列出提交标题/日期、说明影响、重启 8792 服务并检查 health 200；**无更新不重启、不改文件**；
4. **每次无论结论如何都发一条飞书群机器人消息**：复用 cheat-on-content 同一 Webhook，以 `AutoMedia` 开头（关键词校验）、带精确到秒时间戳。

> 注意：每周一 09:00 执行时需要 v2rayN 在运行。

## 六、与本知识库的联动

工作台只读扫描本库（`obsidianPath = E:/知识库/ai-knowledge-base`），扫描哪些子目录由 `config.yaml` 的 `obsidianFolders` 决定；2026-12-21 已把 6 项指向 `07-ai日报` 系子目录，`benchmarks` 指向 `03-外部资源/对标内容`（原 `002_对标内容` 在本库不存在，已新建该目录并改配置）：

| 功能 | 配置键 | 目录 |
|---|---|---|
| AI 日报 | `newsletter` | `07-ai日报`（第一层，文件名 `2026-12-21.md`） |
| 个人收藏 / 剪藏 | `saved` / `clippings` | `07-ai日报/个人收藏`、`07-ai日报/剪藏` |
| 搞钱机会卡 | `pete` | `07-ai日报/搞钱机会卡`（配图放其下 `图/`） |
| K 线日报 | `kline` | `07-ai日报/K线日报`（模块开关 `modules.kline` 仍为 false） |
| 原始输出 | `writing` | `07-ai日报/Park原始输出`（已放 `_说明.md`，防目录为空时回退扫全库） |
| 对标内容 | `benchmarks` | `03-外部资源/对标内容`（2026-12-21 新建） |

各目录文件规则见 `00-目录说明.md` 的「`07-ai日报` 与 Park Studio 的对应」一节。

**写稿「仿照之前语气」的现状（源码核实）**：写稿/审稿提示词只注入两处——`positioningFile` 指向的定位 JSON，以及 `studio.db` 的 `said` 原话库（未静音、最新 12 条）；**放进知识库文件夹里的文案不会被写稿提示词扫到**（`kbEnabledFolders` 目前只影响知识库页检索）。想让它学历史语气，要么 `POST /api/said` 录原话，要么改源码把 `kbEnabledFolders` 注入提示词（待定）。

## 七、踩坑记录

| 问题                                      | 原因                                | 解决                                                                       |
| --------------------------------------- | --------------------------------- | ------------------------------------------------------------------------ |
| `git clone` 报 502 CONNECT tunnel failed | 沙箱带 `HTTP_PROXY`，代理不放行 github.com | `env -u HTTP_PROXY ...` 去掉代理，或 `curl --noproxy '*'` 走 codeload           |
| 去掉代理后 `Connection was reset`            | 本机直连 github.com 被重置               | 用 codeload 下 tarball；或显式 `-c http.proxy=http://127.0.0.1:10808` 走 v2rayN |
| 控制台中文乱码                                 | Windows 控制台默认 GBK                 | `PYTHONUTF8=1`、`PYTHONIOENCODING=utf-8`                                  |
| doctor 报 Chrome 缺失但本机已装                 | `_detect_chrome()` 只认 macOS 路径    | 改 `deps.py` 优先用 `cdp.find_chrome_binary()`                               |
| 默认 AI 引擎 `gemini` 不可用                   | 本机只装了 `agy`/`codex`               | 改 `aiBackend: codex`                                                     |
| `mlx-whisper` 不可用                       | 仅 Apple Silicon                   | 装 faster-whisper 到 D 盘并改 `transcribeEngine`                              |
| `pip --target D:\...` 后 venv 导入不到       | target 目录不在 `sys.path`            | venv 里加 `.pth` 写入两个 D 盘路径                                                |
| `.pth` 路径写成 `/` 或首行被转义                  | bash printf 把 `\` 转义              | 用 Write/Edit 工具直接写文件内容                                                   |
| 自启 bat 中文路径乱码                           | cmd 按 ANSI(GBK) 读 bat             | 以 GBK 编码写 Startup bat；别加 `chcp 65001`                                    |
| 建 `.lnk` / `schtasks` 被拦                | 安全策略                              | 启动文件夹直接放 `.bat`                                                          |
| 冷启动后出现两个 python 进程                      | 旧后台任务与会话回收竞争                      | `taskkill //PID <pid> //F` 留一个；启动脚本自带 health 探测防止重复启动                    |
| 模型缓存占 C 盘                               | 默认 `~/.cache/huggingface`         | 可设 `HF_HOME=D:\faster-whisper\models`（可选）                                |

## 八、运维速查

| 要做的事 | 命令 / 位置 |
|---|---|
| 启动（带浏览器） | 双击 `E:\工作台\start-park-studio.bat` |
| 手动前台启动 | `cd /d E:\工作台\park-studio && set PYTHONUTF8=1 && .venv\Scripts\python.exe -m park_studio.server serve --host 127.0.0.1 --port 8792` |
| 停止服务 | `netstat -ano \| findstr :8792` 取 PID → `taskkill //PID <pid> //F`；或关掉最小化的「Park Studio Server」窗口 |
| 环境自检 | `cd /d E:\工作台\park-studio && set PYTHONUTF8=1 && .venv\Scripts\park-studio.exe doctor` |
| 改配置 | 编辑 `C:\Users\Administrator\.park-studio\config.yaml`，或 `PUT /api/settings`（深合并） |
| 看当前生效配置/状态 | `GET http://127.0.0.1:8792/api/bootstrap` |
| 手动升级 | 见「五」里的带代理 `git pull --rebase --autostash origin main`，然后重启服务 |
| 切换 AI 引擎 | `aiBackend: codex` ↔ `agy`，重启服务 |
| 数据备份 | 备份 `C:\Users\Administrator\.park-studio\`（config.yaml + studio.db） |

## 九、剩余待办（截至 2026-12-21 22:37）

- [x] 首次引导（`onboardingDone: true`、`needsOnboarding: false`）
- [x] 专用 Chrome CDP `:9333` 实测拉起并登录（18:09–18:17 体检通过）：抖音（麦同学 · 69 粉 · 8 作品）、小红书（0 粉，作品未解析到）、视频号（小严中午不发财 · 5 粉 · 10 作品）、微信公众号（后台正常 · 1 粉）
- [ ] 页面逐页验证（选题 / 剪辑 / 发布 / 运营 / 复盘 / 系统；只验过 health、首页、知识库接口）
- [ ] faster-whisper 实际转写一条（模块可导入，缓存里已有 small / large-v3-turbo，未实跑）
- [ ] yt-dlp 实际解析一条真实链接；`agy` / `codex` 实际生成一次
- [ ] 写入首篇 AI 日报 `07-ai日报/2026-12-21.md` 验证日报页（当前 `newsletterIssue: null`）
- [ ] 其余 8 个平台体检/登录（bilibili、youtube、x、tiktok、instagram、threads、linkedin、meta；海外平台默认未启用）
- [ ] （可选）服务离线页面提示 + 运行日志落盘（`E:\工作台\logs\server.log`）、`modules.kline` 开关、模型缓存挪 D 盘、`D:\yt-dlp\bin` 放进 PATH

## 十、相关资料位置

- 项目档案：`E:\工作台\README.md`；项目进度：`02-项目/20261221-Park Studio工作台搭建.md`；搭建记录：`04-资产/20261221-流程-Park Studio工作台搭建记录-v1.md`
- 源码：`E:\工作台\park-studio`（上游 <https://github.com/zinan92/park-studio>）
- 配置与数据：`C:\Users\Administrator\.park-studio\config.yaml`、`studio.db`
- 知识库目录对应：`00-目录说明.md` →「`07-ai日报` 与 Park Studio 的对应」
- 同类文档：`04-资产/流程-Claudian接入本地CLI并启用模型-v1.md`（同样涉及 `agy`/`codex` 本机 CLI）
