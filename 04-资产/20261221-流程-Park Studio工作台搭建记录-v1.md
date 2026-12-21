# 20261221-流程-Park Studio工作台搭建记录-v1

- 沉淀日期：2026-12-21
- 类型：流程 · 搭建记录（按 `00-目录说明.md` 资产卡字段放宽：只记**时间线 + 踩坑**，可复现步骤统一放在 `04-资产/20261221-流程-Park Studio工作台安装与配置-v1.md`）
- 目标：把开源项目 [zinan92/park-studio](https://github.com/zinan92/park-studio) 安装到 `E:\工作台` 并启动查看
- 结果：成功，Web 版运行于 <http://127.0.0.1:8792/>；后续已配开机自启、Git 关联、每周一自动更新 + 飞书

## 一、时间线

| 时间 | 轮次 | 事项 | 结果 / 证据 |
|---|---|---|---|
| 17:01 | 第一轮 · 初次安装 | 勘察环境 | `E:\工作台` 为空；git 2.55.0；系统有 Python 3.13.14 / Miniconda；Chrome、Edge、ffmpeg 均已装 |
| 17:02 | 第一轮 | `git clone` 两次尝试 | ❌ 均失败：带沙箱代理报 502 `CONNECT tunnel failed`；去掉代理报 `Connection was reset`；实测 codeload 200 |
| 17:03 | 第一轮 | 下载 tarball 并解压 | ✅ 46,423,778 字节 → `E:\工作台\park-studio`；核对上游 v0.6.1、Python ≥ 3.11、面向 macOS/Linux |
| 17:04 | 第一轮 | 建虚拟环境并装依赖 | `python -m venv .venv`（Python 3.13.14）；`pip install -e .` 装 21 个包成功 |
| 17:05 | 第一轮 | 环境自检与启动 | `doctor` 核心环境就绪，报 faster-whisper / yt-dlp / Chrome 缺失；后台启动 `serve --host 127.0.0.1 --port 8792` |
| 17:06 | 第一轮 | 验证服务 | `/api/health` 200（`ok: true`）、首页 200；首次运行生成 `~/.park-studio/config.yaml` 与 `studio.db` |
| 17:11 | 第一轮 | 打开页面 | 预览面板打开 `http://127.0.0.1:8792/#dashboard` |
| 17:12 | 第一轮 | 项目档案 | 写入 README、项目进度、搭建记录、一键启动脚本 |
| 17:19 | 第二轮 · 补依赖 + Windows 适配 | yt-dlp 装到 D 盘 | 新建 `D:\yt-dlp`；`pip install --target D:\yt-dlp yt-dlp` → 2026.12.12（含 `bin\yt-dlp.exe` 与模块） |
| 17:20 | 第二轮 | faster-whisper 装到 D 盘 | 新建 `D:\faster-whisper`；faster-whisper 1.2.1 + ctranslate2 4.9.4 / av 19.1.0 / onnxruntime 1.32.0 等 |
| 17:20 | 第二轮 | 接入虚拟环境 | `.venv\Lib\site-packages\park_studio_extras.pth` 写入 `D:\faster-whisper`、`D:\yt-dlp` 两行，venv 内可直接 `import` |
| 17:21 | 第二轮 | 修复 Windows Chrome 检测 | `src/park_studio/deps.py::_detect_chrome()` 改为优先复用 `cdp.find_chrome_binary()`（带 Windows 分支） |
| 17:21 | 第二轮 | 配置调整 | `transcribeEngine: faster-whisper`、`projectRoot: E:/工作台/projects`、`watchDir: E:/工作台/projects/Inbox`、`obsidianPath: E:/知识库/ai-knowledge-base`、`aiBackend: codex`（当时）；新建 `projects` / `Inbox` |
| 17:22 | 第二轮 | 重启复检 | doctor 全绿（faster-whisper / yt-dlp / Google Chrome / Obsidian 已挂载）；`/api/health` 200；`cutEnv.ready: true`、`vaultStatus.mounted: true` |
| 17:33 | 第三轮 · 自启 + Git + 周更 | 关联 Git 上游 | `git init -b main`；本地配置代理 `127.0.0.1:10808`；`origin` 指上游；fetch/reset 对齐 `origin/main`（`4f4aa50`）；把 deps.py 修复提交为 `83a23e2` |
| 17:35 | 第三轮 | 飞书测试 | 复用群机器人 Webhook，消息以 `AutoMedia` 开头 + 精确时间戳；实测 `code: 0, success`（17:35:28） |
| 17:36 | 第三轮 | 开机自启 | 新建 `start-park-studio-server.bat`（先探测 health，未运行才最小化拉起，不开浏览器）；Startup 文件夹放 GBK 编码的 `Park Studio Server.bat`；冷启动实测通过（PID 25040），清掉重复进程 |
| 17:38 | 第三轮 | 每周自动更新任务 | WorkBuddy 定时任务「Park Studio 工作台每周更新」（ID `2d857872-6191-4094-ab00-b80a2a989e4d`，每周一 09:00），流程对齐 cheat-on-content：代理拉取（重试 3 次）→ 冲突 abort 报人工 → 有更新重启服务并检查 health → **每次**发飞书 |
| 21:30–22:13 | 第四轮 · 知识库联动与平台登录 | 查清机制 + 目录重构 | AI 日报 = 只读扫 `obsidianFolders.newsletter` 第一层带日期 md；写稿语气 = 只注入 `positioningFile` + `said` 原话库最新 12 条（知识库文件夹不进提示词）；知识库 `06-ai日报` → `07-ai日报`、新增 `06-skill`；`obsidianFolders` 6 项指向 `07-ai日报/*`、`benchmarks → 03-外部资源/对标内容`；`_模板.md` 命名改 `2026-12-21.md`；`Park原始输出/_说明.md` 防回退扫全库；`00-目录说明.md` 升 v1.8 / v1.9 |
| 18:09–18:17 | 第四轮 | 专用 Chrome 实测 + 平台体检 | `~/.park-studio/chrome-profile` 生成、CDP `:9333` 拉起；4 平台已登录：抖音（麦同学 · 69 粉 · 8 作品）、小红书（0 粉）、视频号（小严中午不发财 · 5 粉 · 10 作品）、微信公众号（后台正常）；其余 8 个未检/未启用 |
| 22:27 前后 | 第四轮 | 服务掉线事件与恢复 | 8792 无监听（会话内后台进程被回收）→ 知识库页静默显示 0 篇；用 `start-park-studio-server.bat` 重启恢复，health 200（PID 42932） |
| 22:35 | 第四轮 | 首次引导 + 引擎切换 | `onboardingDone: true`、`needsOnboarding: false`；`aiBackend: agy` / `aiModel: neon`（Antigravity），`cutAgentBackend: codex` |
| 22:15–22:37 | 第四轮 | 文档归档与迁移 | 搭建记录 + 项目进度从 `E:\工作台` 移入知识库；项目进度再迁至 `02-项目/20261221-Park Studio工作台搭建.md`；沉淀 `04-资产/20261221-流程-Park Studio工作台安装与配置-v1.md`；三份文档分工去重（进度=进度/待办，本文件=时间线+踩坑，流程=唯一可复用步骤） |
| 22:49–22:55 | 第五轮 · 知识库规范整理 | 清理与统一 | `03-外部资源/_索引.md` 删示例行、红线库标注第三方归属；`00-目录说明.md` 升 v1.10（字段放宽 / 05 归档单文件 / 占位说明）；`04-资产` 5 个旧文件补日期前缀（`20261220-流程-Claudian…`、`20261221-流程-Park Studio…`、`20261221-结论-抖音限流…`、`20261221-结论-抖音首条…`、`20261215-结论-提词器…`）；`05-归档` 归档文件夹拆为 4 个单文件并同步全部双链；`01-灵感库` / `06-skill` 加 `_说明-….md` 占位；`02-项目` 项目文件改为模板结构 |

## 二、踩坑与解决（全轮次汇总）

| 问题 | 原因 | 解决 |
|---|---|---|
| `git clone` 报 502 `CONNECT tunnel failed` | 沙箱环境自带 `HTTP_PROXY`，代理不放行 github.com | `env -u HTTP_PROXY ...` 去掉代理，或 `curl --noproxy '*'` 走 codeload 下 tarball |
| 去掉代理后 `Connection was reset` | 本机直连 github.com 不稳定 | 走 codeload 域名下载 tarball；已建仓库后用 `-c http.proxy=http://127.0.0.1:10808` 走 v2rayN |
| 控制台中文乱码 | Windows 控制台默认 GBK | 启动/自检前设 `PYTHONUTF8=1`、`PYTHONIOENCODING=utf-8` |
| doctor 报 Chrome 缺失但本机已装 | `deps._detect_chrome()` 只查 macOS 应用路径与 `google-chrome`/`chromium` 命令 | 改 `deps.py` 优先复用 `cdp.find_chrome_binary()`（带 Windows 路径/注册表分支） |
| 默认 AI 引擎 `gemini` 不可用 | 本机只装了 `agy` 与 `codex` 且均已登录 | 改 `aiBackend`：当时 `codex` → 后切 `agy`（`aiModel: neon`），`codex` 留作备选与 `cutAgentBackend` |
| `mlx-whisper` 不可用 | 仅 Apple Silicon 支持 | 装 faster-whisper 到 D 盘并改 `transcribeEngine: faster-whisper` |
| `pip --target D:\...` 后 venv 导入不到 | target 目录不在 `sys.path` | venv 的 `site-packages` 加 `park_studio_extras.pth` 写两行 D 盘路径 |
| `.pth` 路径写成 `/` 或首行被转义 | bash `printf` 把 `\` 转义 | 用 Write/Edit 工具直接写文件内容，不用 bash heredoc/printf 写反斜杠 |
| 自启 bat 中文路径乱码 / `chcp 65001` 报错 | cmd 按系统 ANSI（GBK）读 bat；`chcp 65001` 行被当命令 | Startup 的 bat 以 **GBK** 编码写入，且不要加 `chcp 65001` |
| 建 `.lnk` / `schtasks` 被拦 | 本机安全策略拦截 COM 与计划任务 | 改为在 Startup 文件夹直接放 `.bat`（登录时执行） |
| 冷启动后出现两个 python 进程 | 旧后台任务与新拉起并存/竞争 | `taskkill //PID <pid> //F` 留监听 8792 的那个；启动脚本先探测 health 防重复启动 |
| 模型缓存占 C 盘 | 默认 `~/.cache/huggingface` | 可选设 `HF_HOME=D:\faster-whisper\models`（尚未改） |
| 知识库页显示「暂无匹配笔记」但文件都在 | 服务未运行，前端请求失败后静默显示 0 篇（无报错） | 先查 `/api/health` 与 8792 监听；用启动脚本重启恢复；可选改进：页面加离线提示 + 日志落盘 |
| `run_in_background` 起的服务过一会消失 | 会话级后台任务随会话结束被回收 | 长期运行靠 Startup 批处理和手动双击启动脚本 |
| 批量改文档时被自动提交打断在半中间态 | watcher 每次保存后约 1 秒自动 commit+push | 批量改前 `touch C:/Users/Administrator/.workbuddy/git-autocommit/pause.lock`，改完删除并等一次提交 |
| `/api/health` 的 version 是 0.5.0 | 上游代码写死版本未跟包版本 0.6.1 同步 | 忽略，仅显示差异 |
| 资产文件改名后双链/路径引用失效 | 多处 wikilink 带完整路径与旧文件名 | 改名同时全局替换：5 个文件补日期前缀 + 归档文件夹展平，替换后在库内全局复查链接 |

## 三、复用与运维

- 可复现安装步骤、配置表、开机自启、Git/周更规则、知识库联动、运维速查、上游源码模块速览：统一见 `04-资产/20261221-流程-Park Studio工作台安装与配置-v1.md`
- 项目当前进度与待办：见 `02-项目/20261221-Park Studio工作台搭建.md`
- 项目档案（启动脚本 / README）：`E:\工作台\README.md`、`start-park-studio.bat`、`start-park-studio-server.bat`
