# 结论-Windows后台脚本自动提交弹出CMD窗口排查与修复-v1

- 来源项目：无（运维排查，2026-12-21 自动提交改造时发现）
- 沉淀日期：2026-12-21
- 解决的是哪类问题：Windows 下用 pythonw / 计划任务 / 无窗口后台进程调用 git 等命令行程序时，桌面反复闪现 CMD 命令提示符黑窗
- 适用场景：任何 Windows 后台 Python 脚本（pythonw、计划任务、登录启动项）用 subprocess 调 `git`、`ssh`、`ffmpeg`、`cmd` 等控制台程序
- 不适用场景：在交互式终端里手动运行的命令；Linux / macOS 环境
- 使用方法：**后台进程里的所有 subprocess 调用统一加 `creationflags=subprocess.CREATE_NO_WINDOW`，并配合隐藏的 STARTUPINFO**；不要直接裸调 `subprocess.run`，统一走一个封装函数
- 已知问题 / 迭代记录：2026-12-21 首次沉淀，已在本机 `C:\Users\Administrator\.workbuddy\git-autocommit\watcher.py` 落地

---

## 一、现象

- 2026-12-21 17:46 本机上线「每次保存自动提交」常驻监听（计划任务 `Git-AutoCommit-Watcher`，`pythonw.exe` 启动 `watcher.py`）后，桌面每隔约 0.6 秒闪现一次 CMD 黑窗，一闪而过。
- 窗口本身没有内容停留，只是控制台窗口瞬间出现又消失，频率与脚本轮询节奏一致。

## 二、根因

1. `watcher.py` 由 `pythonw.exe` 运行，属于 **GUI 子系统进程，本身没有控制台**。
2. 脚本每 0.6 秒对两个仓库（`E:\知识库\ai-knowledge-base`、`D:\ai-agent`）调用 `git status`，有改动时还会调用 `git add / commit / push`（`git push` 内部再拉 `ssh.exe`）。
3. Windows 下，**无控制台的进程用 `subprocess` 启动控制台子系统程序（`git.exe`、`ssh.exe`、`cmd.exe`）时，默认会给子进程新建一个控制台窗口**——于是每次轮询都闪一下 CMD 窗。
4. 结论：不是计划任务或启动项本身弹窗，而是后台脚本调 `git` 子进程时没隐藏窗口。

## 三、修复（改 `watcher.py` 一处即可覆盖全部子进程）

在 `C:\Users\Administrator\.workbuddy\git-autocommit\watcher.py` 中：

```python
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)


def hidden_startupinfo():
    """隐藏子进程窗口：pythonw 没有控制台，直接起 git/ssh 会弹 CMD 黑窗。"""
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0
    return si


def git(repo, args, timeout=60, data=None):
    cmd = ["git", "-C", repo, "-c", "core.quotepath=false"] + args
    p = subprocess.run(
        cmd, input=data,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=timeout, env=ENV,
        creationflags=CREATE_NO_WINDOW,
        startupinfo=hidden_startupinfo(),
    )
    return p.returncode, p.stdout, p.stderr
```

要点：
- 所有 `git` 命令（状态轮询、add、commit、push、rebase、rev-list 等）都走同一个 `git()` 封装，所以只改这一处即可，不遗漏。
- 改完后重启计划任务：`Stop-ScheduledTask -TaskName "Git-AutoCommit-Watcher"` → `Start-ScheduledTask -TaskName "Git-AutoCommit-Watcher"`（或注销/重启后自动生效）。

## 四、验证

- `python -m py_compile watcher.py` 语法通过。
- 重启计划任务后（pid 39324）`logs/watcher.log` 正常输出「watcher 启动」，提交/推送功能不受影响（提交 `5ee7b46` 已自动推送成功）。
- 视觉验收：修复后桌面不再周期性闪现 CMD 黑窗。若仍有残留弹窗，按同样思路检查其他后台任务/启动项是否裸调了控制台程序。

## 五、预防清单（以后写 Windows 后台脚本照做）

1. 只要用 `pythonw.exe`、计划任务、登录启动项跑后台脚本，`subprocess` 调任何控制台程序都要加 `creationflags=subprocess.CREATE_NO_WINDOW`（0x08000000）。
2. 用 STARTUPINFO 再兜底：`STARTF_USESHOWWINDOW` + `wShowWindow = 0`。
3. 不要用 `shell=True`；命令直接传参数列表。
4. 所有命令集中走一个封装函数（如本脚本的 `git()`），避免某处漏加。
5. 用 VBS 拉起时 `ws.Run "...", 0, False`（隐藏窗口），计划任务直接指向 `pythonw.exe`。

## 六、相关路径

| 项目 | 路径 |
|---|---|
| 自动提交监听脚本（已修复） | `C:\Users\Administrator\.workbuddy\git-autocommit\watcher.py` |
| 计划任务 | `Git-AutoCommit-Watcher`（登录时启动，运行 `pythonw.exe watcher.py`） |
| 运行日志 | `C:\Users\Administrator\.workbuddy\git-autocommit\logs\watcher.log` |
| 事件日志 | `C:\Users\Administrator\.workbuddy\git-autocommit\logs\events.jsonl` |
