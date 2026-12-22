# Paper Loop

Paper Loop 是一个 Claude Code 插件，用于经济学和金融学论文的研究与写作。它把一篇论文拆成可以记录、复查和重复执行的步骤：选题、查新、实证探索、锁定设定、写作、独立审稿和定稿检查。

它适合需要推进完整论文的研究者。如果只想润色一段文字，直接用 Claude 就够了。

## 流程

```text
/init-paper → /idea-formation → /novelty-check
  → 实证论文：/quick-test ⇄ /diagnose → /lock-spec → /data-pipeline
  → /write-round 或 /full-loop → /final-check
```

理论论文跳过实证探索，通常也不需要 `/data-pipeline`。

| 命令 | 作用 |
|---|---|
| `/init-paper` | 创建论文目录和核心文件 |
| `/idea-formation` | 把一个主题变成 2 到 3 个候选选题，由独立评审逐个挑战 |
| `/novelty-check` | 对照最接近的文献，结果出来后可以再查一次 |
| `/quick-test` | 跑一个最简回归，判断核心关系是否存在，并记录这次尝试 |
| `/diagnose` | 查明结果为什么不显著、符号相反或量级异常 |
| `/lock-spec` | 结束探索，锁定主设定，并披露尝试过程 |
| `/data-pipeline` | 构建最终数据、回归和表格 |
| `/write-round` | 起草或修改一轮，然后独立审稿 |
| `/full-loop` | 连续运行多轮，直到没有未解决的关键问题，或者进展停滞 |
| `/review-status` | 查看当前进度、未解决的问题和下一步 |
| `/final-check` | 核对数字、全文一致性、引用和结论强度 |
| `/referee-report` | 为别人的论文写审稿报告 |

如果短名称和其他命令重名，请使用全名，例如 `/paper-loop:quick-test`。

## 安装

需要 Claude Code。`/quick-test` 和 `/diagnose` 还需要 Python 3，以及 `numpy`、`pandas`、`scipy`。编译论文需要 LaTeX。

```bash
git clone https://github.com/chenghang1989/Paper-Loop.git
```

```bash
cd Paper-Loop
```

```bash
claude plugin marketplace add "$PWD"
```

```bash
claude plugin install paper-loop@paper-loop-local
```

安装后新开一个会话。插件直接读取这个文件夹，所以修改仓库后只需重开会话；移动或重命名文件夹后需要重新添加。

请不要把命令或审稿人逐个复制到 `~/.claude/`，它们需要读取插件目录里的其他文件。

## 开始一篇论文

1. 在论文目录中打开 Claude Code，运行 `/init-paper`。
2. 填写 `paper-spec.md`：研究问题、机制、数据、识别策略或模型、最接近的文献。还没有明确选题时，运行 `/idea-formation`。
3. 按上面的流程往下走。不确定下一步时，运行 `/review-status`。

研究问题、数据或识别策略变化时，先更新 `paper-spec.md`，后面的步骤都以它为准。

## 几条核心规则

**实证探索可以反复尝试，但要留下记录。** 每次尝试都写入 `logs/spec-log.md`，改动理由必须与估计结果无关，"这样更显著"不算理由。不显著的结果也可以锁定。

**审稿相互独立。** 每轮有四个 Claude 审稿人，各自在全新的上下文中工作，看不到以前的分数和修改说明：

| 审稿人 | 负责 |
|---|---|
| `review-a` | 问题、贡献、文献 |
| `review-b` | 写作、结构、结论是否有证据支持 |
| `review-c` | 数据、代码、计量，会重跑代码 |
| `review-d` | 模型、推导、识别逻辑、机制 |

**是否完成看问题有没有解决，不看分数。** 意见记录在 `reviews/issue-ledger.md`，从第二轮起由 `check-fixes` 独立验收修改。

## 目录

```text
.claude-plugin/   插件信息
commands/         命令
agents/           审稿人、修改检查者、选题评审
skills/           研究流程、学术写作、文献检索，以及回归脚本
shared/           各阶段文件的格式
templates/        新论文项目的模板
hooks/            LaTeX 编译检查，可选
```

前几个目录必须留在根目录，Claude Code 从那里读取它们。

LaTeX 检查默认不启用。启用方法写在 `hooks/check-latex.sh` 的开头。

## 注意

- 文献、引用、识别设计和计量结果都需要作者最终核实。
- 写作者和审稿人都是 Claude，可能有相同的盲点，不能代替同行意见。
- 不要把敏感、未授权或受合同限制的数据交给模型，可以用数据字典和脱敏样本代替。
- 审稿人使用 `opus`，`/full-loop` 的用量较大。

## 旧版本

以前的 Codex 版已停止维护，保存在 git 标签 `codex-final` 中。
