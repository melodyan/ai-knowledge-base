# 20261221-Park Studio工作台搭建

- 立项日：2026-12-21
- 截止日：长期运行（无固定截止）
- 来源灵感：无（用户直接下达安装任务）
- 要解决的问题（一句话）：把开源项目 [Park Studio](https://github.com/zinan92/park-studio) 装到本机 Windows 上长期可用（开机自启 + 每周自动更新）
- 引用资产：`04-资产/20261221-流程-Park Studio工作台安装与配置-v1.md`（安装/配置/运维的唯一流程）；`04-资产/20261221-流程-Park Studio工作台搭建记录-v1.md`（时间线 + 踩坑）
- 引用外部资源：`03-外部资源/_索引.md` 已登记 park-studio 0.6.1 源码（MIT，`E:\工作台\park-studio`）
- 状态：运行中（✅ 已装可用、P1 清零；剩余为验证类待办）
- 访问地址：<http://127.0.0.1:8792/>

## 一、一句话方案

用独立 `.venv`（Python 3.13.14）跑上游 `park-studio` 0.6.1；yt-dlp / faster-whisper 装到 D 盘并经 `.pth` 接入；只改 1 处源码修复 Windows Chrome 检测；配置对齐本机项目目录与知识库；开机自启走 Startup 批处理，Git 关联上游并挂 WorkBuddy 每周一定时更新 + 飞书通知。

## 二、验收标准（达到即算解决，达不到也算有结论）

**M1 · 装起来可用（✅ 2026-12-21 17:22）**
- [x] `park-studio doctor` 必需项全绿（Python、核心依赖、数据目录、FFmpeg、faster-whisper、yt-dlp、Chrome、知识库）
- [x] `http://127.0.0.1:8792/` 首页与 `/api/health` 返回 200
- [x] 配置指向 `E:\工作台\projects`（Inbox 监听）与知识库 `E:\知识库\ai-knowledge-base`

**M2 · 常驻 + 自动升级（✅ 2026-12-21 17:38）**
- [x] 登录 Windows 自动拉起服务（Startup 批处理探测 health 后最小化启动，不开浏览器）
- [x] 仓库关联上游 `zinan92/park-studio`（`origin/main`），本地修复提交 `83a23e2`
- [x] WorkBuddy 定时任务「Park Studio 工作台每周更新」周一 09:00 拉取更新，有更新重启服务并推飞书（测试消息已发通 `code: 0`）

**M3 · 实际用起来（进行中）**
- [x] 首次引导完成（`onboardingDone: true`）
- [x] 专用 Chrome CDP `:9333` 拉起并登录 4 个中文平台（抖音 / 小红书 / 视频号 / 微信公众号）
- [ ] 页面逐页验证（选题 / 剪辑 / 发布 / 运营 / 复盘 / 系统）
- [ ] 三条链路实跑：yt-dlp 解析真实链接、faster-whisper 转写一条、`agy` / `codex` 实际生成一次
- [ ] AI 日报首篇文件 `07-ai日报/2026-12-21.md` 验证（当前 `newsletterIssue: null`）
- [ ] 其余 8 个平台按需体检 / 登录（海外平台默认未启用）

## 三、明确不做

- 不改上游源码（唯一例外：`deps.py` 的 Windows Chrome 检测修复，见流程文档第三节）
- 不做 macOS 专属能力（桌面壳、launchd、mlx-whisper、osascript 通知）
- 每周更新任务绝不 `git push` / `reset --hard` / `clean`；遇到冲突只 `rebase --abort` 并报人工处理
- 不自动发稿（工作台本地运行，人工确认后发布）
- 不改写稿语气注入逻辑（`kbEnabledFolders` 不进提示词，已核实；要做另开任务）

## 四、取舍判断（可选）

- 扩展依赖装 D 盘（`pip --target` + `.pth`）：多一步接入，换来不污染系统 Python、不占 C 盘
- 开机自启用 Startup 批处理而非 `.lnk` / 计划任务：本机安全策略拦截前者与 `schtasks`
- 每周自动更新依赖 v2rayN（`127.0.0.1:10808`）在线；不通时回退 GitHub API 对比并在飞书报「需人工处理」
- 写稿「仿照之前语气」目前只认 `positioningFile` + 原话库 `said`（最新 12 条），知识库文件夹不进提示词

## 五、方案与阶段规划

- 落地结构：`E:\工作台\park-studio`（源码 + `.venv`）、`D:\yt-dlp`、`D:\faster-whisper`、`C:\Users\Administrator\.park-studio\`（`config.yaml` / `studio.db` / `chrome-profile`）、`E:\工作台\projects\Inbox`
- 当前配置要点：`aiBackend: agy` / `aiModel: neon`、`cutAgentBackend: codex`、`transcribeEngine: faster-whisper`、`onboardingDone: true`；`obsidianFolders` 指向 `07-ai日报/*`（含 `benchmarks → 03-外部资源/对标内容`）；`modules.kline: false`
- 详细安装步骤、配置表、开机自启、Git/周更、知识库联动、运维速查、上游源码模块速览：统一见 `04-资产/20261221-流程-Park Studio工作台安装与配置-v1.md`
- 各轮时间线与踩坑：见 `04-资产/20261221-流程-Park Studio工作台搭建记录-v1.md`

## 六、阶段规划

| 阶段 | 时间 | 产出 | 状态 / 卡点 |
|---|---|---|---|
| P1 装起来 | 12-21 17:00–17:22 | 源码 + venv + 依赖 + 配置 + 服务 | ✅ 完成 |
| P2 常驻与升级 | 12-21 17:28–17:38 | 开机自启 + Git 关联 + 每周自动更新 + 飞书 | ✅ 完成 |
| P3 跑通与验证 | 12-21 晚起 | 首次引导、平台登录、页面逐页、三条链路、日报首篇 | 进行中（引导与 4 平台登录已完成） |
| P4 使用与维护 | 长期 | 每周一 09:00 自动拉取更新并飞书报告 | 持续（需 v2rayN 在线） |

## 七、任务清单

- [x] 第 1 条：获取源码（tarball）、建 `.venv`、装核心依赖、`doctor` 自检通过｜来源：用户指令（17:03–17:05）
- [x] 第 2 条：装 yt-dlp / faster-whisper 到 D 盘并以 `.pth` 接入 venv｜来源：用户指令（17:19–17:20）
- [x] 第 3 条：修 Windows Chrome 检测（`deps.py`，本地提交 `83a23e2`）并改 5 项配置｜来源：用户指令（17:21）
- [x] 第 4 条：启动验证 health 200 / 首页 200，落地项目档案与一键启动脚本｜来源：用户指令（17:05–17:12）
- [x] 第 5 条：开机自启（Startup 批处理 + `start-park-studio-server.bat`）｜来源：用户指令（17:36）
- [x] 第 6 条：Git 关联上游 + 每周一 09:00 自动更新任务 + 飞书通知｜来源：用户指令（17:33–17:38）
- [x] 第 7 条：知识库目录与配置联动（`07-ai日报` 系、`benchmarks`、`00-目录说明.md`）｜来源：用户指令（21:36–22:13）
- [x] 第 8 条：首次引导完成；AI 引擎切 `agy/neon`；专用 Chrome 登录 4 平台｜来源：会话实测（18:09–22:35）
- [x] 第 9 条：三份文档整理：进度归 `02-项目`，搭建记录与安装配置流程归 `04-资产` 并去重分工｜来源：用户指令（22:37 起）
- [ ] 第 10 条：页面逐页验证（选题 / 剪辑 / 发布 / 运营 / 复盘 / 系统）｜来源：用户指令（核查剩余事项）
- [ ] 第 11 条：三条链路实跑——yt-dlp 解析真实链接、faster-whisper 转写一条、`agy`/`codex` 实际生成一次｜来源：同上
- [ ] 第 12 条：写首篇 AI 日报 `07-ai日报/2026-12-21.md` 验证日报页｜来源：同上
- [ ] 第 13 条：其余 8 个平台按需体检 / 登录（bilibili、youtube、x、tiktok、instagram、threads、linkedin、meta）｜来源：同上
- [ ] 第 14 条（可选）：服务离线页面提示 + 运行日志落盘；`modules.kline` 开关；模型缓存挪 D 盘；`D:\yt-dlp\bin` 进 PATH｜来源：同上

## 八、进度记录

- 2026-12-21 17:00–17:12：拿到源码 tarball（46,423,778 字节）、建 `.venv`（3.13.14）、`pip install -e .` 装 21 个包、启动 8792 并验证 `/api/health` 与首页均 200；首次运行生成 `~/.park-studio/config.yaml` 与 `studio.db`；整理项目档案与一键启动脚本。
- 2026-12-21 17:18–17:22：yt-dlp 2026.12.12 / faster-whisper 1.2.1 装到 D 盘并经 `.pth` 接入；`deps.py` 修复 Windows Chrome 检测；改 5 项配置；重启后 doctor 全绿、`cutEnv.ready: true`、`vaultStatus.mounted: true`。
- 2026-12-21 17:28–17:38：关联 Git 上游（`origin/main` 上叠本地修复提交 `83a23e2`）；Startup 开机自启冷启动实测通过；每周一 09:00 自动更新任务上线；飞书测试消息 `code: 0`。
- 2026-12-21 18:09–22:35：专用 Chrome `:9333` 拉起并登录抖音 / 小红书 / 视频号 / 公众号；首次引导完成；AI 引擎切 `agy/neon`（`cutAgentBackend: codex`）；21:30–22:13 知识库目录重构为 `07-ai日报/*` 并同步配置与 `00-目录说明.md`。
- 2026-12-21 22:27–22:37：服务进程被会话回收，知识库页静默显示 0 篇（无报错）；用 `start-park-studio-server.bat` 重启恢复（health 200）；三份文档迁入知识库并分工：进度=本文件（只留进度/待办）、搭建记录=时间线 + 踩坑、安装配置流程=唯一可复用流程。
- 2026-12-21 22:55：知识库规范整理（`00-目录说明.md` v1.10）：`05-归档` 改单文件、`04-资产` 补日期前缀、`01-灵感库`/`06-skill` 加占位说明、清理索引示例；本文件改为 02-项目模板结构并同步待办。
