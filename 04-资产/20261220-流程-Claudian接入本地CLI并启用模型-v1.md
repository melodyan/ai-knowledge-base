# 20261220-流程-Claudian接入本地CLI并启用模型-v1

- 来源项目：无（库根 `.claudian` 的日常工具排障，2026-12-19 处理）
- 沉淀日期：2026-12-20
- 解决的是哪类问题：Obsidian 的 Claudian（`realclaudian`）插件里，本机明明装了本地 Agent CLI，却显示 `Not found`，或模型下拉是空的（`Visible: 0 of 0 discovered`、`No XX models are enabled`、`Click Discover to refresh`）
- 适用场景：Windows；本机实测环境 Obsidian 1.15.1 + realclaudian 2.3.61；Provider 为 Antigravity（`agy`）、Codex、DeepSeek Harness（`dsh`）、OpenCode
- 不适用场景：CLI 真的没装或没登录（如 Claude Code 显示 `Not found` 是因为本机没装 Claude CLI，不在本流程范围）；WSL 安装方式

- 使用方法（3 步）：
  1. 先分清是哪一种：Claudian 设置 → Providers → 点 Provider 图标，看卡片状态。显示 `vX.Y.Z · Auto-detected` = **CLI 已识别**，问题只是"没刷新模型目录 / 没勾选模型"；显示 `Not found` = **CLI 没被找到**，按下面「三」处理路径。
  2. 已识别但模型为 0：展开 Models → 点 `Discover` / `Refresh` → 等目录出现后勾选要启用的模型（勾选即时写盘，无需点保存）。
  3. 回到聊天面板**新建一个会话**，模型下拉里才会出现刚启用的模型（旧会话保留原模型选择）。

---

## 一、四种症状对照（2026-12-19 实测）

| Provider | CLI 与版本 | 本机路径 | 当时状态 | 根因 | 处理 | 启用模型数 |
|---|---|---|---|---|---|---|
| Antigravity | `agy 1.5.31` | `C:\Users\Administrator\AppData\Local\agy\bin\agy.exe`（已在 PATH） | Auto-detected，但 0 发现 / 0 启用 | 目录未刷新、模型未勾选 | Discover + 全选 | 8 |
| Codex | `codex 0.177.4` | npm 包 `@openai/codex` 的 vendor bin（已在 PATH） | Auto-detected，但 0 发现 / 0 启用 | 同上 | Discover + 全选 | 9 |
| DeepSeek Harness | `dsh 0.3.0-rc.4` | `C:\Users\Administrator\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd` | Auto-detected，但 0 发现 / 0 启用 | 同上 | Discover + 全选 | 18 |
| OpenCode | `opencode v2.6.4`（桌面版自带 `opencode-cli.exe`） | `C:\Users\Administrator\AppData\Local\Programs\ai.opencode.desktop\opencode-cli.exe`（目录不在 PATH，文件名也不是 `opencode`） | `Not found` | Claudian 在 PATH 里按 `opencode` 找 `.exe/.cmd`，找不到 | 建 `opencode.cmd` 转发脚本 + 重载插件 + Discover + 全选 | 28 |

补充：Claude Code 卡片显示 `Not found`（本机未装 Claude CLI）；Grok、Pi 为未启用状态。这两类都不属于本流程。

## 二、CLI 自查命令（Windows）

在能取到对应 PATH 的终端里先确认 CLI 本身可用，再去 Claudian 界面点：

```bat
agy --version
agy models
codex --version
"C:\Users\Administrator\AppData\Local\Programs\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd" --version
opencode --version
opencode models
```

- `opencode` 没做转发脚本前不在 PATH 里，要直接跑 `C:\Users\Administrator\AppData\Local\Programs\ai.opencode.desktop\opencode-cli.exe models`。
- 2026-12-19 实测：`opencode models` 输出 28 行 = 暴喵 API（`baomiao-oneapi/*`）18 个 + OpenCode 自带免费模型（`opencode/*-free`、`opencode/big-pickle`）10 个。
- `agy models` 第一次可能较慢（要联网校验登录）；若卡在代理/环境变量，单独用干净 PATH 再试。

## 三、OpenCode 的 `Not found` 怎么修（本次采用方案）

1. 新建转发脚本 `C:\Users\Administrator\AppData\Roaming\npm\opencode.cmd`（该 npm 目录本来就在用户 PATH 里，Obsidian 进程的 PATH 也包含它）：

   ```bat
   @echo off
   "C:\Users\Administrator\AppData\Local\Programs\ai.opencode.desktop\opencode-cli.exe" %*
   ```

2. 新开终端验证：`where opencode` 指向该 `.cmd`；`opencode --version` 输出 `opencode v2.6.4`；`opencode models` 输出 28 行。
3. **重载插件清掉缓存**：Obsidian 设置 → 第三方插件 → Claudian → 点「禁用」→ 再点「启用」（或在插件详情页重新启用）→ 点「选项」回到 Claudian 设置 → Providers → OpenCode，此时卡片应显示 `v2.6.4 · Auto-detected`。
4. 展开 OpenCode 的 Models → 点 `Discover`（或 `Refresh`）→ 看到 `Visible: 0 of 28 discovered | 2 providers` → 逐个勾选全部 28 个模型（暴喵 API 18 + 自带免费 10）。
5. 若只想要部分模型，勾选想要的即可；例如只勾 `baomiao-oneapi/*` 或只勾 `opencode/*-free`。

备选：不建脚本的话，也可以在 Providers → OpenCode → `CLI path` 填 `opencode-cli.exe` 的绝对路径（输入框失焦或回车后保存）。本次没有采用这条路，优先用 PATH 转发脚本，终端里也能直接用 `opencode`。

## 四、模型发现与启用（四家通用）

- `Discover` 按钮在 Providers → 对应 Provider → Models 卡片里；如果显示 `model catalog is stale. Click Discover to refresh it`，就点它；已经发现过目录时按钮文案可能是 `Refresh`。
- 模型列表的每个复选框点一下即保存：写入 `E:\知识库\ai-knowledge-base\.claudian\claudian-settings.json` 的 `providerConfigs.<providerId>.visibleModels`（`selectedModels` 同步变化；OpenCode 还会写 `thinkingOptionsByModel`）。
- 复选框位置：DeepSeek / Codex / Antigravity / OpenCode 的模型列表在同一布局下；勾完一个后列表可能自动上移或需要滚动，滚轮停在列表区域里往下翻即可。
- 验证写盘（PowerShell / Git Bash 均可）：

  ```bash
  node -e "const s=require('E:/知识库/ai-knowledge-base/.claudian/claudian-settings.json'); for (const k of ['antigravity','codex','deepseek','opencode']) { const v=s.providerConfigs[k]; console.log(k, 'enabled='+v.enabled, 'visible='+(v.visibleModels||[]).length); }"
  ```

  预期：antigravity 8、codex 9、deepseek 18、opencode 28。
- 启用后必须**新建会话**才会在模型下拉里出现；旧会话的模型选择不变。

## 五、踩坑记录

1. **`Not found` 是插件加载时缓存的结论**：Claudian 启动时会探测一次 CLI 路径并记在状态里。加上 `opencode.cmd` 后，只点 Discover、只把 Provider 开关关了再开、甚至往设置窗口发 `Ctrl+R`，都曾仍然显示 `Not found`。最终生效的是「第三方插件 → 禁用 Claudian → 启用」重新加载插件。
2. **Provider 开关不等于重载**：切开关只会触发运行时设置变更，页面上的探测状态不会重跑，不要靠它判断 CLI 是否被找到。
3. **OpenCode 模型会被自动剔除（自动目录监听）**：2026-12-20 00:22 设置文件被插件自动改写一次：`providerConfigs.opencode.visibleModels` 从 28 变成 27，少了 `baomiao-oneapi/DeepSeek-V4.1-Flash 1017(1.20x)`，`thinkingOptionsByModel` 也同步变成 27 项。CLI 当时仍能列出 28 个模型。推测是插件的目录监听（OpenCode 的 `model.updated` / `provider.updated` 事件）把 `visibleModels` 与最近一次 `discoveredModels` 求交集时，那一次目录快照里恰好缺这个模型。**遇到启用数量莫名少 1~2 个，先去界面看 `Visible: N of 28`，重新点 Discover / 重新勾选即可**；这不是配置写坏了。
4. **模型目录刷新需要联网/CLI 服务可用**：OpenCode 的目录由 `opencode` CLI 的本地服务返回；Codex 通过 `codex app-server` 的 `model/list` 取值；Antigravity 走 `agy models`。CLI 没登录或代理不通时，Discover 会停在 "No models discovered yet"，先按「二」在终端验证 CLI 本身。
5. **`opencode.cmd` 的 %* 必须保留**：转发脚本用 `%*` 把子命令和参数原样传给 `opencode-cli.exe`，否则 `models`、`serve` 这类参数会丢，Claudian 的目录探测会失败。
6. **后续升级注意**：如果 OpenCode 桌面版升级后安装目录变化，`opencode.cmd` 里的绝对路径要跟着改（先 `where opencode`、再 `opencode --version` 验证）；`AppData\Roaming\rune-opencode.stable\cli\<版本>\opencode-cli.exe` 是带版本号的另一份目录，不要写进长期脚本。

## 六、当前状态（2026-12-20 09:00 核对）

| Provider | enabled | visibleModels | 说明 |
|---|---|---|---|
| antigravity | true | 8 | gemini-4-neon、gemini-4-carbon、gemini-helium、gemini-4-hydrogen、gemini-pro-orchestrator-neon、gemini-pro-orchestrator、claude-opus-5-5、claude-sonnet-5-5 |
| codex | true | 9 | gpt-6.3-astra、gpt-6.2-astra、gpt-6.2-sol、gpt-6.1-terra、gpt-6.1-sol、gpt-6-astra、gpt-6-sol、gpt-6-luna、gpt-5.6-luna |
| deepseek | true | 18 | 全部为 `deepseek:baomiao-oneapi/*` |
| opencode | true | 27 / 28 已发现 | 缺 `baomiao-oneapi/DeepSeek-V4.1-Flash 1017(1.20x)`（见踩坑 3），需要的话在 Claudian 界面重新勾一下 |
| claude | true | 0 | 本机未装 Claude CLI，卡片 `Not found` |
| grok / pi | false | 0 | 未启用 |

## 七、相关资料位置

- 插件代码：`E:\知识库\ai-knowledge-base\.obsidian\plugins\realclaudian\main.js`（2.3.61）。关键点：`binaryName:"opencode"`；Windows 候选名 `${name}.exe` / `${name}.cmd`（`Kl` 函数）；探测参数 `--version`；解析结果有缓存，设置变更时 `cliResolver.reset()`。
- 配置：`E:\知识库\ai-knowledge-base\.claudian\claudian-settings.json`
- 当日工作记录：`E:\知识库\ai-knowledge-base\.workbuddy\memory\2026-12-19.md`
