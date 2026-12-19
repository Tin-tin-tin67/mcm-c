# mcm-c · 美赛 C 题建模与写作

适合准备 2027 MCM Problem C 的队伍。中文协作，英文写作。它是 Codex Skill，需要在支持技能的环境中运行。附带的 Python 脚本可以独立运行。

## 第三版 · 多轮求解与黑白学术排版

完整任务默认读 [多轮工作流程](references/iteration.md)。先写清怎样判定失败，再用基线、两轮有实质区别的改进或反证、消融、冻结方案和独立检验反复修订。保留负结果和实验记录。举例使用

> $mcm-c 分析这份题目和附件，自主多轮验证，把最初的主张、哪些证据改变了它、最后的适用范围写进记录。用黑白图、衬线字体、三线表输出中英文稿和复现材料。

学术导出脚本默认使用黑白版式，彩色图会做灰度转换。原图应使用不同线型与标记，避免转换后曲线混淆。建议安装 Times New Roman 与宋体。导出器只对可信的同级 Markdown、PNG 与 JPEG 工作。三线表使用标准 Markdown 管道表且必须有表头。表题单独写在表前。输出目录必须为空。文件更新时完整替换同名技能前先备份本地改动。

## 第二版改动

2026 C 题回放暴露了三个问题。新增 [逆问题与规则回放](references/inverse.md)，区分重建与预测、检查先验是否改变结论。新增份额校验工具，运行 python scripts/check_shares.py votes.csv --group season week --expected 2777，默认字段 id、share、p05、p95，可通过 --help 修改。只有组内所有类别份额应合计为 1 时才用。导出器支持独立一行的 <!-- page --> 分页标记，只复制明确引用的同级图片，优化 Word 表格和双语排版。只对可信 Markdown 运行。公开版不含模拟比赛源数据和论文。

## 第一次使用

下载仓库并解压，在含 SKILL.md 的目录打开 PowerShell。若已安装同名技能，先比较版本，避免覆盖本地修改。

```powershell
$base = Join-Path $HOME '.agents'
$dest = Join-Path $base 'skills/mcm-c'
if (Test-Path -LiteralPath $dest) { throw '同名技能已存在' }
New-Item -ItemType Directory -Path $dest -Force | Out-Null
Copy-Item -Path SKILL.md,agents,references,scripts,examples,requirements.txt,LICENSE -Destination $dest -Recurse
```

重启 Codex 或打开新会话，在比赛项目目录附加题目、数据字典和原始表格。可直接使用

> $mcm-c 这是 C 题题面和附件。先列出各问预测时点和可能泄漏的字段，比较两条路线后自行推进。运行 Python，生成图表、英文论文三种格式、中文对照和讲解。只在关键歧义影响结论时问我。

单项使用

- $mcm-c 用我的结果和原始表复跑摘要数字，指出哪些证据不足。
- $mcm-c 还剩 8 小时，请按剩余时间安排验证、写作和修订。
- $mcm-c 根据当前代码画数据流与建模流程图，并核实每条箭头。
- $mcm-c 只模拟评审和润色英文，保留全部原始数值。

## 能力与材料

[57 篇 C 题方法索引](references/atlas.md) 以 2021–2025 文集为样本，按年为 6、10、12、11、18 篇。另有 25 篇其他题型摘要对照。收录方法与复用问题，不含论文原件、赛题附件、原图或私人路径。索引只供检索，不能代替原文引用。

[实验指南](references/experiment.md) 涵盖外部数据、文献核实、清洗、模型推荐、Python 求解、误差与稳健性、复现。[论文指南](references/paper.md) 涵盖科研绘图、流程图、双语写作、润色和模拟评审。具体模型和图表由 Codex 按新题编写。默认自动推进，不承担选题、团队分工、提交前检查或代交。

## 运行示例

推荐 Python 3.12。温网实验只用标准库。导出时在仓库根目录运行以下命令，安装后见 [温网练习](examples/README.md)。其他建模依赖由具体题目决定。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

将示例命令的 python 换成 .\.venv\Scripts\python.exe。离线使用前先装好依赖。PDF 来自 Typst，TeX 和 Word 来自 Pandoc，分页可能不同。仅对可信的本地 Markdown 使用导出器，先检查外链与嵌入内容。不要将未公开的竞赛材料放进开源仓库。

正式参赛时查阅 [COMAP 当届规则](https://contest.comap.com/undergraduate/contests/mcm/instructions.html)。团队负责理解和核实结果。训练示例不代表官方模板或获奖承诺。

## 许可

原创仓库内容采用 [MIT](LICENSE)。第三方资料和软件各自适用其原许可。本项目与 COMAP 无隶属关系。

