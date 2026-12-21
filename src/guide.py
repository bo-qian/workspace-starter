from content import put,md

prompt = "请先读根目录 AGENTS.md 和 00_HOME.md，按首次使用指南初始化我的工作空间。用中文逐项确认工作方向、长期事务和第一个项目，允许跳过。建立我确认的条目并核对索引，演示下次如何接续。不要扫描旧资料、访问受限目录或连接外部服务。"

md("03_Resources/Workspace_Guide/FIRST_RUN.md","第一次使用",f"""
在支持本地文件读写的 AI 工具中打开含 00_HOME.md 的整个目录。如果工具不自动读取 AGENTS.md，每个新会话明确要求先阅读它。

> {prompt}

## 给协作者的初始化步骤

1. 确认所在目录含 .ai、.dashboard 与编号目录。先读现有偏好，已配置则直接恢复，不重置已有状态。可运行可选工具 check。
2. 简要说明各入口，询问希望使用的语言、时区、工作方向和常用工具。允许保持默认值、匿名和跳过。只把用户同意长期保存的约定写到 .ai/memory/WORKSPACE_CONTEXT.md。使用系统时间的脚本要求本机时区与偏好一致，否则按偏好手动登记。
3. 询问正在推进的一项交付及一项长期职责。明确目标和完成标准后按分类规则建档，不要创建虚构项目。保留未知项，核对编号和入口，更新 NOW，按实际变更记事件。用户跳过时可保留空架构。
4. 将初始化标记改为已配置，回报实际路径、下一步和未启用的能力。新会话可说「读根协议和当前重点，接着上次的下一步继续」。有授权才导入历史材料。
""","guide",False)
md("03_Resources/Workspace_Guide/MANUAL.md","从收件到交接","""
一次交付用一个项目，长期职责用事务，反复查用的东西放公共资源。正式工作留在编号目录。日常活动以事实文件和事件记录接续，任何可读写本地文件的助手或本人均可维护。

## 一个例子
假设要做一次读书报告。日常学术交流可以登记为事务，单次分享放在该事务的 group_meetings 下。为每次会议保留日期、主题、源文档和交付链接，更新该目录 INDEX.html。形成独立论文后新建项目并关联事务。公共参考书归 Books，专属图源留在论文工程。

## 常用请求
- “把这份材料先登记到收件箱，给出归属建议，保留原件。”
- “按完成标准核对这个项目，更新事实、当前重点和今天的事件。”
- “依据本周记录生成周报，说明证据缺口，给我下周的优先建议。”
- “我换了助手。请依据根入口、项目事实和最近决定，说出已验证结果和下一步。”

## 文件与能力
[规则入口](../../AGENTS.md) 给出每次启动与收尾动作。[辅助工具](../../.ai/system/scripts/README.md) 可选。日常记录、周报文字、聊天改名和编辑器操作需要相应助手能力或人工执行。安装不含模型、插件、商业字体、专有代码、云端同步、授权或定时服务。独立工具按需安装并核实权限。模板可复制，原目录不放成果。

## 换机、备份和升级
备份时包含所有点号目录，独立保护敏感内容。检查同步服务是否保留空目录，导入后按 required.txt 核对并补回缺失的空目录。安装新版本到另一空位置，人工比较根协议、规则、脚本和模板，再合并所需更新。保留原有状态、笔记、索引外备注和日志。出现问题先对照备份，禁止用空模板覆盖现有库。卸载只涉及创建的工作目录，删除前必须确认没有需要保留的成果。
""","guide",False)
md(".ai/system/scripts/README.md","可选命令","""
在工作区根目录运行。需要 Python 3.9+，只用标准库。Windows 可把 python3 换成 python 或 py -3。没有 Python 时按规则与模板手工执行。命令行不要传入秘密。用系统本地时区，一次只由一个写入者执行。

```sh
python3 .ai/system/scripts/workspace.py check
python3 .ai/system/scripts/workspace.py pending
python3 .ai/system/scripts/workspace.py project Reading "读书报告"
python3 .ai/system/scripts/workspace.py area Learning "长期学习"
python3 .ai/system/scripts/workspace.py event workspace "已核对索引" ".dashboard" "确认近期重点"
python3 .ai/system/scripts/workspace.py index
```

前两条只读。check 检查必要文件与登记格式，pending 列出待核实的已结束周期。后四条会实际写入，请按需改名执行。project 和 area 接受英文短目录名、显示名称及可选 --start YYYY-MM-DD。它们生成入口和事实、登记索引、追加事件。编辑事实里的 focus、目标等，再更新 NOW。仅掌握起始月份时手工建档。

index 从事实页首个 yaml 块的单行字段重建总览两个标记间的内容及 .ai/registry 下项目与事务的 index.json，先把手工备注放在标记外。目录需用标准布局，先核对归档编号与旧入口，遇到异常先检查已写入内容再恢复。脚本不生成 AI 摘要。

组会可选用 Academic_Communication 作为事务短名。在 02_Areas/Academic_Communication/group_meetings/YYYYMMDD_主题/ 放入可索引的 PDF、TeX、PPTX 或 Markdown，运行 python3 .ai/system/scripts/workspace.py meetings 生成 group_meetings/INDEX.html。保留手工索引时请另起文件名。
""","guide",False)
install_prompt = """请帮我在这台电脑上安装并配置 Workspace Starter。请直接执行可完成的步骤，保留我现有的文件。

1. 识别操作系统，检查当前目录的 README.txt、启动脚本和 Workspace.zip。若我打开的目录已含 AGENTS.md、00_HOME.md、.ai 和 .dashboard，请跳过安装，只做检查与按需配置。

2. 新安装时，先把 Workspace.zip 的 SHA-256 与 README.txt 末尾的值比对，校验失败就停止。默认安装到当前用户主目录下的 Workspace。我指定路径时优先用我的选择。目标已存在时不要合并、删除或覆盖，说明冲突并让我选新路径。

3. 核对脚本后执行安装。Windows 在 PowerShell 运行 .\\Start-Windows.cmd "$HOME\\Workspace"。macOS 或 Linux 在终端运行 sh install.sh "$HOME/Workspace"。如已另选路径，请替换命令中的目标。其他平台可将已校验的内包解压到新建的专用目录，保留点号目录和空目录。全程不联网、不提权、不改系统设置，不安装额外软件。若你没有本地执行权限，请给我当前平台可直接完成的最短操作，说明哪些步骤还没有执行。

4. 切换到新工作区根目录。核对 .ai/system/required.txt 中的入口是否齐全，先读 AGENTS.md、00_HOME.md、.dashboard/NOW.md 和 03_Resources/Workspace_Guide/FIRST_RUN.md。如果工具只允许访问安装包所在目录，请告诉我要重新打开的准确路径和续接指令。

5. 用一轮简短问题问我希望使用的语言、时区、工作方向、首个项目的目标和一项长期事务。允许跳过，未指定时沿用默认值。无须真实姓名和账号。只记录我同意长期保存的偏好，只为我确认的项目和事务建档，更新相关索引、当前重点与当天事件。不要导入旧资料、读取受限目录、建立虚构项目或设置后台任务。

6. 验收时检查入口、索引链接和已写入的配置。若有 Python 3.9 或以上，可运行 .ai/system/scripts/workspace.py check 辅助核验。最后告诉我实际安装路径、已完成与待完成的事项、如何打开首页，以及下一次接着工作的指令。"""

put("README.txt",f"""Workspace Starter 1.0.1  |  工作区根目录

已看到 00_HOME.md 和 AGENTS.md 时，无需再次安装。用能读写本地文件的助手打开本目录，复制下面这段话。

{prompt}

离线指南在 03_Resources/Workspace_Guide/Workspace_Manual.html。
下次接续可说「请按根协议读取当前重点和项目事实，核对上次的下一步，接着工作」。""")

readme = f"""Workspace Starter 1.0.1  |  离线安装与配置

方法一    让 AI 完成安装与首次配置（推荐）

先解压外层 ZIP，保留内层 Workspace.zip。用 Codex 等能操作本地文件的助手打开本 README.txt 所在的文件夹。
最简单的方式是直接发送这一句

请阅读当前目录 README.txt，执行其中的「AI 安装配置提示词」，帮我完成安装、首次配置和验收。

也可以把下面两条分隔线之间的完整提示词复制给助手。

──────── AI 安装配置提示词 · 开始 ────────
{install_prompt}
──────── AI 安装配置提示词 · 结束 ────────

方法二    自己安装

AI 已经完成安装时可跳过本节。保留安装脚本与 Workspace.zip 在同一目录，按系统选择一种方式。

Windows 10/11    双击 Start-Windows.cmd（使用自带 Windows PowerShell 5.1）。
macOS            双击 Start-Mac.command。若系统限制脚本，直接采用下方通用方式。
Linux            在解压目录打开终端，运行 sh install.sh。
其他平台          用能保留点号文件夹的解压工具，将内层 Workspace.zip 解压到一个专用的新文件夹。

启动脚本默认新建个人主目录下的 Workspace。已有同名路径时停止，不升级、不合并。
自选路径示例（目标目录必须尚不存在）
  Windows PowerShell     .\\Start-Windows.cmd "E:\\Study Space"
  macOS / Linux          sh install.sh "$HOME/Study Space"
安装前核对内包 SHA-256。脚本内置完整性检查，仅用于检测传输错误。失败时检查磁盘空间和权限，保留未完成目录供检查，重试请选择新位置。
macOS / Linux 脚本需要 sh、SHA-256 工具，以及 unzip、ditto、python3、bsdtar 之一。无须管理员权限，无联网下载。
手动解压后确认根目录能看到 00_HOME.md 和 AGENTS.md，并保留 .ai、.dashboard 和空目录。macOS 用 Command + Shift + . 显示隐藏文件，Linux 文件管理器通常用 Ctrl + H。

已安装或切换目录后    只做首次配置
可双击新工作区内的 03_Resources/Workspace_Guide/Workspace_Manual.html 查看离线指南。
用 Codex 或能读写本地文件的助手打开新工作区根目录。复制以下文字开始。

{prompt}

随后查看 00_HOME.md。配置不要求姓名或账号。没有 AI 时可按手册自行维护。
本包仅提供工作台。聊天命名、长期记忆读取、周期汇总等需要支持相应操作的助手遵循协议。不会配置账号、自动化、系统权限、编辑器或远程服务。
请只转发原始压缩包。使用后的工作目录会包含个人资料。98_Restricted 仅表示协作约定，不提供加密功能。"""
