# Workspace Starter

一套可以离线部署的个人工作空间，适合科研、写作、软件开发与长期事务管理。项目目标、关键决定和下一步都保存在本地 Markdown 文件里，换一个会话或助手也能继续工作。

[**下载跨平台安装包**](https://github.com/bo-qian/workspace-starter/releases/download/v1.0.1/Workspace-Starter-1.0.1.zip) · [免安装便携版](https://github.com/bo-qian/workspace-starter/releases/download/v1.0.1/Workspace-Portable-1.0.1.zip) · [版本与校验值](https://github.com/bo-qian/workspace-starter/releases/latest) · [MIT 许可](LICENSE)

## 让 AI 帮你安装

1. 下载上方**跨平台安装包**，解压外层 ZIP，保留里面的 `Workspace.zip`。GitHub 的 **Code → Download ZIP** 提供的是构建源码。
2. 用 Codex 或能读写本地文件、运行命令的助手打开包含 `README.txt` 的文件夹。
3. 复制下面这句话给助手。

```text
请阅读当前目录 README.txt，执行其中的「AI 安装配置提示词」，帮我完成安装、首次配置和验收。
```

助手会检查系统和归档，按需询问工作方向、首个项目与长期事务。可以匿名使用，也可以从空工作区开始。若助手只能访问当前目录，安装后请重新打开生成的工作区，按其中的 `README.txt` 继续。

## 自己安装

| 平台 | 解压安装包后 |
| --- | --- |
| Windows 10 / 11 | 双击 `Start-Windows.cmd`，使用系统自带的 Windows PowerShell 5.1 |
| macOS | 双击 `Start-Mac.command`，也可在终端运行 `sh install.sh` |
| Linux | 在解压目录运行 `sh install.sh` |
| 其他环境 | 将便携版解压到专用的新文件夹，并保留点号目录和空目录 |

脚本默认在个人主目录下新建 `Workspace`。目标已存在时停止，避免覆盖。自选路径可以在 PowerShell 运行 `.\Start-Windows.cmd "E:\Study Space"`，或在 macOS / Linux 运行 `sh install.sh "$HOME/Study Space"`。

在新工作区打开 `00_HOME.md`，或用浏览器查看 `03_Resources/Workspace_Guide/Workspace_Manual.html`。安装脚本不需要联网或管理员权限。macOS 和 Linux 脚本需要 SHA-256 工具以及 unzip、ditto、python3、bsdtar 中的一种。

## 从第一件事开始

比如你每周参加读书会，正在准备一篇独立综述。读书会放在长期事务中，综述单独建项目，常用参考书放入公共资源。可以这样请助手开始工作。

> 请先读根目录 AGENTS.md，把读书会登记为长期事务，为综述建立项目。先问我交付标准，再更新当前重点，告诉我下次从哪里继续。

| 入口 | 作用 |
| --- | --- |
| `00_HOME.md` · `AGENTS.md` | 人的首页与助手启动协议 |
| `01_Projects` · `02_Areas` | 有终点的项目、持续维护的事务 |
| `03_Resources` | 文献、通用中英文论文与报告模板、Beamer 和科研绘图示例 |
| `90_Archive` · `98_Restricted` · `99_Inbox` | 归档、限制访问的材料、待分类收件箱 |
| `.dashboard` | 当前重点、项目和事务索引、路线图 |
| `.ai` | 工作偏好、事件日志、周期总结、规则、模板与本地脚本 |
| `.tmp` | 可重新生成的临时文件 |

跨会话接续、周期总结和聊天命名取决于助手对文件及宿主功能的访问能力。安装包不安装模型、账号、编辑器插件或常驻服务。支持手工维护。可选的 Python 辅助工具支持建档、事件追加、索引重建、生成组会目录和检查待汇总周期。

**隐私提醒**　`98_Restricted` 是协作约定，不能替代加密或操作系统权限。使用云端助手时请核对其数据处理方式。分享给朋友时请发送原始发行包，避免上传已使用的整个工作区。

## 从源码构建

在仓库根目录使用 Python 3.9 或以上版本。默认构建和测试只用标准库。Windows 可将 `python3` 换成 `python`。

```sh
python3 -B build.py
python3 -B verify.py
```

`release/` 下生成安装包、便携版、说明和 SHA-256 校验值。验证脚本在临时目录检查实际归档和安装结果，覆盖重复部署、损坏归档、中文路径、索引维护与跨年周号。另可运行 `python3 -B verify.py --tex` 检查模板，需要 TeX 环境与 Matplotlib。

当前已在 Windows 和 Debian（WSL）测试安装。macOS 启动脚本已检查语法，尚未在 Mac 真机验证双击安装。

## 许可

采用 [MIT License](LICENSE)。欢迎修改并分享，分发时请保留版权与许可声明。
