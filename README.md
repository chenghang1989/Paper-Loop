# Paper Loop for Codex

Paper Loop 是一个面向经济学、金融学论文写作与实证研究的 Codex 本地插件。它不是单纯的写作提示词集合，而是一套围绕“选题形成、文献新颖性判断、数据管线、论文写作、审稿式复盘、分轮迭代”的研究工作流。

它的核心目标是把论文推进过程变成一组可追踪、可复盘、可反复执行的步骤：先明确研究问题，再检查新颖性和识别可行性，然后构建证据，最后通过多轮写作和审稿式反馈把论文推向更稳定的版本。

## 适合谁使用

- 正在写经济学、金融学、管理学或相关社会科学论文的研究者。
- 需要把一个初步想法推进成可投稿论文的作者。
- 需要在 Codex 中管理论文项目、代码、数据说明、LaTeX 初稿和审稿反馈的人。
- 希望让 AI 不只是“润色文字”，而是参与选题、识别、证据、结构和迭代判断的人。

不适合的情况也很明确：如果你只需要一次性润色一段文字，Paper Loop 可能偏重；如果你的项目没有明确研究问题、数据或理论机制，它会先逼你补齐这些关键变量，而不是直接生成漂亮但空泛的论文。

## 主要能力

### 1. 初始化论文工作区

Paper Loop 可以在目标目录中创建标准论文项目结构，包括：

```text
data/
code/
latex/
latex/sections/
output/
references/
reviews/
logs/
shared/
paper-spec.md
AGENTS.md
```

其中 `paper-spec.md` 是论文的核心规格文件，记录研究问题、机制、数据、识别策略、相近文献、新颖性假设和计划输出。后续所有工作流都应优先读取并更新它。

### 2. 选题形成与批判性筛选

从一个种子话题出发，Paper Loop 会生成 2-3 个候选研究问题，并用金融与经济学论文的标准进行逆向压力测试。它会显式评估：

- 一阶重要性
- 机制可信度
- 识别或模型可行性
- 发表潜力
- 与已有文献的重叠风险
- 必须解决的红旗问题

这一步的关键不是“多给几个想法”，而是尽早淘汰没有足够贡献或证据路径的想法。

### 3. 文献新颖性检查

Paper Loop 可以围绕研究问题、机制、方法、样本和市场场景构造检索方向，识别最接近的文献，并判断你的想法到底是：

- 可以继续推进
- 需要锐化贡献
- 与已有论文高度重叠，应该转向

输出会保存在 `logs/novelty-check.md`，便于后续复盘。

### 4. 数据管线与实证规格检查

当项目进入数据和实证阶段，Paper Loop 会帮助组织变量构造、合并、诊断、回归脚本和输出表格。对于回归或识别设计，它要求通过规格检查，尤其关注交互项、DID、固定效应、控制变量和下阶项遗漏等常见错误。

核心原则是：代码不仅要能跑，还要能解释为什么这个规格是合理的。

### 5. 写作轮次与审稿式复盘

Paper Loop 支持一轮或多轮写作迭代。每一轮通常包括：

1. 读取 `paper-spec.md` 和当前项目计划。
2. 修改论文结构、段落、结果解释或证据呈现。
3. 生成独立审稿视角的反馈。
4. 汇总本轮分数、主要问题和下一轮优先级。
5. 更新 `reviews/scoreboard.md`。

这让论文推进从“反复让 AI 改文”变成“有记录、有分数、有阻塞项的迭代过程”。

### 6. Referee Report 辅助

对于外部论文、PDF 或手稿，Paper Loop 可以辅助生成结构化 referee report，包括主要问题、次要问题、可执行修改建议和总体推荐。

## 安装要求

当前安装脚本主要面向 macOS。

基础要求：

- macOS
- 已安装 Codex
- `python3` 可在命令行中使用
- `git` 可在命令行中使用

可选但推荐：

- LaTeX / Tectonic / MacTeX：用于编译论文。
- Zotero：用于本地文献管理和引用辅助。
- `zip` 与 `ditto`：用于重新构建分发包。macOS 通常自带。

## 快速安装

从 GitHub 克隆仓库：

```bash
git clone https://github.com/chenghang1989/Paper-Loop.git
cd Paper-Loop
```

运行安装脚本：

```bash
chmod +x install/install-plugin.sh
./install/install-plugin.sh
```

安装脚本会执行以下操作：

- 将插件复制到 `~/plugins/paper-loop`
- 创建或更新 `~/.agents/plugins/marketplace.json`
- 如果本地已经存在旧版本 `~/plugins/paper-loop`，会先创建备份
- 只更新 `paper-loop` 这一项，不删除其他本地插件

安装完成后，重启 Codex，让它重新发现本地插件和技能。

## 从分发包安装

如果你使用的是 `dist/paper-loop-codex-macos.zip`：

```bash
unzip dist/paper-loop-codex-macos.zip
cd paper-loop-codex-macos
chmod +x install-plugin.sh
./install-plugin.sh
```

安装完成后同样需要重启 Codex。

## 重新构建分发包

开发者可以在仓库根目录运行：

```bash
./scripts/build-distribution.sh
```

构建结果会写入：

```text
dist/paper-loop-codex-macos.zip
```

构建脚本会打包 `.codex-plugin` 与 `codex/` 目录，并附带安装脚本和安装说明。

## 基本使用方法

Paper Loop 在 Codex 中以自然语言触发，不需要使用旧式 slash command。你可以在目标论文目录中直接对 Codex 说：

```text
用 Paper Loop 初始化这个论文工作区。
```

或：

```text
我想研究“绿色债券发行对企业融资约束的影响”，帮我做 idea formation。
```

常用任务示例：

```text
对这个选题做 novelty check，重点看近五年金融学和公司金融文献。
```

```text
基于 paper-spec.md，帮我规划数据管线并检查识别设计是否合理。
```

```text
运行一轮 write round，重点改 introduction 和 empirical strategy。
```

```text
运行 full loop，最多四轮；如果分数停滞就先更新 PROJECT_PLAN.md。
```

```text
读取 reviews/scoreboard.md，告诉我当前论文最主要的阻塞项。
```

```text
根据这篇 PDF 写一份 referee report。
```

## 推荐工作流

### 第一步：初始化项目

进入你的论文目录：

```bash
cd /path/to/your-paper
```

在 Codex 中请求：

```text
用 Paper Loop 初始化当前目录。
```

初始化后，优先补全 `paper-spec.md`。如果信息还不完整，至少先写清：

- 研究问题
- 核心机制
- 数据来源
- 识别策略或理论模型
- 最接近的 3-5 篇论文
- 目标期刊或写作语言

### 第二步：形成和筛选选题

如果你只有一个方向，没有清晰问题：

```text
基于这个主题做 idea formation，并严格指出每个想法的红旗问题。
```

选题阶段不要急着写 introduction。真正决定项目上限的是问题重要性、机制差异、识别可信度和与已有文献的距离。

### 第三步：做新颖性检查

```text
基于 paper-spec.md 做 novelty check，判断这个想法是 proceed、sharpen 还是 pivot。
```

如果结果显示重叠风险高，优先调整问题、机制、样本或识别策略，而不是继续润色文字。

### 第四步：建立数据和证据路径

```text
根据 paper-spec.md 规划 data pipeline，并生成第一版变量构造和回归输出清单。
```

如果 `paper-spec.md` 中设置了外部数据目录，建议维护 `data-registry.md`，只记录数据集名称、文件模式、关键变量、时间范围、频率和格式。不要让 AI 反复扫描大型原始数据目录。

### 第五步：分轮写作和复盘

```text
运行一轮 write round，目标是把 introduction 改到可投稿初稿水平。
```

每轮结束后检查：

- `reviews/round-N-scorecard.md`
- `reviews/scoreboard.md`
- `PROJECT_PLAN.md`

如果分数停滞，先改计划和证据结构，再继续加段落。

## 目录说明

```text
.codex-plugin/       Codex 插件元数据
codex/skills/        Codex 技能定义
codex/templates/     新论文项目的模板文件
codex/shared/        跨阶段交接结构
install/             本地安装脚本
scripts/             分发包构建脚本
dist/                构建后的 macOS 分发包
docs/                设计说明和比较文档
diagnostics/         诊断脚本与样例材料
```

Codex 安装脚本只打包 `.codex-plugin` 与 `codex/`。`.claude-plugin/`、`commands/`、`agents/`、`skills/`、`shared/`、`hooks/` 和 `templates/` 属于下面的 Claude Code 版本。两个版本分别维护，功能不完全相同。

## Claude Code 版本

Claude Code 版本（5.0）全部使用 Claude，不调用 Codex 或 Gemini。

### 流程

```text
/init-paper → /idea-formation → /novelty-check
  → 实证论文：/quick-test ⇄ /diagnose → /lock-spec → /data-pipeline
  → /write-round 或 /full-loop → /final-check
```

| 命令 | 作用 |
|---|---|
| `/quick-test` | 跑一个最简回归，判断核心关系是否存在，并记录这次尝试 |
| `/diagnose` | 结果不显著、符号相反或量级异常时，按数据、度量、变异、功效、设定、机制的顺序查原因 |
| `/lock-spec` | 探索结束后锁定主设定，并如实披露尝试过程 |
| `/write-round` | 起草或修改一轮，由四个独立的 Claude 审稿人审阅，并核实每条意见 |
| `/final-check` | 核对数字、全文一致性、引用和结论强度 |

探索阶段可以反复调整，但每次尝试都会写入 `logs/spec-log.md`，而且改动理由不能是“这样更显著”。

`/quick-test` 和 `/diagnose` 需要 Python 3，以及 `numpy`、`pandas`、`scipy`。

### 安装

命令和审稿人会读取插件目录中的文件，所以请作为插件安装，不要逐个复制文件。在仓库根目录运行：

```bash
claude plugin marketplace add "$PWD"
```

```bash
claude plugin install paper-loop@paper-loop-local
```

如果以前手动复制过文件到 `~/.claude/`，请先备份并移走旧的同名命令、审稿人和 skill，否则新旧版本会同时出现。

## 注意事项

### 1. 不要把 Paper Loop 当成自动投稿机器

Paper Loop 能提高论文推进效率，但不能替代研究判断。尤其是文献归纳、识别设计、计量设定、数据清洗和引用准确性，仍需要作者最终核验。

### 2. 先修问题，再修文字

如果研究问题本身不重要、机制不清楚、识别不可行，继续润色 introduction 只会制造表面进展。Paper Loop 会倾向于先指出这些结构性问题。

### 3. 谨慎处理未公开数据

不要把敏感数据、未授权数据、个人隐私数据或受合同限制的数据直接交给模型处理。建议用数据字典、变量清单、样本摘要和脱敏输出替代原始数据。

### 4. 文献和引用必须复核

AI 生成的文献关系、作者年份、期刊归属和结论摘要都需要人工核查。Paper Loop 的 novelty check 是筛查工具，不是最终文献综述。

### 5. 安装脚本会替换本地旧插件

如果 `~/plugins/paper-loop` 已存在，安装脚本会先创建形如：

```text
~/plugins/paper-loop.backup-YYYYMMDD-HHMMSS
```

的备份，再安装新版本。需要回滚时，把备份目录移回 `~/plugins/paper-loop` 即可。

### 6. 在正确目录中运行初始化

初始化论文工作区前，确认当前目录就是目标论文项目目录。不要在桌面、下载目录或包含大量无关文件的目录中直接初始化。

### 7. 保持 `paper-spec.md` 最新

`paper-spec.md` 是整个流程的上下文锚点。研究问题、数据、识别策略或目标期刊发生变化时，应优先更新它，否则后续写作和审稿反馈会基于过期假设。

## 常见问题

### 安装后 Codex 没看到插件怎么办？

先重启 Codex。若仍未出现，检查：

```bash
ls ~/plugins/paper-loop
cat ~/.agents/plugins/marketplace.json
```

确认其中包含 `paper-loop` 条目，并且路径指向 `./plugins/paper-loop`。

### 可以在 Windows 或 Linux 上使用吗？

核心技能文本可以复用，但当前安装脚本和打包流程主要按 macOS 编写，依赖 `ditto` 等 macOS 工具。其他系统需要改写安装脚本。

### 一定要用 LaTeX 吗？

不一定。Paper Loop 可以先管理 `paper-spec.md`、代码、日志、评论和 Markdown 草稿。但如果你希望完整编译论文，建议使用 LaTeX、Tectonic 或 MacTeX。

### 它会自动联网查文献吗？

取决于当前 Codex 环境是否允许联网，以及你是否启用了相应工具。即使可以联网，重要文献结论也应人工复核。

### 可以和 Zotero 配合吗？

可以。仓库本身不强制依赖 Zotero，但在本地 Codex 环境中配置 Zotero 后，可以更方便地搜索本地文献库、导出 BibTeX 和管理引用。

## 开发与维护建议

修改技能后，建议重新构建分发包：

```bash
./scripts/build-distribution.sh
```

然后重新安装：

```bash
./install/install-plugin.sh
```

若你新增了技能，应同步检查：

- `.codex-plugin/plugin.json`
- `codex/skills/<skill-name>/SKILL.md`
- `codex/skills/research-core/SKILL.md`
- `README.md`

## 许可证

当前仓库尚未包含独立的 `LICENSE` 文件。如果计划公开分发或允许他人复用，建议补充明确许可证，例如 MIT、Apache-2.0 或其他与你的目标一致的开源协议。
