# 项目长期记忆

## 自动提交机制（2026-12-21 起）
- 知识库（E:\知识库\ai-knowledge-base）与 D:\ai-agent 均为「每次保存自动 commit+push」：常驻监听 `C:\Users\Administrator\.workbuddy\git-autocommit\watcher.py`（登录自启：Startup 目录 vbs），提交标题前缀 `自动保存：`，事件日志 `logs/events.jsonl`，运行日志 `logs/watcher.log`。
- 每日 00:05 自动任务「自动提交每日汇总（知识库+ai-agent）」统计前一天两个仓库的自动保存提交与推送结果，写入 `05-归档/自动提交日报/YYYY-MM-DD.md` 并发送一条飞书汇总；原每日 00:00 提交任务已停用。
- 需要安静地批量改文件/写日报时，先建 `C:\Users\Administrator\.workbuddy\git-autocommit\pause.lock` 暂停监听，用完删除（存在超过 10 分钟自动失效）。
- 知识库 origin 使用 SSH：`git@github.com:melodyan/ai-knowledge-base.git`。
- 约束：watcher 等后台脚本（pythonw/计划任务）调用 git 等控制台程序必须带 `creationflags=subprocess.CREATE_NO_WINDOW` + 隐藏 STARTUPINFO，否则会周期性弹 CMD 黑窗；详见 `04-资产/结论-Windows后台脚本自动提交弹出CMD窗口排查与修复-v1.md`。
