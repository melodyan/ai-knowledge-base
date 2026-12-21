# 20261221-Park Studio工作台搭建

- 立项日：2026-12-21
- 截止日：长期运行（无固定截止）
- 来源灵感：无（用户直接下达安装任务）
- 要解决的问题（一句话）：把开源项目 [Park Studio](https://github.com/zinan92/park-studio) 装到本机 Windows 上长期可用（开机自启 + 每周自动更新）
- 引用资产：`04-资产/流程-Park Studio工作台安装与配置-v1.md`、`04-资产/20261221-流程-Park Studio工作台搭建记录-v1.md`
- 更新时间：2026-12-21 22:37
- 总体状态：**✅ 已安装、已启动、Web 版可用；已配开机自启 + Git 关联 + 每周一自动更新（飞书通知）；首次引导完成、4 个平台已登录**
- 访问地址：<http://127.0.0.1:8792/>（health 200，当前监听 PID 42932）

## 一、已完成

| #   | 事项                         | 结果 / 证据                                                                                                                                                 | 完成时间        |
| --- | -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- |
| 1   | 源码获取                       | `zinan92/park-studio` main 分支 tarball（44 MB）解压到 `E:\工作台\park-studio`                                                                                    | 12-21 17:03 |
| 2   | 代码核对                       | `pyproject.toml`：v0.6.1，要求 Python ≥ 3.11，5 个核心依赖                                                                                                        | 17:03       |
| 3   | 独立虚拟环境                     | `E:\工作台\park-studio\.venv`，Python 3.13.14，未装任何系统级软件                                                                                                     | 17:04       |
| 4   | 安装核心依赖                     | `pip install -e .` 成功，fastapi / uvicorn / pyyaml / httpx / websockets / pydantic 等 21 个包                                                                | 17:04       |
| 5   | 启动服务                       | `serve --host 127.0.0.1 --port 8792`，8 项自检通过                                                                                                            | 17:05       |
| 6   | 首次初始化                      | 自动生成 `C:\Users\Administrator\.park-studio\config.yaml` 与 `studio.db`                                                                                    | 17:06       |
| 7   | 项目档案                       | README + 一键启动脚本（搭建记录、项目进度后移入知识库）                                                                                                                        | 17:12       |
| 8   | **yt-dlp 安装到 D 盘**         | `D:\yt-dlp`，yt-dlp 2026.12.12（`bin\yt-dlp.exe` + `yt_dlp` 模块）                                                                                           | 17:19       |
| 9   | **faster-whisper 安装到 D 盘** | `D:\faster-whisper`，faster-whisper 1.2.1 + ctranslate2 4.9.4 / av 19.1.0 / onnxruntime 1.32.0                                                           | 17:20       |
| 10  | 接入虚拟环境                     | `.venv\Lib\site-packages\park_studio_extras.pth` 写两行 `D:\faster-whisper`、`D:\yt-dlp`，venv 内可直接 `import`                                                 | 17:20       |
| 11  | **修复 Windows 下 Chrome 识别** | `src/park_studio/deps.py::_detect_chrome()` 改为优先复用 `cdp.find_chrome_binary()`；doctor 已识别 `C:\Program Files\Google\Chrome\Application\chrome.exe`        | 17:21       |
| 12  | 配置调整                       | `transcribeEngine: faster-whisper`、`projectRoot: E:/工作台/projects`、`watchDir: E:/工作台/projects/Inbox`、`obsidianPath: E:/知识库/ai-knowledge-base`            | 17:21       |
| 13  | 目录与知识库                     | 新建 `E:\工作台\projects`、`Inbox`；知识库挂载成功（`mounted: true`）                                                                                                   | 17:21       |
| 14  | 重启验证                       | `/api/health` 200；`cutEnv`: `transcribe: faster_whisper`、`ready: true`、`fixes: []`                                                                      | 17:22       |
| 15  | **关联 Git 上游**              | `origin = https://github.com/zinan92/park-studio.git`，分支 `main`；上游 `4f4aa50` + 本地 Windows 修复提交 `83a23e2`；仓库配置代理 `127.0.0.1:10808`                       | 17:33       |
| 16  | **开机自启**                   | 启动文件夹放 `Park Studio Server.bat`（GBK 编码）→ 调 `E:\工作台\start-park-studio-server.bat`（先探测 health，未运行才最小化拉起，不开浏览器）                                            | 17:36       |
| 17  | **每周自动更新任务**               | WorkBuddy 定时任务「Park Studio 工作台每周更新」（ID `2d857872-6191-4094-ab00-b80a2a989e4d`），每周一 09:00，下次 2026-12-28 09:00                                            | 17:38       |
| 18  | **飞书通道**                   | 复用 cheat-on-content 同一群机器人 Webhook，实测发送返回 `code: 0, success`（17:35:28）                                                                                  | 17:35       |
| 19  | 重复进程清理                     | 冷启动测试时清掉多余 python 进程，保留一个服务进程                                                                                                                           | 17:36       |
| 20  | **AI 引擎切换**                | `aiBackend: agy`、`aiModel: neon`（Antigravity）；`cutAgentBackend: codex`（写稿/剪辑 Agent 用 codex）；health 确认 `active_ai: {backend: "agy", model: "neon"}`      | 22:35 核查    |
| 21  | **首次引导完成**                 | `onboardingDone: true`、`needsOnboarding: false`                                                                                                         | 22:35 核查    |
| 22  | **知识库目录重构并对接**             | `06-ai日报` → `07-ai日报`（新增 `06-skill`）；`obsidianFolders` 全部改指 `07-ai日报/*`（见「三」）；`benchmarks` → `03-外部资源/对标内容`；`00-目录说明.md` 升 v1.9                         | 21:36–22:13 |
| 23  | 规则与模板                      | `_模板.md` 日报命名改为 `2026-12-21.md`；`00-目录说明.md` 新增「07-ai日报 与 Park Studio 的对应」表；`Park原始输出/_说明.md` 防空目录回退扫全库                                                 | 21:36–22:13 |
| 24  | **专用 Chrome 实测（4 平台已登录）**  | `~/.park-studio/chrome-profile` 已生成；18:09–18:17 平台体检：抖音（麦同学 · 69 粉 · 8 作品）、小红书（0 粉，作品未解析到）、视频号（小严中午不发财 · 5 粉 · 10 作品）、微信公众号（后台正常 · 1 粉）；其余 8 个平台未检查/未启用 | 18:09–18:17 |
| 25  | 服务掉线事件与恢复                  | 发现 8792 无监听（会话内后台任务会话结束被回收），页面只显示「0 篇」无报错；用 `start-park-studio-server.bat` 重启恢复，health 200（PID 42932）                                                   | 22:27 前后    |
| 26  | **文档归档与迁移**                | 搭建记录、项目进度从 `E:\工作台` 移入知识库（原 `04-资产`，v1.9 命名）；项目进度现迁至本文件（`02-项目`）；安装/配置/踩坑沉淀为 `04-资产/流程-Park Studio工作台安装与配置-v1.md`                                       | 22:15–22:37 |

## 二、环境体检（doctor 快照 + 当前实测）

| 检查项 | 状态 | 说明 |
|---|---|---|
| Python 3.13.14（.venv） | OK | 满足 ≥ 3.11 |
| 核心 Python 依赖 | OK | fastapi / uvicorn / pyyaml / httpx / websockets 均就绪 |
| 本地数据目录 + SQLite | OK | `C:\Users\Administrator\.park-studio\studio.db` |
| FFmpeg（必需） | OK | `D:\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.EXE` |
| faster-whisper（必需） | OK | `D:\faster-whisper`，经 `.pth` 接入 |
| yt-dlp（必需） | OK | `D:\yt-dlp`，经 `.pth` 接入 |
| Node.js（可选） | OK | `C:\Users\Administrator\.workbuddy\binaries\node\versions\22.23.4-6\node.EXE` |
| Google Chrome（必需） | OK | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| 专用 Chrome CDP `:9333` | OK（按需拉起） | Profile 已生成并完成 4 平台登录；当前空闲 `online: false` |
| Obsidian 库（可选） | OK | `E:\知识库\ai-knowledge-base`，`mounted: true` |
| AI 引擎 `agy` | OK ★当前默认 | Antigravity CLI 1.5.31 |
| AI 引擎 `codex` | OK | Codex CLI 0.177.4，`~/.codex/auth.json` 已存在 |
| AI 引擎 `gemini` / `claude` | MISS | 未安装，不使用 |
| 平台登录态 | 4 OK / 8 未检 | 抖音、小红书、视频号、公众号已登录；bilibili、youtube、x、tiktok、instagram、threads、linkedin、meta 未检查/未启用 |

## 三、当前配置要点（`~/.park-studio/config.yaml`）

| 配置 | 当前值 | 说明 |
|---|---|---|
| `aiBackend` / `aiModel` | `agy` / `neon` | Antigravity（当前默认）；可切回 `codex` |
| `cutAgentBackend` | `codex` | 剪辑 Agent 走 codex |
| `transcribeEngine` | `faster-whisper` | 已装到 D 盘并接入 venv |
| `projectRoot` | `E:/工作台/projects` | 新建目录 |
| `watchDir` | `E:/工作台/projects/Inbox` | 原片监听目录 |
| `obsidianPath` | `E:/知识库/ai-knowledge-base` | 已挂载 |
| `obsidianFolders` | `newsletter: 07-ai日报`、`saved: 07-ai日报/个人收藏`、`clippings: 07-ai日报/剪藏`、`pete: 07-ai日报/搞钱机会卡`、`kline: 07-ai日报/K线日报`、`writing: 07-ai日报/Park原始输出`、`benchmarks: 03-外部资源/对标内容` | 规则见 `00-目录说明.md` v1.9 |
| `newsletterItemsPath` | 空 | AI 日报「原文」管道目录（可选，需绝对路径，按 `26-12-21` 子目录放带 `url:` frontmatter 的 md），不是日报目录 |
| `onboardingDone` | `true` | 首次引导已完成 |
| `modules.kline` | `false` | K 线日报模块开关仍关闭（要用需改 `true`） |
| `kbEnabledFolders` | `[]` | 当前不参与写稿/审稿提示词（只影响知识库页检索范围） |
| `chromePort` / `chromeProfile` | `9333` / `~/.park-studio/chrome-profile` | 已实测登录平台 |
| `platformTransportMode` | `cli_first` | 官方 CLI 优先，未就绪回退 CDP |

## 四、D 盘新增目录与虚拟环境接入

| 目录 | 内容 | 版本 |
|---|---|---|
| `D:\yt-dlp` | `bin\yt-dlp.exe`、`yt_dlp` 模块、dist-info | yt-dlp 2026.12.12 |
| `D:\faster-whisper` | `faster_whisper` 模块、ctranslate2、av、onnxruntime、tokenizers、huggingface_hub 等 | faster-whisper 1.2.1 |

接入方式：`E:\工作台\park-studio\.venv\Lib\site-packages\park_studio_extras.pth`，两行：

```text
D:\faster-whisper
D:\yt-dlp
```

> 模型缓存目前仍在 `C:\Users\Administrator\.cache\huggingface`（已有 `faster-whisper-small`、`faster-whisper-large-v3-turbo`）；想挪 D 盘可设 `HF_HOME=D:\faster-whisper\models`。

## 五、进行中 / 待验证

- [ ] 页面各功能页（选题、剪辑、发布、运营、复盘、系统）逐一打开确认无报错（目前只验证了 health、首页、知识库接口）
- [ ] faster-whisper 实际转写一条（模块可导入，模型缓存已有，未实跑）
- [ ] yt-dlp 实际解析一条真实链接
- [ ] `agy` / `codex` 实际生成一次内容
- [ ] 写入首篇 AI 日报 `07-ai日报/2026-12-21.md` 验证日报页（当前 `newsletterIssue: null`，日报页为空）
- [ ] 其余 8 个平台体检 / 按需登录（海外平台默认未启用）
- [ ] 服务掉线提示与日志落盘（可选：页面加离线提示、启动脚本日志写 `E:\工作台\logs\server.log`）
- [ ] 数据持久化验证（重启后 `studio.db` 数据仍在，已多轮重启存活）

## 六、待办清单

### P1（装上就能用必需）— 已全部完成 ✅
- ~~补装 faster-whisper / yt-dlp~~ ✅
- ~~切换 AI 引擎~~ ✅
- ~~修正 Windows 路径~~ ✅
- ~~修复 Chrome 检测~~ ✅
- ~~挂载 Obsidian 库~~ ✅

### P2（体验与常驻）
- ~~配置开机自启~~ ✅
- ~~git 关联与每周自动更新 + 飞书~~ ✅
- ~~完成首次引导~~ ✅
- ~~4 个中文平台登录~~ ✅
- [ ] 页面逐页验证
- [ ] 三条链路实跑：转写 / 链接解析 / AI 生成
- [ ] AI 日报首篇文件验证
- [ ] 其余平台按需登录
- [ ] （可选）服务离线页面提示 + 运行日志落盘
- [ ] （可选）whisper 模型缓存挪 D 盘 `HF_HOME=D:\faster-whisper\models`
- [ ] （可选）`D:\yt-dlp\bin` 加入 PATH；`modules.kline` 按需开启
- [ ] 注意：每周一 09:00 自动更新任务执行时需 v2rayN（`127.0.0.1:10808`）在线；代理不通会回退直连 / GitHub API 检测并报「需人工处理」

### 已知平台差异（上游为 macOS / Linux 设计）
- `scripts/build-macos-app.sh`、`desktop/macos/`、launchd 开机自启、`mlx-whisper`、`osascript` 通知：Windows 不可用
- 上游 `install.sh` 为 bash 脚本，Windows 下用本项目的 `.venv` + 启动 bat

## 七、关键位置速查

| 项 | 路径 |
|---|---|
| 本文件（项目进度） | `E:\知识库\ai-knowledge-base\02-项目\20261221-Park Studio工作台搭建.md` |
| 搭建记录 | `E:\知识库\ai-knowledge-base\04-资产\20261221-流程-Park Studio工作台搭建记录-v1.md` |
| 安装与配置流程 | `E:\知识库\ai-knowledge-base\04-资产\流程-Park Studio工作台安装与配置-v1.md` |
| 项目 README | `E:\工作台\README.md` |
| 源码 | `E:\工作台\park-studio`（git 仓库，origin=上游，本地提交 `83a23e2`） |
| 虚拟环境 | `E:\工作台\park-studio\.venv` |
| 数据 / 配置 | `C:\Users\Administrator\.park-studio\`（`config.yaml`、`studio.db`、`chrome-profile`） |
| 一键启动（开浏览器） | `E:\工作台\start-park-studio.bat` |
| 后台启动（自启用） | `E:\工作台\start-park-studio-server.bat` |
| 开机自启入口 | 启动文件夹 `Park Studio Server.bat` → 调用上面的 server bat |
| 每周更新任务 | WorkBuddy 定时任务「Park Studio 工作台每周更新」（每周一 09:00，飞书通知） |
| yt-dlp / faster-whisper | `D:\yt-dlp`、`D:\faster-whisper` |
| 视频工程目录 | `E:\工作台\projects`（原片放 `Inbox`） |
| 知识库 | `E:\知识库\ai-knowledge-base` |
| 服务地址 / 健康接口 | <http://127.0.0.1:8792/> ／ <http://127.0.0.1:8792/api/health> |

## 八、关键结论（源码核实，2026-12-21）

- **AI 日报怎么来的**：不是工作台生成或联网抓取，而是只读扫描 `obsidianFolders.newsletter`（当前 `07-ai日报`）**第一层**的带日期 `.md`（`2026-12-21.md` / `26-12-21.md` / 带后缀）；「钱 + 流量/增长」高亮由正则从标题摘要自动提取；没有符合文件时 `newsletterIssue: null`。
- **写稿「仿照之前语气」**：提示词只注入两处——`positioningFile` 指向的定位 JSON（当前为空）+ `studio.db` 的 `said` 原话库（未静音、最新 12 条；当前仅 4 条初始种子）。**放进知识库文件夹的文案不会被写稿提示词扫到**，`kbEnabledFolders` 目前只影响知识库页检索。
- **`newsletterItemsPath`**：是可选「日报原文/深读」目录，需绝对路径，下面按 `26-12-21` 子目录放带 `url:` frontmatter 的 md；设成相对路径不能让 AI 日报生效。
