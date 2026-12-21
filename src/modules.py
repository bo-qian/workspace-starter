from content import put, md, folders
import json
T = "03_Resources/Templates/"
md(T+"AGENTS.md","写作与绘图入口","遵守根 AGENTS.md。先读 WRITING_AND_PRESENTATION_RULES.md、template-manifest.json。绘图另读 Scientific_Figures/FIGURE_RULES.md。复制所需模板到目标工程再编辑。仅用自有或获许可的素材。","resource_entry",False)
md(T+"WRITING_AND_PRESENTATION_RULES.md","写作、汇报和科研绘图","""
## 1. 选择与落位
优先用户指定格式和期刊要求，尊重已有工程。新论文放项目 manuscript/YYYYMMDD_Author_Topic_Manuscript_vN.0，报告按 YYYYMMDD_署名_主题 同名建目录、TeX 与 PDF。汇报主 TeX 与 PDF 同名，日期取建稿日。署名未配置时省略该段，不能猜作者。每个工程保留 figures 和 figure_sources，绘图代码、局部依赖与轻量数据同存，记录大型数据的外部来源和复现办法。

## 2. 论文和报告
默认一个内容主 TeX。论文、报告、推导和技术说明写简短摘要，涵盖问题、方法、结果与适用条件。遵守证据强度，缺失结果不要补造。
### 2.1 学术表达
论证从科学问题、假设与方法自然推进到结果、机制和边界。定义符号和量纲，区分测量、计算与解释。论证完结即停。
### 2.2 期刊
每篇论文独立保存已确认目标期刊、稿件类型、格式来源与核实日期，再开始写作、翻译或润色。未知时保留待定，不能把局部规则推广到旧稿。
### 2.3 检查
逐项核对数值、公式、单位、术语、图文对应、引用和结论，说明未核实内容。长公式按等号和数学层次换行。
### 2.4 三线表
booktabs 三线表，整表、表头和列内容居中。两端默认各 6 pt 留白，跨行组标垂直居中。按内容分列，长文本采用居中定宽列。

## 3. 汇报
默认 Beamer，内容主文件引用独立 bimos-template.tex，标题、署名和页面都放主文件。新增章节局部插入同一主文件。检查最新 PDF 的页序、文字和溢出。

## 4. 绘图
已有轻量数据的曲线、归一化和误差图默认本地处理。完整计算另行判断。按 FIGURE_RULES.md 验收。

## 5. 构建
英文文本用 pdfLaTeX，中文和汇报用 XeLaTeX。保留编辑器已有完整构建流程，含 SyncTeX 和按需 BibTeX。清理占位符，核对缺字、引用、版本与实际渲染。初始模板仅使用通用类，编译器、宏包与字体由使用者独立安装。

## 6. 更新
仅按明确的全局请求修改主模板，复验副本、递增清单版本并写入 CHANGELOG。已建工程保留原版。单次调整只在任务副本内完成。
""","shared_rule")
md(T+"CHANGELOG.md","模板版本","1.0.0 · 通用起步版，独立的中英文文本、演示与绘图样例。","shared",True)
md(T+"Scientific_Figures/FIGURE_RULES.md","科研图件验收","""
保留原始数据、单位、列名、预处理、环境与渲染命令。按成图实际尺寸设计画布、字号与线宽。曲线用颜色和线型区分，场图标出单位、范围与色标，示意图注明方向与比例。合成示例仅示范排版。
在最终尺寸测量最紧面板的横纵轴与标签净距、编号和纵轴标题的可见中心线、各图框尺寸与边界对齐。逐图检查裁切、负号、字体、图例、数值和数据终点。使用同一数据版本导出 PNG 和矢量 PDF。
""","shared_rule")
manifest = {"version":"1.0.0","rules":"WRITING_AND_PRESENTATION_RULES.md","manuscript":{},"report":{},
            "presentation":"Presentation_LaTeX/slides.tex","figures":"Scientific_Figures/plot.py",
            "figure_rules":"Scientific_Figures/FIGURE_RULES.md","text_document_abstract_required":True,
            "figure_source_structure":["figure_sources","figures"]}
for lang in ("en","zh"):
    for kind in ("manuscript","report"):
        rel = f"Manuscript_LaTeX/{kind}_{lang}.tex"
        zh = lang=="zh"
        manifest[kind][lang] = rel
        cls = "ctexart" if zh else "article"
        title = ("论文标题" if kind=="manuscript" else "报告标题") if zh else kind.title()+" title"
        recipe = "xelatex" if zh else "pdflatex"
        sections = (["研究问题","方法","结果与讨论","结论"] if zh else ["Introduction","Methods","Results and discussion","Conclusions"]) if kind=="manuscript" else (["问题与范围","分析","结论与建议"] if zh else ["Scope","Analysis","Recommendations"])
        text = r"""
% !TeX program = ENGINE
\documentclass[12pt]{CLASS}
\usepackage{amsmath,graphicx,booktabs}
\graphicspath{{figures/}}
\title{TITLE}
\author{}
\date{}
\begin{document}
\maketitle
\begin{abstract}
% ABSTRACT
\end{abstract}
BODY
\end{document}"""
        put(T+rel,text.replace("CLASS",cls).replace("ENGINE",recipe).replace("TITLE",title)
            .replace("ABSTRACT","问题、方法、主要结果和边界" if zh else "Question, approach, findings and limits")
            .replace("BODY","\n".join("\\section{"+s+"}" for s in sections)))
put(T+"template-manifest.json",json.dumps(manifest,indent=2))
put(T+"Presentation_LaTeX/bimos-template.tex",r"""
\usepackage[UTF8]{ctex}
\usepackage{amsmath,booktabs}
\definecolor{ink}{HTML}{112B3B}
\setbeamercolor{structure}{fg=ink}
\setbeamercolor{frametitle}{fg=white,bg=ink}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}[frame number]
\graphicspath{{figures/}}
""")
put(T+"Presentation_LaTeX/slides.tex",r"""
% !TeX program = xelatex
\documentclass[aspectratio=169]{beamer}
\input{bimos-template.tex}
\title{汇报主题}
\author{}
\date{}
\begin{document}
\begin{frame}\titlepage\end{frame}
\section{研究问题}
\begin{frame}{背景与目标}
% 在此写入内容
\end{frame}
\section{结果}
\begin{frame}{结果与证据}
% 引用本工程的图件
\end{frame}
\end{document}
""")
put(T+"Scientific_Figures/plot.py",r'''
"""Copy to figure_sources/ before running. Requires matplotlib."""
from pathlib import Path
import matplotlib.pyplot as plt
src = Path(__file__).resolve().parent
if src.name != "figure_sources":
    raise SystemExit("Copy to the project figure_sources directory first.")
out = src.parent / "figures"
out.mkdir(exist_ok=True)
x = [i / 100 for i in range(101)]
fig, ax = plt.subplots(figsize=(3.54, 2.55), layout="constrained")
ax.plot(x, [v*v for v in x], color="#146654", label="Synthetic example")
ax.set(xlabel="Input (a.u.)", ylabel="Output (a.u.)")
ax.legend(frameon=False)
for ext in ("pdf","png"):
    with (out / ("example."+ext)).open("xb") as f:
        fig.savefig(f, format=ext, dpi=300)
''')
