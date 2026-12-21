# 20261221-流程-多Agent客户端接入ai-agent共享池-v1

- 来源项目：无（跨客户端环境配置）
- 沉淀日期：2026-12-21
- 解决的是哪类问题：装了新的 AI Agent 客户端后，如何复用同一套技能（SKILL.md）和全局规则，而不是每个客户端各装一份
- 适用场景：Windows 本机、支持 `skills/<技能名>/SKILL.md` 目录约定的 Agent 客户端
- 不适用场景：不读本地目录的纯网页端；客户端自带且强制云同步的技能目录
- 使用方法：新增客户端时按「四、新增客户端」5 步走
- 已知问题 / 迭代记录：2026-12-21 首版，接入 6 家；脚本只建目录联接，不写全局规则文件

---

## 一、总体结构

根目录 `D:\ai-agent`（git 仓库，每日自动提交）：

```
D:\ai-agent\
├── skills\            ← 共享技能池（23 项，唯一源）
├── data\              ← 各 Skill 的过程数据（.gitignore 忽略内容）
├── GLOBAL_RULES.md    ← 全局规则母版（过程数据路径 + handoff 增量交接）
├── link-skills.ps1    ← 一键建 Junction 脚本（客户端清单在 $ClientSkillPaths）
└── cheat-on-content\  ← cheat 技能包仓库（skills\cheat-* 为指向它的软链）
```

接入方式统一为：各客户端的「用户级技能目录」用 **Windows Junction（目录联接）** 指向 `D:\ai-agent\skills`，各客户端自己的全局规则文件复制 `GLOBAL_RULES.md` 内容。不拷贝副本、不需要管理员权限。

## 二、当前接入清单（6 家）

| 客户端 | 技能目录（已联接） | 全局规则文件 | 备注 |
|---|---|---|---|
| Codex | `~\.codex\skills` | `~\.codex\AGENTS.md`（= 母版） | |
| Antigravity（agy / Gemini 系） | `~\.gemini\config\skills` | `~\.gemini\GEMINI.md`（= 母版） | 注意路径是 `.gemini\config\skills`，不是 `.gemini\skills` |
| WorkBuddy | `~\.workbuddy\skills` | 无文件：在设置里的全局规则/指令栏粘贴母版 | 桌面端 UI 管理 |
| opencode（桌面版 v2.6.4） | `~\.config\opencode\skills` | `~\.config\opencode\AGENTS.md` | 全局配置目录为 `~\.config\opencode` |
| DeepSeek Harness | `~\.dsh\skills` | `~\.dsh\AGENTS.md`（另读 `~\.agents\AGENTS.md`） | 读 `.dsh\skills` 时自动跳过 `.system` 子目录；还会读共享根 `.agents\skills` |
| 豆包（桌面版 v2.40.20） | `~\.agents\skills` | `~\.agents\AGENTS.md` | 通过共享 agents 根接入，见下 |

说明：

- `~` = `C:\Users\Administrator`。
- 三个新文件 `~\.dsh\AGENTS.md`、`~\.agents\AGENTS.md`、`~\.config\opencode\AGENTS.md` 与 `D:\ai-agent\GLOBAL_RULES.md` SHA256 一致（2026-12-21 校验）。
- 共享技能池 23 项：`cheat-on-content` + 15 个 `cheat-*` 子技能（软链指向 `D:\ai-agent\cheat-on-content`），`handoff`、`multi-agent-setup`、`video-editing`、`video-cover`、`video-title-description`、`文案预审`；另有 `.system\`（Codex 系统技能，如 imagegen、skill-creator 等）。

### 豆包为什么走 `~\.agents\skills`

- 豆包程序里能查到的本地技能扫描根：`.agents\skills`、`.claude\skills`、`.codex\skills`、`.gemini\skills`、`.trae\skills`、`.workbuddy\skills`（按「附加本地技能根」加载，带 `SKILL.md` 才算），并读取 agents 的 `AGENTS.md`。
- 因此接 `~\.agents\skills`（共享 agents 根）即可同时被豆包和 DeepSeek Harness 识别，不依赖某个客户端的专属目录。
- **没有动** `C:\Users\Administrator\Doubao\skills`：那是豆包自己管理/云同步的技能目录，联过去会让它下载或重组技能时写进共享池。目前它还是空目录。

### 未接入

- **Claude Code**：本机只有 `~\.claude\config.json` 与 `settings.json`，没有 skills 目录也没有 `CLAUDE.md`，未接。若以后要用，按「新增客户端」加 `~\.claude\skills` + `~\.claude\CLAUDE.md` 即可。
- 其它目录（`.copilot`、`.grok`、`.kimi-code`、`.minimax`、`.omp`、`.openclaw`、`.openfilm`、`.pi`、`.zcode`、`.codebuddy`）未检出对 `ai-agent` 的引用，未接。

## 三、怎么确认某个客户端该接哪里（别凭印象）

1. 先看官方文档/技能说明。
2. 无文档时直接搜安装目录里的程序字符串，找约定的目录名，例如：
   - opencode：`grep -aoE ".{100}(AGENTS\.md|skills).{120}" opencode-cli.exe`
   - DeepSeek Harness：`grep -aoE ".{200}\.dsh/skills.{200}" "resources\app.asar"`
   - 豆包：`grep -aoE "[A-Za-z0-9_.-]{2,30}[\\\\/]+skills[\\\\/]?" Doubao.dll | sort -u`
3. 区分「用户级（全局）目录」和「项目级目录」：要接的是用户级目录（`~` 开头），项目级（工作目录下 `.opencode`、`.agents` 等）不接。

## 四、新增客户端（5 步）

1. 确认该客户端的**用户级**技能目录路径 + 全局规则文件名（见三）。
2. 把技能目录路径加进 `D:\ai-agent\link-skills.ps1` 的 `$ClientSkillPaths`（写一行注释标明客户端）。
3. 跑 `powershell -ExecutionPolicy Bypass -File D:\ai-agent\link-skills.ps1`：已是联接会打印 `[跳过]`，原非联接目录会备份为 `.bak_时间戳` 再建联接。
4. 把 `D:\ai-agent\GLOBAL_RULES.md` 复制成该客户端的全局规则文件；目标已存在则先看内容，不要直接覆盖。UI 管理全局规则的客户端（如 WorkBuddy）手动粘贴。
5. 重启客户端/新开会话，确认能看到共享技能（或触发一次 `handoff` 测试）。验证联接：`ls -la` 看到箭头指向 `D:\ai-agent\skills`。

## 五、踩坑与注意

- `link-skills.ps1` **只管建联接，不写全局规则文件**——换机/重装后第 4 步要手工补，或让 Agent 按本表复制。
- Junction 只对目录有效，对单个文件（如 AGENTS.md）不行；规则文件用复制，母版改了要各家重新同步。
- 客户端运行中不会即时重扫技能目录，必须重启或新开进程；Claudian 这类插件同理（见 `20261220-流程-Claudian接入本地CLI并启用模型-v1.md`）。
- 有些客户端会读别的客户端的兼容目录（豆包就读 `.codex\skills` 等），所以接好一家后，另一家可能「顺带」能看到；但不要把这种顺带当作正式接入，仍以各自用户级根目录为准。
- 共享池里的 `skills\.system` 是 Codex 系统技能；DSH 读 `.dsh\skills` 时自动跳过它，其它客户端可能会看到，属正常现象。

## 六、验证记录（2026-12-21 22:20–22:30）

- 三个新联接 `~\.config\opencode\skills`、`~\.dsh\skills`、`~\.agents\skills` 均可列出共享池 23 项技能。
- 三份新 `AGENTS.md` 与 `D:\ai-agent\GLOBAL_RULES.md` 哈希一致。
- `link-skills.ps1` 更新后试跑：6 条全部输出 `[跳过] 已是联接`，无报错。
