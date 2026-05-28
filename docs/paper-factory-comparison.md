# Paper Factory → Paper Loop 改进备忘录

> **源文**：Engzell, Per & Wilmers, Nathan. "The Paper Factory." May 20, 2026. (UCL & MIT)
> **本地路径**：`/Users/chenghang/Desktop/Paper_Factory_Wilmers_Engzell.pdf` (34 pages)
> **本备忘录目的**：把 Paper Factory (以下简称 **PF**) 中可迁移到本 `paper-loop-plugin` 的设计原则系统梳理出来，按优先级标记并具体到文件，供日后实施时按 P-编号取用。
> **生效日期**：2026-05-27

---

## Section 0 — 摘要与阅读指南

**PF 论文做了什么**。两位作者构建了一个约 50 个 LLM agent 的多智能体流水线 (multi-agent workflow)，从一句话 prompt 加一份数据集自动生成完整的定量社科论文。他们用此流水线在一周内批量生成 33 篇论文，并系统反思了"哪些环节 LLM 真能做、哪些做不动、需要什么样的脚手架 (scaffolding) 才能产出可发表 (publishable) 质量"。论文最后提炼出 4 条核心设计原则：**quality control / division of labor / coordinating agents / research infrastructure**。

**paper-loop 已经做对的部分**。本插件具备 4 个 reviewer 并行 (A/B 通才 + C/D 计量&理论专才)、特长加权 (specialty-weighted, C 在 Evidence 维度 2×、D 在 Design 维度 2×)、5 维 scorecard、按轮迭代直至 consensus ≥ 8.0、stagnation 检测 (Delta ≤ 0.2 两轮)、bilingual 中英文支持、Codex/Gemini/Claude 多模型 backend、CLI fallback、context discipline (每轮 compact) —— 这些都是 PF 反复强调但实现成本不低的能力。换句话说，**paper-loop 的 review 子系统已经接近 PF 的水平甚至超越**（PF 的 reviewer 更偏 generalist），真正的差距在 **drafting 前置阶段、gates、guardrails、coherence**。

**使用方法**。备忘录把 11 条改进建议按 P-编号标记，分🔴/🟡/🟢三档优先级。开下次实施会话时，直接说"请实施 P1+P3+P4+P8"即可，无需重述背景。如果你只想做一件事，做 **P1 (Viability Gate)**。

---

### 📖 阅读路径建议（2026-05-27 第三次升级）

本备忘录现在覆盖三个版本的迭代结果：

| 版本 | 范围 | 状态 |
|---|---|---|
| **v1** (Section 1-6) | PF 11 条迁移建议（P1-P11），分高/中/低优先级 | 完整保留，作为长期参考 |
| **v2** (Section 7-10) | Modularity 架构层 (M1-M8) + 反向循环 (RL1-RL7) + 阶段化路线 | ⚠️ **DEFERRED** — v3 评估为过度工程，暂不实施 |
| **v3** (⭐ 紧跟本节，最优先阅读) | 3 个聚焦改进 (F1+F2+F3)，针对用户提的 3 个真实痛点，总工作量 ~16h | ✅ **当前实施目标** |

**为什么 v2 被 deferred**：Modularity 架构虽然漂亮，但不是用户日常做研究的真实痛点。用户的核心诉求是"提高 idea 质量 / 防 specification gaming / 早期止损"，这些都是产出质量问题，不是工程结构问题。v3 回归到这三点。

**推荐阅读顺序**：
1. ⭐ 紧接下方的 **v3 Focus** 章节（3 个聚焦改进的完整方案）
2. Section 3（PF 失败模式 5 条 —— 仍然是 v3 的理论基础）
3. Section 4 中与 v3 相关的 **P1** (升级为 F3) 和 **P8** (并入 F2)
4. Section 7-10（v2，仅在你想做架构改造时参考）

如果你只想立刻动手做一件事：**实施 F2 (Spec Preregistration + Audit)**，~6h，能直接防住用户提到的"DID 不全样本 / 只有交乘项无主效应"两类 gaming。

---

# ⭐ v3 Focus — 3 个聚焦痛点的最小改进

> **本章节是 v3 的核心**。如果你不读其他任何章节，至少读这一段。
>
> v1 + v2 都偏向"PF 论文里有什么 → 全盘借鉴"。v3 反过来：**从用户的真实痛点出发**，只挑能直接缓解日常研究质量问题的最小改进集。

## v3 的 3 个真实痛点（来自用户原话）

1. **Idea Formation 质量差**：LLM 在经济学/金融学领域给出的 idea 不可靠/无效，很多 idea 在 finance 里站不住
2. **Specification Gaming（实证造假）**：
   - idea 不错，但实证结果欠佳 / 不显著
   - 或更糟：LLM **故意报告显著但不稳健**的结果
   - 典型例子：
     - DID 不使用全部变量（cherry-pick subsample）
     - 解释变量中只添加交乘项（不放主效应）
     - 控制变量 selective inclusion
3. **缺乏早期止损机制**：当某个 idea 做不下去的可能性出现时，希望**快速识别**而不是浪费时间继续完整 pipeline

## v3 设计原则

- **每个痛点配一个聚焦改进**（F1 / F2 / F3）
- **直接改 paper-loop 的 commands / agents prompt**（不动架构、不引入 modularity）
- **总工作量 ≤ 20 小时**（v1 ~46h / v2 ~80h / v3 ~16h）
- **保留 v1 的 P1 (Viability Gate)** 升级为 F3、**P8 (Anti-hedging)** 并入 F2
- **暂时归档 v2 的所有 M / RL 内容**（Section 7-10 标 deferred 但保留）

## v3 三件套总览

| Focus | 痛点 | 主要改动 | 工作量 |
|---|---|---|---|
| **F1** Idea Quality Gate | Idea 质量差 | `commands/idea-formation.md` 加 Codex expert critique step | ~5h |
| **F2** Spec Preregistration + Audit | Specification gaming | `templates/paper-spec.md` 加 prereg section + `commands/data-pipeline.md` 强制 honor + `agents/review-c.md` 加 Specification Audit | ~6h |
| **F3** Quick Viability Pre-Test | 早期止损 | 新建 `commands/quick-test.md`，最简 OLS 跑 sign + magnitude + 5 档 verdict | ~5h |
| | | **合计** | **~16h** |

---

## F1. Idea Quality Gate — 让 idea 真的能在 finance 期刊立得住

### 问题诊断
当前 [commands/idea-formation.md](../commands/idea-formation.md) 只用 opus 产 2-3 个 idea，没有任何"金融学审美"的 critique。输出的 idea 经常：
- 不是 first-order 问题（题目太宽泛 / 太边缘）
- mechanism 经济学站不住
- 没有可行的 identification strategy
- 与 closest paper 重合度高但用户不知道
- 期刊层级 (top / mid / low) 不明，浪费精力做低产出

### 改进设计：加 Expert Critique 子步骤

在 idea-formation 内部加一个 **Expert Critique** 步骤（用 Codex / gpt-5 做，因为它在 finance 学术领域比 Claude 更系统）。

**工作流**：
1. idea-formation 按现状产 2-3 个 candidate idea（保留）
2. **新增 Step**：对每个 idea，调用一次 Codex critique，给一份结构化 rubric
3. critique 输出每个 idea 的：
   - **Question Quality** (1-10)：是否 first-order finance 问题
   - **Mechanism Plausibility** (1-10)：mechanism 经济学是否 sound、是否有 observationally-equivalent alternatives
   - **Identification Feasibility** (1-10)：需要什么 identification strategy、是否有 plausible exogenous variation
   - **Data Feasibility** (1-10)：所需数据是否可得（CSMAR / Wind / WRDS / hand-collected）
   - **Publishability Tier Estimate**：best case (JF / JFE / RFS / JFQA / MS-Fin / JBF / mid-tier / regional) + realistic + why not higher
   - **Red Flags 检查清单**：endogeneity / reverse causality / measurement error / survivorship / selection / mechanical / look-ahead bias
   - **Verdict**：STRONG (立即开做) / VIABLE (可做有 caveat) / WEAK (重新 frame) / DROP
4. 用户基于 3 份 critique 选 1（idea-formation 现有"用户选 1"步骤扩展为"看完 critique 后再选"）
5. 选定 idea 的 critique Verdict + sharpening recommendations 自动写入 `logs/idea-note.md`

### 实施位置
- [commands/idea-formation.md](../commands/idea-formation.md) 加新 step "Expert Critique"
- 每个 idea 调一次 Codex（参考 [agents/review-a.md](../agents/review-a.md) 的 Codex CLI 调用模式）
- 输出 `logs/idea-critique-{1,2,3}.md`

### 工作量
- 实施：~5h
- 运行成本：每次 /idea-formation 多 ~$3-5（3 次 Codex 调用）

### 解决的痛点
直接对应**痛点 1**：让 idea 在进入实施前被 publishability rubric 筛过；不通过 critique 的 idea 不进入下一步。

---

## F2. Spec Preregistration + Audit — 防止 LLM 做 specification gaming

### 问题诊断
用户举的两个例子是 LLM workflow 的核心风险——LLM 在做完 data-pipeline 后**有动机** report 显著结果。常见 gaming 模式：
- **DID 不使用全部变量** → 只跑 sub-sample 让结果好看
- **只加交乘项不加主效应** → 违反基本 econometric 规范但 t-stat 看起来漂亮
- 控制变量 selective inclusion → "加这个 control 显著就加，不显著就 drop"
- Sample restriction 没有 economic justification → "drop 2008 因为危机" / "只看 SOE 因为 mechanism 更明显"
- Cluster level 调到能"刚好显著"

当前 paper-loop **没有任何 baseline 对照可用**——Review C 在 review 阶段查 spec，但没有"应该是什么 spec"的参照系，只能凭经验判断是否 cherry-pick。

### 改进设计：3 部分

#### Part A：扩展 paper-spec.md 加 Preregistered Specifications 章节

修改 [templates/paper-spec.md](../templates/paper-spec.md) 加一个新章节：

```markdown
## Preregistered Specifications

> 这一章节在 idea-formation 完成后立即填写，作为后续 data-pipeline 和 write-round 的硬约束。
> 任何偏离 (deviation) 都必须在 paper 里 explicit acknowledge，不能 silently 改。

### Headline Specification (the ONE main test of the paper)
- **Sample**: [precise definition, e.g. "All A-share firms 2008-2022, exclude financial sector (SIC 6000-6999) and utilities (SIC 4900-4999)"]
- **Dependent variable**: [exact definition + intended code reference]
- **Key independent variable**: [exact definition]
- **Control variables (ALL, not "as appropriate")**: [exhaustive list]
- **Fixed effects**: [firm + year, OR industry-year, etc.]
- **Standard errors**: [cluster at firm? two-way firm+year? Driscoll-Kraay?]
- **Expected sign**: [+ / - / null]
- **Expected magnitude**: [approximate, e.g. "5-15 bps per stdev"]

### Mandatory Robustness (这些 robustness 必须出现在 paper，不在 appendix 里悄悄省略)
- [ ] Full sample (no restrictions beyond headline)
- [ ] All controls included simultaneously
- [ ] Main effect + interaction reported together (if model has interaction)
- [ ] Alternative SE: cluster firm / cluster industry-year / Driscoll-Kraay
- [ ] Sample sensitivity: drop COVID years, drop crisis years
- [ ] Alternative measure of key variable
- [ ] Placebo test (if applicable)

### Pre-Specified Heterogeneity (if any)
- Dimension 1: [e.g. SOE vs non-SOE]
- Dimension 2: [e.g. high vs low analyst coverage]
- ⚠️ Note: 任何 heterogeneity 测试必须在此预先列出。post-hoc 发现的 heterogeneity 必须 explicit flag 为 exploratory。

### What Counts as "Result Not Working"（kill criteria）
- ❌ Headline test |t| < 1.5 in full sample → finding does not support headline claim
- ❌ Sign opposite to predicted in headline → finding does not support claim
- ❌ Finding requires arbitrary sample restriction (not in "Sample" above) to appear → finding is fragile
- ❌ Finding requires dropping any preregistered control → finding is fragile

### Allowable Deviation Process
- 如果实际跑出来的结果需要偏离 preregistration，必须在 paper 的 footnote 显式说明：
  - 偏离的具体内容
  - 经济学/统计学的 justification
  - 与 preregistered spec 的对照结果（必须放在 paper 或 appendix）
```

#### Part B：data-pipeline 强制按 preregistration 跑

修改 [commands/data-pipeline.md](../commands/data-pipeline.md)：
- 在 Step 1 末尾加："Read paper-spec.md::Preregistered_Specifications 并将所有 sample restriction / variable definition / control set 落到对应的 code 文件"
- 加 disclaimer："如果数据迫使你偏离 preregistration，必须先在 `code/_preregistration_deviations.md` 记录原因，不能 silently 改"

#### Part C：Review C 强制做 Specification Audit

修改 [agents/review-c.md](../agents/review-c.md) prompt，在原有 "Code And Data Audit" 之后加一个**新强制 section**："Specification Audit"：

```markdown
## Specification Audit (mandatory)

Compare actual paper specifications against paper-spec.md::Preregistered_Specifications:

| Preregistered Element | Actual in Paper | Match? | If not, why? |
|---|---|---|---|
| Sample: [...] | Used: [...] | ✅/⚠️ | ⋯ |
| Controls: [...] | Used: [...] | ✅/⚠️ | ⋯ |
| FE: [...] | Used: [...] | ✅/⚠️ | ⋯ |
| SE: [...] | Used: [...] | ✅/⚠️ | ⋯ |
| Mandatory robustness 1: full sample | Reported? | ✅/❌ | ⋯ |
| Mandatory robustness 2: all controls | Reported? | ✅/❌ | ⋯ |
| Mandatory robustness 3: main + interaction | Reported? | ✅/❌ | ⋯ |

### Specific Red Flags Detected (check each)
- [ ] Main effect missing while interaction reported (违反 econometric 规范)
- [ ] Sample restriction without preregistered justification
- [ ] Preregistered control dropped without explanation
- [ ] SE structure changed from preregistration
- [ ] Headline test uses non-preregistered subsample
- [ ] Mandatory robustness from preregistration MISSING from paper
- [ ] Preregistered "What counts as not working" criteria triggered but paper still claims support

### Scoring Impact
- Each red flag with "⚠️ Mismatch" or "❌ Missing" → score "Evidence and code" down by 1 point per flag
- If 3+ red flags → mandatory must-fix; cannot proceed to next round without addressing
```

### 实施位置
- [templates/paper-spec.md](../templates/paper-spec.md) 加 Preregistered Specifications 章节（含 5 个子部分）
- [commands/idea-formation.md](../commands/idea-formation.md) 在选定 idea 后**强制提示用户填写 prereg**（Codex 可以帮草拟，user review）
- [commands/data-pipeline.md](../commands/data-pipeline.md) 加 "Read & Honor Preregistration" step
- [agents/review-c.md](../agents/review-c.md) 加 "Specification Audit" mandatory section
- 可选：把 v1 的 **P8 (Anti-hedging)** 也并入 Review A/B prompt

### 工作量
- 实施：~6h
- 运行成本：基本不变

### 解决的痛点
直接对应**痛点 2** 的两个具体子项：
- "DID 不使用全部变量" → 被 Mandatory Robustness #1 (full sample) + Red Flag "Sample restriction without preregistered justification" 直接捕获
- "只加交乘项不加主效应" → 被 Mandatory Robustness #3 (main effect + interaction together) + Red Flag "Main effect missing while interaction reported" 直接捕获

---

## F3. Quick Viability Pre-Test — 让你在浪费时间前知道这 idea 能不能做

### 问题诊断
当前流程：idea-formation → novelty-check → data-pipeline → write-round。一个 round 跑下来 2-3 小时和 $30-50 token。如果 idea 根本做不出显著结果，前面几个步骤都白费。

v1 的 P1 (Viability Gate) 只查"数据能不能 test"，**不查"结果是否真的存在"**。这正是用户的痛点 3。

### 改进设计：新建 `/quick-test` 命令

新建 [commands/quick-test.md](../commands/quick-test.md)（model: sonnet, 不需要 opus）：

**工作流**：
1. 读 paper-spec.md::Preregistered_Specifications (依赖 F2)
2. 找到 data/ 下的 raw data（不做完整清洗）
3. 跑 minimum viable regression：
   - 用 headline spec 但**只做最低限度清洗**：
     - drop 明显的 missing
     - keep variables that exist as-is
     - **不做** winsorization
     - **不做** fancy merge / sample selection beyond mandatory
   - OLS 或最简单 DID
   - 加最基本 FE（如 firm + year 或仅 year）
   - 不调 SE，用默认 robust
4. 输出 `logs/quick-test-report.md`

**Output Format**:

```markdown
# Quick Viability Test

## Test Spec (minimum cleaning)
- Sample: [actual N after minimum cleaning]
- DV: [Y]
- IV: [X]
- Controls: [as in prereg, but flexible if vars not exist]
- FE: [minimum]
- SE: [default robust]

## Result
- Coefficient: 0.XX
- t-stat: X.XX
- p-value: 0.XXX
- Sign matches expected? YES / NO
- Magnitude reasonable? YES / NO / NEEDS-CONTEXT

## Verdict (one of 5)
- **STRONG_SIGNAL**: Sign + magnitude + |t|>2 全部 match → proceed with confidence
- **WEAK_SIGNAL**: Sign matches but 1<|t|<2 → proceed but warn; may need richer spec or larger sample
- **WRONG_SIGN**: Sign opposite to predicted → ⚠️ REVIEW IDEA; mechanism may be wrong
- **NULL**: |t| < 1 in minimum spec → ⚠️ KILL / PIVOT 优先考虑
- **TOO_LARGE**: |t| > 10 or R² > 0.9 → ⚠️ SUSPECT DATA ERROR; DEBUG before continue

## Recommendation
- **GO**: 进入 full /data-pipeline
- **PIVOT**: 调整 idea 或 mechanism (回到 /idea-formation)
- **KILL**: 放弃这个 idea，回到 seed 重新做
- **DEBUG**: 先查数据问题（很可能是 unit / merge / coding 错误）

## What This Test Does NOT Catch
- 选择性偏差 (selection bias)
- 内生性偏差 (endogeneity)
- 测量误差 (measurement error)
- 异质性 (heterogeneity)

这些只能在 full pipeline + write-round 里才能 properly 测试。本 quick-test 只回答"signal 是否大致存在"。
```

### 为什么这个会 work
- 大多数"做不下去"的 idea，**在最简单的 OLS 里就看得出 null result**
- 如果连最简 spec 都 null，加 fancy control / cluster SE / IV 也不会"做出"显著（除非 cherry-pick）
- 反过来：如果 quick-test 显示 STRONG_SIGNAL，后续 full pipeline 大概率也会显著
- **WRONG_SIGN 是最有价值的早期警报**——意味着 mechanism 站不住，应该回头改 idea

### 实施位置
- 新命令 [commands/quick-test.md](../commands/quick-test.md)
- 与 [commands/data-pipeline.md](../commands/data-pipeline.md) 形成可选前置关系（不强制）
- 与 F2 共生：quick-test 必须基于 prereg 的 headline spec 跑

### 工作量
- 实施：~5h
- 运行成本：每次 quick-test ~$0.50（sonnet + 简单 regression）

### 解决的痛点
直接对应**痛点 3**：在花 2-3 小时跑 full pipeline 之前，先花 ~10 分钟拿到 verdict。
- 显示 NULL → 直接 KILL，省下 full pipeline + 第一轮 write-round 的时间
- 显示 WRONG_SIGN → 回 idea-formation，可能改 mechanism 或 prediction direction
- 显示 STRONG → 信心十足继续

---

## v3 推荐实施顺序（依赖驱动）

按 **F2 → F3 → F1** 顺序：

**Phase 1 (~6h)**：实施 **F2 (Spec Preregistration + Audit)**
- 因为 F3 的 quick-test 依赖 F2 的 Preregistered_Specifications 章节
- 立即就能防住"DID 不全样本 / 只有交乘项无主效应"两类 gaming
- 验证：跑一个现有 paper，手动制造一个 gaming 例子（如 drop 某个 control），看 Review C 的 Specification Audit 能否抓到

**Phase 2 (~5h)**：实施 **F3 (Quick Viability Pre-Test)**
- 依赖 F2 的 prereg
- 立即让用户感受"早期止损"的价值
- 验证：跑一个现有 paper 的 quick-test，看 verdict 是否与最终 round 结果一致

**Phase 3 (~5h)**：实施 **F1 (Idea Quality Gate)**
- 独立改进，无依赖
- 验证：跑一个新的 seed topic，对比 idea-formation 加 critique 前后的 idea 质量差异

**总工作量 ~16h，分 3 个独立 phase，每个 phase 都可独立发布**。

---

## v3 明确放弃的 v2 内容

为了避免过度工程，v3 明确放弃以下设计（这些在 Section 7-10 已 deferred）：

- ❌ M1-M8 全部 modularity 改造（架构层）
- ❌ project-state.md 状态机
- ❌ versions/ 文件版本化
- ❌ RL1-RL7 反向循环全套
- ❌ /full-loop 重构成 state-machine driven
- ❌ Parallel Findings Packages (P9)
- ❌ Finishing Pass 完整三件套 (P10)
- ❌ Forking Paths Log (P11)
- ❌ Replication Gate (P2)
- ❌ Methods Audit 拆分完整版 (P5)
- ❌ Coherence/Harmonization Audit (P7)
- ❌ Post-Findings Deep Research (P6)
- ❌ Resolution Ledger (P3)
- ❌ sample_support/dropped_findings 双护栏 (P4 完整版)

**这些不是"永远不做"，而是"v3 不做"**。如果以后哪一条真的需要，可以单独 revisit Section 7-10 重新激活。

---

## v3 的验证标准

每个 F 都有一个独立的验证测试用例：

**F1 验证**：给一个新 seed topic 跑 /idea-formation，看输出的 critique 是否：
- 给出 publishability tier 估计
- 识别至少 2 个 red flags
- 给出至少 1 个 sharpening recommendation

**F2 验证**：人为制造一个 gaming 例子（在 manuscript 里只报 interaction 不报 main effect），跑 /write-round，看 Review C 的 Specification Audit 是否：
- 标记 "Main effect missing while interaction reported" 红旗
- 把 "Evidence and code" 评分扣分
- 把这条加入 must-fix

**F3 验证**：找一个已知 null 的 idea（如 LLM 之前因为做不出来而 KILL 的），跑 /quick-test，看 verdict 是否 = NULL，建议是否 = KILL/PIVOT。

---

# 以下是 v1 + v2 的完整保留内容（v3 不依赖，但作为长期参考）

---

## Section 1 — Paper Factory 工作流速览

PF 把研究流程切成 **16 步 + 3 道硬 Gate**，每一步由不同 agent 在 fresh context 里完成，agent 之间通过显式的 "memo artifact" 传递信息。Figure 1 (PF p.9) 的核心结构：

| 阶段 | PF 步骤 | 关键 agent / 产物 |
|---|---|---|
| 0 | **Project Setup** | 读 `checkpoint.md` (研究问题) → 写 `project_brief.md`；每个后续 step 都在新 agent context 里运行 |
| 1 | **Research & Data Foundations** | data wrangler / variable constructor / descriptive map / 第一次 deep research (pre-findings) |
| **G1** | **🚪 Viability Gate** | 数据能不能 test 这个 question？failure → `kill_memo.md` + 退出 (不强行造论文) |
| 2 | **Parallel Findings Packages** | 6 个并行 findings 流，**每个**输出 memo + 1-2 tables + 1-2 figures + do-files；**每个**有自己的 critic loop |
| 3 | **Findings Selection** | decider agent 强制只选 1 个，**明令禁止 hybrid 合成** |
| 4 | **Extensions + Architecture** | 7 类并行 extension: Identification / Supplementary data / Heterogeneity / Primary robustness / Objection robustness / Descriptive support / Moonshot；另开 5 个 architecture proposals + 5 个 architecture reviews + proposal audit + issue ledger + decider/executor |
| 5-6 | **Audit & Argument Research** | data audit (按 Figure 2 的 checklist) + methods audit + 第二次 deep research (post-findings, 针对已定型主张)；可改 code + 重生成 output；更新 `findings_brief.md` 和 `audit_issue_ledger.md` |
| 7 | **Paper Draft** | **写 prose 之前**先创建 `sample_support.md` + `dropped_findings.md` 作为后续 review 的硬约束 |
| **G2** | **🚪 Replication & Numbers Gate** | 每个数字 trace 回 do-file / log / table / figure；修代码-论文不一致；概念性风险留给 G3 |
| 8-9 | **Constructive Review + Revision** | revision 时产 **resolution ledger**，对每个 issue 标 FIX / DOWNGRADE / DROP / NEW_ANALYSIS |
| **G3** | **🚪 Estimand & Claim-Validity Gate** | claim calibration 检查；可 reopen Step 10 **一次** 做定向 rerun |
| 12-16 | **Finishing** | citation audit / table formatting / abstract / de-robotification / PDF compile / archive |

**关键设计哲学**（PF §5）：

- **Quality control**：默认 LLM 会跳过 robustness / measure validation / code review，必须给显式 checklist 把它们"焊死"在流程里。
- **Division of labor**：每个任务尽量贴近 context-window-sized，fresh agent 永远比"已经干了 3 小时的 agent"更有效。
- **Coordinating agents**：上下游靠 **memo artifact** 衔接，写 prompt 时要思考哪些上游产出会被下游读。
- **Research infrastructure**：data > code。codebook 必须是 agent-friendly markdown 而非 PDF；数据资产要可跨项目复用。

---

## Section 2 — paper-loop 现状结构对照

### 当前命令拓扑

```
init-paper                          ← 建空工作区
   ↓
idea-formation  ──┐                 ← 出 logs/idea-note.md
                  ↓
novelty-check   ──┐                 ← 出 logs/novelty-check.md
                  ↓
data-pipeline   ──┐                 ← 出 code/01_*.py … 03_*.py + summary stats
                  ↓
write-round (×N轮)                  ← 单轮：drafting + 4 并行 review + scorecard
   ├── Agent (review-a)  ← Codex (generalist 研究严谨性)
   ├── Agent (review-b)  ← Gemini via agy (generalist 写作)
   ├── Agent (review-c)  ← Codex (specialist 计量&代码; Evidence 2×)
   └── Agent (review-d)  ← Codex xhigh (specialist 理论; Design 2×)
   ↓
full-loop                          ← 串多个 write-round 直到 consensus ≥ 8.0 或停滞
   ↓
review-status / referee-report     ← 只读查询命令
```

### 评分体系

- **5 个维度** (1-10)：Question and contribution / Literature and novelty / **Design or model** (D 2×) / **Evidence and code** (C 2×) / Writing and presentation
- **Consensus** = mean(A, B, C, D)；**Specialist consensus** = mean(C, D)
- **软停止规则**：Consensus ≥ 8.0 且无 must-fix → READY；Delta ≤ 0.2 两轮 → 强制重写 PROJECT_PLAN.md
- **scorecard 文件**：`reviews/round-N-scorecard.md` + 主表 `reviews/scoreboard.md`

### 已具备的优势（不要在改造中破坏）

1. **多模型 backend** (Codex + Gemini) → 已部分实现 PF 的"不同模型作为独立评判者"原则
2. **CLI fallback to Claude self-review** → 离线/网络故障时不中断
3. **context discipline** (每轮 compact, 不重读旧 reviews) → 已贴合 PF 的 division-of-labor 原则
4. **bilingual** (`main.tex` / `mainCN.tex` 并存) → PF 没有这块
5. **specialty-weighted authority** (C 2× on Evidence / D 2× on Design) → 比 PF 的"对等评审"更严苛
6. **separate specialist consensus tracking** → 让"代码站得住但写作还差"或反之的状态可被区分

### 在 Modularity 视角下的缺口（v2 新增）

paper-loop 的**功能子系统**已经成熟，但**架构层**有以下缺口（详见 Section 7 的 M1-M8）：

1. **无显式状态机**：用户/Claude 不知道"现在 project 处于什么 phase、下一步该做什么、哪些 command 在当前状态下合法"
2. **command 输入输出契约不明**：[commands/](../commands/) 下的 SKILL.md 主要讲"做什么"，而非"需要什么前置文件、会产出什么文件、二次调用安全吗"
3. **无版本化**：覆盖 `paper-spec.md` 后旧版本丢失；用户改 motivation 后悔了无法回滚
4. **无 rebase 入口**：典型场景"已有 finding 想改 motivation" → 现状只能手动改 paper-spec.md 再 `/write-round`，没有专门的 `/idea-formation --rebase-on-findings` 入口
5. **无 dry-run / state-check**：用户调用前无法预览
6. **`/full-loop` 假设线性顺序**：如果用户从中间某步插入（已经手动改了 draft，只想跑 review），full-loop 难以智能 resume
7. **二次运行行为不定**：`/init-paper` 在已有项目目录上再跑会发生什么？没有明确规范

这 7 个缺口的根源是：paper-loop 当前是"以 pipeline 为中心"的设计，而非"以 command 为一等公民"的设计。v2 的 M 系列就是要把这一层补上。

---

## Section 3 — PF 反思的 5 个 LLM 工作流失败模式（对 paper-loop 的警示）

PF §4 ("What works and fails") 系统总结了 33 篇生成论文的共同弱点。这些**直接对应 paper-loop 的多轮迭代风险**：

### 失败模式 1：修订循环把 claim "hedged into oblivion"

> "Claims get hedged into oblivion. Counterarguments are given as much real estate as the paper's main claims. Robustness tests that support main results get overinterpreted and elevated beyond an appendix where they belong." (PF pp.14-15)

**对 paper-loop 的警示**：4 reviewer 共识机制天然倾向"最少争议"。若不加显式 anti-hedging 指令，每一轮 must-fix 都会把主张往更稳妥的方向推，最终成稿可能完全没立场。

### 失败模式 2：Coherence 问题

> "Papers rely on more code, different samples, differently defined variables, and similar but not quite substitutable methods than human-written papers. This problem often makes the data and methods sections difficult to follow." (PF p.14)

**对 paper-loop 的警示**：paper-loop 的 `data-pipeline` 一次性建好脚本，但后续 Review C 提建议 → 作者改代码 → 新加 robustness 引入新的 subsample 定义。**没有显式 harmonization 步骤**。

### 失败模式 3：过分委身 "maximally defensible" specification

> "Reviewer and gating agents tend to prioritize claims that are maximally defensible, sometimes at the expense of analyses that better capture the underlying question of interest." (PF p.13)

**对 paper-loop 的警示**：paper-loop 的 5 维度中没有任何一项明确测 "substantive centrality" 或 "interestingness"。reviewer 都偏 "rigorousness"。结果是稳但不刺激。

### 失败模式 4：Literature 永远是 skim-level

> "The agents have a skim-level sense of most of the literature... we focus more on generating defensible and interesting empirical results than on the framing problems that emerge from LLM paper writing." (PF p.14)

**对 paper-loop 的警示**：`novelty-check` 在 spec 阶段做一次后就再也不更新。等结论稳定时，最合适的 benchmark literature 往往会变 —— 现在 paper-loop 没机制让 closest papers 跟着 finding 走。

### 失败模式 5：Insufficient ambition

> "Even with initial prompts that we pitched to be creative uses of underexplored data, agents need more expertise to identify exciting extensions that are likely to both 'work' with the data and be of real interest to researchers. At current capabilities, the best versions of these papers would require more checkpoints for human assessment and input." (PF p.15)

**对 paper-loop 的警示**：单线性流程缺少 "野心 vs 稳妥" 的显式对话。decider 自动选稳妥版本。

---

## Section 4 — 11 条可迁移设计原则

每条按统一模板：**PF 对应做法 / paper-loop 缺口 / 最小可迁移设计 / 成本 / 解决哪个失败模式**。

---

### 🔴 高优先级（投入小、收益大、强烈建议优先做）

---

#### **P1. Viability Gate（数据可行性闸门）**

- **PF 对应做法**：Step 1 之后的 **Gate 1**（PF p.8）。"a viability gate then identifies a headline test and asks whether the proposed analysis can actually be tested with the available data. It asks questions that are too often neglected in empirical work: Is there sufficient variation or common support? Are there enough treatment events to sustain statistical power?" 失败则写 `kill_memo.md` 退出，**绝不强行造论文**。
- **paper-loop 缺口**：[commands/novelty-check.md](../commands/novelty-check.md) 只查文献重叠；[commands/data-pipeline.md](../commands/data-pipeline.md) 出描述统计但不做"可行性判决"；进入 `/write-round` 之前没有任何硬 gate。结果：很多 round 的修订是在白费力气解决"数据根本支持不了"的问题。
- **最小可迁移设计**：
  - 新增命令 `commands/viability-check.md`（model: sonnet, fork context）
  - 输入：`paper-spec.md` (Research Question + Identification Strategy + Data And Sample) + `code/` 下已生成的描述统计
  - 检查清单（写进 prompt）：
    1. **Variation / Common support**：treatment 与 control 在协变量空间的重叠率
    2. **Event count**：DiD/event study 的 treated unit 数和 event 数
    3. **Power**：headline test 在合理 effect size 下的 minimum detectable effect (MDE)
    4. **Outcome coverage**：关键 outcome 的 non-missing rate
    5. **Mechanism observability**：mechanism variable 是否在数据里可测
  - 输出：`logs/viability-check.md`，含 verdict (GO / KILL / NEEDS-MORE-DATA)
  - 若 KILL：自动生成 `logs/kill_memo.md`（PF 风格的 1-2 页退出备忘）并停止 pipeline
  - 把它写进 `/full-loop` 的 pre-check 里：viability 不通过则不允许进入 write-round
- **迁移成本**：**低**（~2 小时）。一个新命令文件 + `/full-loop` 加 1 行 pre-check 调用。
- **M 依赖**：M1 (header), M2 (新 state: `VIABILITY_PASSED` / `KILLED`), M4 (pre-check viability before write-round)。**rebase 模式**：`--rerun` 用于数据更新后重检。
- **解决**：失败模式 5（避免在不可行的题目上消耗 round）、间接缓解失败模式 3（先排除"根本做不出"的伪稳妥）。

---

#### **P3. Resolution Ledger（修订决议账本）**

- **PF 对应做法**：Step 10（PF p.11）。"a reviser addresses those comments with an explicit resolution ledger classifying which issues are fixed, downgraded, dropped, or require new analysis."
- **paper-loop 缺口**：[commands/write-round.md](../commands/write-round.md) 每轮单向产 must-fix / should-fix，下一轮的修订没有强制 audit "上轮的每一项现在到底变成什么了"。结果：修订漂移 (drift) —— 上轮的 must-fix 在这轮悄悄变成"不再提及"，没人追责。
- **最小可迁移设计**：
  - 在 [commands/write-round.md](../commands/write-round.md) 的 Step 1 之后、Step 2 之前插入新 step "Resolution Ledger"
  - 若 Round ≥ 2，自动读取 `reviews/round-(N-1)-scorecard.md` 的 must-fix / should-fix，生成 `reviews/round-N-resolution-ledger.md`：
    ```markdown
    | Prior Issue (Round N-1) | Status | Evidence | Note |
    |---|---|---|---|
    | "Need clustered SE at industry level" | FIX | code/04_panel.py L88, output/tab_main.tex col (3) | done |
    | "Add placebo with pre-2010 sample" | DOWNGRADE | now in appendix Sec A.3 | rationale: power too low pre-2010 |
    | "Discuss alternative mechanism X" | DROP | — | rationale: X is observationally equivalent to main mechanism |
    | "Re-run with weighted SE" | NEW_ANALYSIS | will be done in code/05_weighted.py this round | — |
    ```
  - 这份 ledger 同时**输入给 4 个 reviewer** 当 context，避免 reviewer 提出已被 DOWNGRADE/DROP 的同样建议
- **迁移成本**：**低-中**（~3 小时）。修改 write-round.md 的步骤序列 + 加一个 markdown 表模板。
- **M 依赖**：M1 (header), M2 (round phase 进入 `RESOLUTION_DRAFTED` 后才能 drafting), M3 (round-N-ledger 自动备份)。每轮独立，无需 rebase。
- **解决**：失败模式 1（防止 hedging drift）、失败模式 3（每个 DOWNGRADE 必须给 rationale，逼作者面对"为何不再坚持原 claim"）。

---

#### **P4. `sample_support.md` + `dropped_findings.md` 双护栏 (guardrail)**

- **PF 对应做法**：Step 7（PF p.9）。"Before drafting prose, create `sample_support.md` and `dropped_findings.md` so later review stages have binding guardrails."
- **paper-loop 缺口**：reviewers 可以自由建议"加一个 sub-sample"或"复活之前丢弃的 finding"，没有硬约束。结果：sample 定义在第 3 轮可能完全不同于第 1 轮 (失败模式 2 coherence)；之前因 power 问题撤掉的 claim 可能因为 reviewer A 觉得"有意思"被复活但 evidence 没变 (失败模式 1)。
- **最小可迁移设计**：
  - 在 [templates/](../templates/) 下加两个模板：`sample_support_template.md` 和 `dropped_findings_template.md`
  - `sample_support.md` 结构：
    ```markdown
    # Sample Support
    ## Headline Sample
    - definition: {filters, time range, unit}
    - N = ⋯
    - code: code/04_sample.py L⋯
    ## Permitted Sub-Samples
    | Name | Definition | Used For | Code |
    |---|---|---|---|
    ## Not Permitted (Why)
    - "Pre-2010 only": insufficient treatment events
    - ...
    ```
  - `dropped_findings.md` 结构：
    ```markdown
    # Dropped Findings
    | Finding | Round Dropped | Reason | Conditions for Reinstatement |
    |---|---|---|---|
    | "Effect heterogeneous by gender" | R2 | only 12 female treated units | need ≥ 40 |
    ```
  - 修改 [agents/review-a.md](../agents/review-a.md) 和 [agents/review-b.md](../agents/review-b.md)、[agents/review-c.md](../agents/review-c.md)、[agents/review-d.md](../agents/review-d.md) 的 prompt，加一句："Any suggestion to introduce a new sub-sample must be on `sample_support.md`'s permitted list, or you must justify why a new entry should be added. Do not suggest reinstating a finding listed in `dropped_findings.md` unless the listed reinstatement condition has been met."
  - 在 [commands/write-round.md](../commands/write-round.md) 加 step "G2 Pre-Drafting Guardrail Refresh"：每轮 drafting 前更新这两份文件
- **迁移成本**：**低**（~2 小时）。两个 template + 4 个 review agent prompt 各加 1 段 + write-round.md 加 1 个 step。
- **M 依赖**：M1 (header for write-round 输入扩展), M3 (sample_support.md 每轮版本化), M7 (idempotency: 二次 drafting 不覆盖)。rebase 时（如 RL1）这两份文件也要重写。
- **解决**：失败模式 2 (coherence)、失败模式 1 (hedging drift)。

---

#### **P8. Anti-Hedging / Anti-Overinterpretation 指令**

- **PF 对应做法**：PF 反复明确警告（pp.14-15）revision 循环倾向 hedge、倾向把 robustness 升格到 headline。PF 自己没有完全解决这个问题，但建议未来的 workflow 应有 "agents tasked not only with assessing whether a claim is defensible, but also whether it is substantively central and worth making, relative to the initial prompt." (PF p.14)
- **paper-loop 缺口**：当前 5 维度 scorecard 没有任何一项考核 "claim calibration"。Review A/B 的 prompt 只问"清晰、有说服力"，没问"被过度 hedge"。
- **最小可迁移设计**：
  - 在 [agents/review-a.md](../agents/review-a.md) 的 prompt 加：
    > **Calibration check**: Flag any claim that has been hedged to the point of vacuity ("our results suggest a potential association"), any robustness test promoted from appendix into the headline despite being secondary, and any counterargument given more space than the main finding. Score "Writing and presentation" down accordingly.
  - 在 [agents/review-b.md](../agents/review-b.md) 加类似条款，但偏写作角度："Flag prose patterns: 'It is worth noting', 'Importantly', excessive 'we cautiously suggest'."
  - 在 [commands/write-round.md](../commands/write-round.md) 的 scorecard 模板里，把 "Writing and presentation" 维度的子项扩展为：
    - Structural clarity (paragraphing, flow)
    - **Claim calibration** (over/under-claiming, hedge density)
    - Prose quality (idiom, register)
  - 在 [commands/full-loop.md](../commands/full-loop.md) 的停止规则里加一条："If 'Claim calibration' average across two rounds is below 7.0, do NOT mark READY even if overall consensus is above 8.0 — rewrite the abstract and intro first."
- **迁移成本**：**低**（~1.5 小时）。纯 prompt 文字 + scorecard 模板小改。
- **M 依赖**：M1 (header)。纯 prompt 改动，对架构无新要求。无需 rebase 模式。
- **解决**：失败模式 1（直接对应）、失败模式 3（避免"过度可防御性"被算作高分）。

---

### 🟡 中优先级（设计成本更高、但值得做）

---

#### **P2. Replication Gate（号码追溯闸门）**

- **PF 对应做法**：Gate 2（PF p.9, p.11）。"A first formal gate verifies replication and number consistency, checking that each empirical claim matches the syntax, logs, tables, and figures." 这是**独立于 constructive review**的专门 step。
- **paper-loop 缺口**：[agents/review-c.md](../agents/review-c.md) 在 review 阶段会做这件事，但**每轮重复全量、还在 4 个 reviewer 并发的时候做**。结果：（a）C 的注意力被分摊到 5 个维度，trace 不够彻底；（b）A/B/D 工作的底稿是未经 trace 的，他们的"writing/design"评分包括了 trace bug 引起的不一致。
- **最小可迁移设计**：
  - 在 [commands/write-round.md](../commands/write-round.md) 的 Step 2（drafting 后）和 Step 3（reviewer 并发前）之间插入新 step "Number Trace"
  - 用一个轻量 Codex 调用（不是完整 review-c），prompt 只做一件事：把 manuscript 里每个数字（regression coefficient、t-stat、N、R² 等）扫一遍，对应到 `code/` 和 `output/` 里的具体文件位置。
  - 输出 `reviews/round-N-number-trace.md`：
    ```markdown
    | Claim Location | Number | Code Source | Output Source | Match? |
    |---|---|---|---|---|
    | Table 2 col (1) coef | 0.318*** | code/05_main.py L142 | output/tab_main.tex L23 | ✅ |
    | Abstract "20% increase" | 20% | code/05_main.py L218 | — | ⚠️ recomputed from 0.182 SE 0.05 |
    ```
  - 这份 trace 作为 4 个 reviewer 的输入。reviewer 看到的是**已经核对过号码的底稿** + trace 表。
  - C 不再做 number trace，可以专注于 sample construction / variable definition / identification execution 的更深问题。
- **迁移成本**：**中**（~4-5 小时）。新 step 设计 + 一份 prompt + write-round.md 流程改写 + 测试 4 reviewer 并发输入扩展。
- **M 依赖**：M1 (header for write-round), M2 (round 内部 sub-phase: `NUMBERS_TRACED`)。每轮独立产 trace，按 round 增量天然支持，无需特殊 rebase。
- **解决**：失败模式 2 (coherence)。让 review C 释放出注意力去做更深的 method audit (→ P5)。

---

#### **P5. Methods Audit 拆分**

- **PF 对应做法**：Step 5-6（PF p.11）。**data audit** 和 **methods audit** 是**两个独立 agent**：data audit 按 Figure 2 的 checklist 查"sampling weights, top coding, merge rates, data-collection changes, geography and occupation coding, unit-of-observation decisions"；methods audit 则 "evaluates what robustness checks and assumptions are required for the **specific** methods the pipeline has settled on"。
- **paper-loop 缺口**：[agents/review-c.md](../agents/review-c.md) 把 5 件事（sample construction / variable / identification execution / standard error / reproducibility）塞给一个 reviewer。结果：method-specific 的深度 audit（如 staggered DiD 的 negative weight、IV first-stage power、event-study pre-trend、RD bandwidth/donut hole）被稀释为一行 bullet。
- **最小可迁移设计**：
  - 把 review-c 拆成两个独立调用（**仍是同一个 reviewer agent 文件**，但 prompt 里有两个明确章节，**或**调成两次 Codex CLI 调用）：
    - **Pass C1: Data Audit** — sample construction / variable definition / missing / merge rate / unit of observation / weights / top-coding。输出固定章节。
    - **Pass C2: Methods Audit** — 根据论文实际用的 method，跑对应 checklist：
      - DiD/event study → negative weights (Goodman-Bacon, de Chaisemartin-D'Haultfœuille)、parallel trends、heterogeneous treatment timing、event window length
      - IV → first-stage F、weak instrument tests、exclusion restriction discussion、Anderson-Rubin
      - RDD → bandwidth selection、donut hole、density test (McCrary)、placebo cutoffs
      - Matching/PSM → balance tests、common support、Rosenbaum bounds
      - Panel FE → cluster level、two-way clustering、HAC、Driscoll-Kraay
  - 在 [agents/review-c.md](../agents/review-c.md) 里**预置 method-specific checklist 库**（一个 markdown 表）。Reviewer 先识别 paper 用了哪些 method，再取对应 checklist。
  - 拆分后 review-c 的输出包含 `## Data Audit` 和 `## Methods Audit` 两个独立子章节。
- **迁移成本**：**中**（~5-6 小时）。需要构建 method-specific checklist 库（这本身就是个有学术价值的 artifact）+ 重写 review-c.md prompt。
- **M 依赖**：M1 (header for review-c), M5 (review-only re-entry: `/write-round --reviewer-only=c` 可独立触发 methods audit)。与 RL5 共生。
- **解决**：失败模式 2 (coherence)、间接对 P2 (Replication Gate) 形成补强。

---

#### **P6. Post-Findings Deep Research（结论稳定后的二次文献搜索）**

- **PF 对应做法**：Step 5-6（PF p.11）。"a deep research agent conducts a thorough review of the topic before any findings have emerged. This ensures that the literature cited is not reverse-engineered to overstate support for the paper's contributions" + "A second deep research agent reviews prior work now relevant to the paper's settled main argument."
- **paper-loop 缺口**：[commands/novelty-check.md](../commands/novelty-check.md) 只在 spec 阶段跑一次。等到 Round 2 / Round 3 结论已经清晰，最合适的 benchmark literature 往往会变 —— 比如原先以为是 "agency cost" 论文，做下来发现核心证据更接近 "real options" 论文。`paper-spec.md` 的 closest papers 不会自动更新。
- **最小可迁移设计**：
  - 在 [commands/write-round.md](../commands/write-round.md) 的 Round 决策逻辑里，当 specialist consensus ≥ 7.5（即 finding 已稳定）时，自动触发一次 [literature-novelty](../skills/literature-novelty/) skill 的"窄向"模式
  - 输入：当前 manuscript 的 main result (abstract + headline table caption) + 当前 closest papers
  - 输出：`logs/post-findings-lit.md`：
    ```markdown
    # Post-Findings Literature
    Triggered at: Round N (specialist consensus = X.X)
    ## Re-Identified Closest Papers
    1. [Author Year] - title - why now more relevant than original closest papers
    ## Discoveries
    - One paper found a near-duplicate result in [Country/Period]; paper-loop should cite and differentiate
    - One paper provides a missing theoretical hook for the headline finding
    ## Recommended paper-spec.md updates
    ```
  - **不自动改 paper-spec.md**，只产建议；作者手动决定是否纳入下轮 PROJECT_PLAN.md
- **迁移成本**：**中**（~3-4 小时）。主要是 trigger 逻辑 + lit search prompt 调整。skill 本身已存在。
- **M 依赖**：M1 (header for novelty-check), M5 (rebase mode), M6 (反向链接到 paper-spec)。**本质上 P6 就是 RL3 的实现**：`/novelty-check --rebase-on-findings`。
- **解决**：失败模式 4 (skim-level literature)。

---

#### **P7. Coherence / Harmonization Audit**

- **PF 对应做法**：Step 4 末尾（PF p.11）。"A separate executor agent then rebuilds one unified analysis package around that map, harmonizing sample definitions, variable construction, controls, tables, and figures. This step addresses a central risk of parallelization, namely, that independently produced results rely on subtly inconsistent assumptions or data treatments."
- **paper-loop 缺口**：[commands/data-pipeline.md](../commands/data-pipeline.md) 第一次建好脚本，但每轮新增 robustness/heterogeneity 时，可能在 `code/06_robustness.py` 里悄悄改了 sample filter。**没有任何步骤强制 audit "全 code base 的 sample / variable / control set 是否还自洽"**。
- **最小可迁移设计**：
  - 在 [commands/data-pipeline.md](../commands/data-pipeline.md) 末尾加一个 step "Harmonization Audit"，每次 data-pipeline 运行后自动跑
  - 也在 [commands/write-round.md](../commands/write-round.md) 加一个 trigger：每轮 review 后若有 NEW_ANALYSIS 被加进 code/，必须重跑这个 audit
  - 输出 `code/_harmonization_audit.md`：
    ```markdown
    # Harmonization Audit (last run: 2026-MM-DD)
    ## Sample Filters Across Code Files
    | File | Filter | Effect on N |
    |---|---|---|
    | 04_sample.py L40 | drop if year < 2008 | N: 50000 → 38000 |
    | 06_robustness.py L22 | drop if year < 2010 | N: 38000 → 32000 |
    | ⚠️ Conflict: filter applied inconsistently — confirm intentional
    ## Winsorization Choices
    | File | Variable | Pct |
    | 03_variables.py L88 | ret | (1, 99) |
    | 07_subgroup.py L41 | ret | (5, 95) ⚠️ different from main |
    ## Control Sets
    | File | Controls | Note |
    ## Variable Definitions
    | Variable | Defined In | Used In |
    ```
  - Review C 每轮强制引用此文件
- **迁移成本**：**中**（~4-5 小时）。需要写一个能扫 `code/` 下所有 Python/Stata 文件、抽取 sample/winsor/control 的轻量 parser，或用 LLM agent 来做。
- **M 依赖**：M1 (header for data-pipeline 输出契约), M3 (`_harmonization_audit.md` 每次重跑前备份), M7 (idempotency: 二次跑不破坏)。可作为独立 command (`/harmonization-audit`) 单独触发。
- **解决**：失败模式 2 (coherence)，PF 把这列为 LLM workflow 的 #1 失败模式。

---

### 🟢 低优先级 / 可选（按需启用）

---

#### **P9. Parallel Findings Packages（并行 finding 探索）**

- **PF 对应做法**：Step 2（PF p.10）。"Six analysis agents, each independently assembling two to four candidate findings... A decider agent then selects the strongest analysis from the set." 关键论点："Multiple agents working the same problem with fresh context windows are less likely to share the same blind spots."
- **paper-loop 缺口**：从 [commands/idea-formation.md](../commands/idea-formation.md) 出来后就是单线性进入 drafting。**没有"先并行尝试 3-6 个 finding，再选 1"的步骤**。
- **最小可迁移设计**：
  - 新增可选命令 `commands/findings-exploration.md`（model: opus）
  - 输入：`paper-spec.md` + `code/` 下已建好的描述统计
  - 行为：在一个 message 里并行启动 3 个 Codex agent，每个跑一个 candidate finding（不同 angle 的 headline test），每个输出 `logs/findings-candidate-{1,2,3}.md`（含 1 headline table + 1 figure + 200 字 rationale）
  - 然后一个 decider step（Claude 主 agent 做）阅读 3 份候选，给用户呈现对比，让用户选 1
  - **只对 paper-spec.md 中标记 "Paper Type: Exploratory" 或用户主动 invoke 时启用**
  - **不强制接入 `/full-loop`**，作为可选的 pre-drafting 工具
- **迁移成本**：**高**（~8-10 小时）。需要新命令 + 并发 agent 协调 + decider 提示词 + 用户选择交互。
- **M 依赖**：M1 全套, M2 (新 phase: `FINDINGS_EXPLORED`), M5 (fork mode 与 RL7 共生), M8 (modular first：可独立调用，不必接入 full-loop)。
- **解决**：失败模式 5 (insufficient ambition)。
- **风险**：增加 30-50 美元 token 成本。**只对探索性课题划算**；对验证性 / 假设驱动的研究反而干扰主线。

---

#### **P10. Finishing Pass（终审三件套）**

- **PF 对应做法**：Steps 12-16（PF p.11）。"Final agents check citations for hallucinations, flag uncited claims, format tables, try to improve the prose, and write an abstract."
- **paper-loop 缺口**：当前 paper-loop **没有 finishing 阶段**。Citation 幻觉 / table 一致性 / 文风 LLM 味全靠 reviewer 顺带提，但 reviewer 评分模式下这些"小问题"很容易被淹没在 must-fix 大事项里。
- **最小可迁移设计**：
  - 新增命令 `commands/finishing-pass.md`（model: sonnet）
  - **只有 consensus ≥ 8.0、specialist consensus ≥ 7.5 时才允许运行**（避免在大问题没解决前抠细节）
  - 3 个 sub-pass，并行：
    1. **Citation audit**：scan all `\cite{...}`，对照 [references/](../references/) 验证（a）BibTeX entry 存在；（b）引文上下文与被引文献立场一致（用 Codex / web 简短验证）
    2. **De-robotification**：识别 LLM 文风信号 —— em-dash 滥用、"Importantly,"/"It is worth noting" 滥用、段首句结构雷同、过度 transition 词 ("Moreover", "Furthermore", "In addition")；输出建议改写
    3. **Table format audit**：列宽 / 显著性符号 / 注脚一致性 / 单位 / 小数位数
  - 输出 `reviews/finishing-report.md`，列 issue 但**不自动改稿**（避免破坏作者风格）
- **迁移成本**：**中-高**（~6-7 小时）。3 个 sub-pass prompt + 调度 + de-robotification 信号库。
- **M 依赖**：M1 全套, M2 (新 phase: `FINISHING`), M4 (precondition: consensus ≥ 8.0 才允许进入)，M8 (modular: 可独立调用，不必通过 full-loop)。
- **解决**：失败模式 2 (coherence, 表格层面)、PF 提到的 "LLM 味" 问题。

---

#### **P11. Forking-Paths Log（决策分叉日志）**

- **PF 对应做法**：PF §6.2 "Honesty and dishonesty"（pp.24-25）。"each forking path for a paper is documented in log files and explicit comparisons between alternatives. This process documentation allows a clear sense of how a paper emerged. If a reader is concerned about a given decision point in the process, they can always rewind the paper and push the paper in another direction."
- **paper-loop 缺口**：[logs/worklog.md](../templates/) 只记"做了什么"，不记"考虑过但放弃了什么"。replication 时无法 rewind 到 alternative path。
- **最小可迁移设计**：
  - 在 [templates/](../templates/) 下的 worklog 模板里加一个新 section "Forks Considered This Round"：
    ```markdown
    ## Round N — Forks Considered
    | Decision Point | Chosen Path | Alternative(s) | Why Chosen |
    |---|---|---|---|
    | Clustering level | industry | firm, state×year | industry consistent with prior lit |
    | Outcome winsorization | (1, 99) | (5, 95), none | balance noise vs bias |
    | Sample window | 2008-2022 | 2000-2022 | data quality break in 2007 |
    ```
  - 修改 [commands/write-round.md](../commands/write-round.md) 的 Step 7（更新 worklog）加一条："若本轮涉及任何 non-trivial spec choice，必须填 Forks Considered 表，至少 1 行。"
- **迁移成本**：**低**（~1 小时）。纯模板 + 一句指令。**关键在于纪律**，工具只能提醒。
- **M 依赖**：M3 (与版本化 `versions/` 共生：每次版本化时同步追加 fork 记录)。无独立 command，是 worklog template 的一个 section。
- **解决**：透明度、可审计性（PF §6.2 的核心论点）。日后做 referee response 也是宝贵素材。

---

## Section 5 — 推荐落地组合

> **v2 注**：本节是 v1 留下的"按 P 编号分三批"的简化版。**v2 更详细的阶段化路线见 Section 10**（含 M、P、RL 三类编号交织、5 个阶段共 ~80 小时的完整实施计划）。本节作为快速概览保留。

### 第一批（一次实施会话可做完，~10 小时工作量）

**P1 + P3 + P4 + P8**

这四条都集中在 prompt 修改、template 新增、流程序列调整，**不需要写新代码逻辑**。完成后 paper-loop 就有了：

- 一个硬 gate（Viability）
- 一份 round-to-round 的 resolution audit
- 两份硬护栏（sample / dropped findings）
- 一组 anti-hedging 评分细则

四条加起来直接缓解 5 个失败模式中的 3 个 (1, 2, 5)。

### 第二批（需要更多 prompt 重构和 audit 库构建，~13-15 小时）

**P2 + P5 + P7**

这三条要求修改 [agents/review-c.md](../agents/review-c.md) 的 prompt 结构，新增 method-specific checklist 库，加 harmonization audit 脚本。**收益**：让 Review C 从"什么都管一点"变成"两次深审"，并显式管控 coherence。完成后 paper-loop 的计量审计能力会比 PF 还强。

### 第三批（按需启用，~15-20 小时）

**P6 + P9 + P10 + P11**

P6 (post-findings lit) 推荐顺带做，工作量小；P9 (parallel findings) 只对探索性课题划算；P10 (finishing pass) 适合在你已有几篇 paper 走完整 loop 后再加；P11 (forks log) 是纪律性改造，工具改动小但需要养成习惯。

---

## Section 6 — 不建议迁移的 PF 设计

避免把 PF 当成全盘照搬的范本。以下设计**明确不要迁移**：

### ❌ ~50 agents 的规模

PF 的工作流要求 ~50 个 agent role。这是因为他们的目标是 **fully automated（一句 prompt → 完整 paper）**。paper-loop 的定位是 **人在回路 (human-in-the-loop)**，作者主动 drive，agents 辅助。**4 个 reviewer + 8 个命令已经足够**。每加一个 agent role 都要严格论证。

### ❌ 强制"6 个并行 findings + 选 1"作为默认流程

PF 把这步当默认。但对于**验证性研究**（已经有明确假设、已经有理论 prior），并行探索 6 个 finding 反而稀释主线。**仅在 P9 中作为可选启用**，且需要在 paper-spec.md 中标记 "Exploratory"。

### ❌ "完全自动化"是反目标

PF 自己承认 (p.5)："the current generation of LLM agents struggles to generate and assess research ideas that are both realistic and interesting. Without substantial selection gating in place, that full automation could make the corpus of social science research less creative rather than more."

paper-loop 的设计哲学应该是 **augmentation 而非 replacement**：作者出 idea、做关键判断、定 framing；agents 做 audit、replication、heterogeneity、code review、prose suggestion。**不要朝着"一键出 paper"的方向走**。

### ⚠️ Scaffolding 过度风险

PF §5.1 的最后一段："As more constraints and checklists are added, the workflow risks becoming overfit to a particular style of research. Each addition improves performance on known failure modes, but reduces flexibility and may encode a specific set of disciplinary habits, including ones that are contested."

落实 P-编号时，**每加一个 checklist 都要问**：（a）解决的失败模式是否真存在于你的工作流；（b）会不会把流程绑定到某种特定的实证范式。比如 P5 的 method-specific checklist 如果太详细，对一篇创新的 method 会变成束缚而非帮助。**保持 checklist 是 advisory 而非 mandatory，可以由作者跳过并记录跳过理由**。

### ❌ 把"agent log 提交给审稿人"作为默认

PF §6.1 设想"reviewers could then interact directly with the agent, querying the data, requesting alternative specifications" —— 这是有意思的未来设想，但**当前不要把 reviews/ 整套日志放进投稿**。期刊还没准备好处理，且会暴露内部协作细节。仅在 OSF / replication kit 中作为可选附件。

---

## ⚠️ Section 7-10 — v2 内容（DEFERRED）

> **v3 评估为过度工程，暂不实施**。以下 4 个 Section（7-10）是 v2 设计的 Modularity 架构层、反向循环用例、Command 改造表、阶段化路线。
>
> **这些设计本身没问题**，但 v3 评估认为它们对用户的日常痛点（idea 质量 / specification gaming / 早期止损）不构成直接帮助。v3 优先做 F1+F2+F3，等 v3 全部落地后如果还有 modularity 需求，再回头激活这部分内容。
>
> **如果你跳过 Section 7-10 直接看 Section 11，没有任何信息损失**。

---

## Section 7 — Modularity & Re-entrancy 架构原则 (M1-M8)

> **本 Section 是 v2 新增的架构层**。v1 的 11 条 P 是功能层；M 系列是支撑这些 P 的底层脚手架。**M 是 P 的 prerequisite**：先把"每个 command 的接口契约 + 状态机 + 版本化"搭起来，后续所有 P (尤其是 P5/P6/P9/P10) 和反向循环 (RL1-RL7) 才有干净的实现基础。

### 设计哲学

> **Pipeline 是 default，但每个 command 是 first-class citizen。**
>
> 流程是 DAG (Directed Acyclic Graph) 而非纯线性，**允许反向边 (reverse edges)** 表示 rebase / revisit。
>
> 状态由文件系统承载 + 一个明确的状态机文件读出。
>
> 每个 command 知道自己**能在什么状态被调用**、**运行后产生什么新状态**。

### 应用到用户的真实诉求

> **典型场景**：「我已经做完实证 (empirical finding)，但想改 motivation → 需要重新调用 `idea-formation`，但不能毁掉已有的实证。」

这个场景在 v1 备忘录里没有正式解。v2 的 RL1（详见 Section 8）给出了完整方案：`/idea-formation --rebase-on-findings` 是一个独立可调用、不破坏下游数据的 entry point。要实现它，需要 M1 (接口契约)、M3 (paper-spec 版本化)、M5 (rebase mode)、M6 (反向链接)。

---

### M1 — Self-Diagnostic Header（自描述接口契约）🔴

**原则**：每个 command 文件**头部**必须有一段标准化的元数据，让人和 LLM 在调用前就能判断"我现在能不能用、用了会发生什么"。

**Header 模板**：

```markdown
## Command Contract

### Inputs Required (硬依赖)
- `paper-spec.md` 必须存在且 Research Question 非空
- `code/` 必须存在（即使为空）

### Inputs Optional (软依赖)
- `logs/idea-note.md` (若存在则会引用历史 idea)
- `references/` (若存在则会扫描)

### Outputs Created (新文件)
- `logs/viability-check.md`
- `logs/kill_memo.md` (仅在 verdict=KILL 时)

### Outputs Updated (会修改的文件)
- `project-state.md` (会写入新 phase)
- `logs/worklog.md` (append 一行)

### State Preconditions
- 允许的 entry state: `IDEA_VALIDATED`、`DATA_READY`
- 禁止的 entry state: `EMPTY`、`SPEC_DRAFTING`

### State Postconditions
- 若 verdict=GO → state 进入 `VIABILITY_PASSED`
- 若 verdict=KILL → state 进入 `KILLED`（不可继续 write-round）

### Re-entry Behavior
- 二次调用默认 abort 并显示 verdict
- 加 `--rerun` flag 才会重新计算（自动备份原 `viability-check.md` 到 `versions/`）

### Idempotency
- 同输入 → 同输出？❌ 否（LLM 推理有随机性）
- 二次运行是否破坏数据？✅ 不破坏（自动备份旧版）

### Failure Modes
- LLM 调用失败：保留中间产物到 `.viability-check.tmp.md`，下次自动 resume
- preconditions 不满足：明确指出缺哪个文件、建议先跑哪个 command
```

**落地难度**：低-中。每个 command 文件加 ~30 行 header。**10 个 command × 30 分钟 = ~5 小时**。

**收益**：
- 用户/Claude 在调用前能判断是否合适
- 反向循环用例（M5/M6）有形式化基础
- 文档与代码同步：header 即合同

---

### M2 — Project State Machine（项目状态机）🔴

**原则**：引入 `project-state.md`，让 project 有一个**显式的 phase 概念**。所有 command 启动时读它、结束时更新它。

**State 集合（建议）**：

```
EMPTY                     ← /init-paper 之前
INITIALIZED               ← /init-paper 之后
IDEA_DRAFTED              ← /idea-formation 之后 (paper-spec.md 已填)
IDEA_VALIDATED            ← /novelty-check 通过 (low/medium risk)
VIABILITY_PASSED          ← /viability-check verdict=GO (P1, 待加)
KILLED                    ← /viability-check verdict=KILL (P1, 待加)
DATA_READY                ← /data-pipeline 跑完
ROUND_N_DRAFTED           ← /write-round 的 drafting 阶段完成
ROUND_N_REVIEWED          ← /write-round 的 4 reviewer 全完成
READY_TO_SUBMIT           ← consensus ≥ 8.0 且 specialist consensus ≥ 8.0
FINISHING                 ← /finishing-pass 进入 (P10, 待加)
NEEDS_REBASE_<COMPONENT>  ← 任一反向循环触发后的中间态
                            (e.g. NEEDS_REBASE_IDEA, NEEDS_REBASE_DATA, NEEDS_REBASE_PLAN)
```

**`project-state.md` 文件结构**：

```markdown
# Project State

## Current Phase
ROUND_2_REVIEWED

## Phase History
- 2026-05-01: INITIALIZED (via /init-paper)
- 2026-05-02: IDEA_DRAFTED (via /idea-formation, idea-note.md v1)
- 2026-05-03: IDEA_VALIDATED (via /novelty-check, risk=low)
- 2026-05-04: DATA_READY (via /data-pipeline)
- 2026-05-08: ROUND_1_DRAFTED → ROUND_1_REVIEWED (consensus 6.8)
- 2026-05-15: ROUND_2_DRAFTED → ROUND_2_REVIEWED (consensus 7.4)

## Available Next Commands
- /write-round (continue to round 3)
- /idea-formation --rebase-on-findings (if motivation needs reframing)
- /novelty-check --rebase-on-findings (post-findings lit search, P6)
- /referee-report (any time)
- /review-status (any time)

## Disallowed Without --force
- /init-paper (project already exists; would clobber)
- /data-pipeline (would rebuild on already-built code/; use --rebase or --append)

## Stale Components
- paper-spec.md::Closest_Papers (last updated 2026-05-02; findings have evolved)
  → recommend /novelty-check --rebase-on-findings
```

**落地难度**：中。每个 command 启动时读、结束时写。**4-5 小时**搭建 + 每个 command 0.5 小时集成 = 总 ~10 小时。

**收益**：
- 用户/Claude 永远知道"现在哪一步、下一步建议做什么"
- M5/M6 的反向循环有 anchor 点
- `/full-loop` 可以基于 state 智能 resume

---

### M3 — Critical File Versioning（关键状态文件版本化）🟡

**原则**：paper-spec.md、PROJECT_PLAN.md、handoff_schemas.md 等核心状态文件，**修改前自动备份**，让用户随时回滚 / 比较。

**目录结构**：

```
paper-spec.md                    ← 当前版本（始终是最新）
PROJECT_PLAN.md                  ← 当前版本
versions/
  paper-spec/
    v1_2026-05-02_initial.md         ← /idea-formation 完成时
    v2_2026-05-20_rebase-on-findings.md  ← /idea-formation --rebase 后
  PROJECT_PLAN/
    v1_2026-05-08_round-1.md
    v2_2026-05-15_round-2.md
```

**规则**：
- 任何写入 `paper-spec.md` / `PROJECT_PLAN.md` 的 command 必须先 `cp` 到 `versions/<filename>/v{N}_{date}_{trigger}.md`
- 文件名包含 trigger 信息（哪个 command 引起的版本、因何 rebase）
- 提供 `/state-diff` 工具（一个新 read-only command）查看版本之间的差异

**落地难度**：低-中。**~3 小时**基础设施 + 每个 command 增量 0.2 小时。

**收益**：
- 用户改了 motivation 后悔了 → 可以从 versions/ 找回
- referee-report / 答审稿意见时，可以看"这篇文章是从什么 framing 演化过来的"，是研究透明度的重要资产
- 与 M6（反向循环）配套，rebase 永远不丢失原版本

---

### M4 — State Diagnosis on Entry（入口处的状态诊断）🟡

**原则**：每个 command 启动的**第一步**：

1. 读 `project-state.md`
2. 读自己 header 里的 State Preconditions (M1)
3. 判断当前 state 是否允许进入
4. 如果不允许，**不要盲目继续**，而是明确告诉用户："当前 state 是 X，本 command 需要 Y。建议先跑：/<command>"
5. 如果检测到"你已经跑过此 command"，询问 re-run / skip / rebase

**伪代码（每个 command 文件 Step 0）**：

```markdown
## Step 0: State Diagnosis (mandatory)

1. Read `project-state.md` if exists
2. Compare current phase against this command's State Preconditions
3. If precondition not met:
   - Print: "Current state: X. This command requires Y."
   - Print: "Suggested next step: /<command>"
   - STOP unless user explicitly says --force
4. If this command has been run before for the current phase:
   - Check Re-entry Behavior (M1)
   - Default: abort with "use --rerun or --rebase"
5. If all checks pass, proceed to Step 1
```

**落地难度**：中。**每个 command 加 ~10 行**，但需要前置 M1（header 定义 preconditions）和 M2（state machine 文件）。**~6 小时**。

**收益**：
- 防呆：避免用户/Claude 在不当状态下跑 command 把数据弄乱
- 友好：明确告诉下一步该做什么
- 是 M5 的实现基础

---

### M5 — Re-entry Modes（多种调用模式）🔴 (核心子集) + 🟢 (完整)

**原则**：每个核心 command 显式支持多种调用 mode（通过 flag 或 args 传入）：

| Mode | 行为 | 默认 |
|---|---|---|
| `fresh` | 第一次跑，state preconditions 检查严格 | ✅ |
| `resume` | 上次中断后从断点继续（读 `.{cmd}.tmp.md`） | |
| `rebase` | 基于下游已有产物**回头重做**当前步骤（如 `idea-formation --rebase-on-findings`） | |
| `dry-run` | 只做 state diagnosis 不写文件，给用户预览 | |
| `force-overwrite` | 跳过 re-entry 保护，直接覆盖 | ⚠️ 危险 |
| `append` | 在已有产物上增量（仅适用于 data-pipeline / write-round 的 round 系统） | |

**核心子集 🔴**：必须先实现的是 `--rebase` 模式针对 idea-formation 和 novelty-check（直接对应 RL1 + RL3 + P6），这是用户的核心诉求。**~6 小时**。

**完整集 🟢**：所有 commands 全部模式齐全。可分阶段做。**~15 小时**。

**示例：`/idea-formation --rebase-on-findings` 的接口契约**：

```markdown
## Inputs Required (rebase mode)
- 当前 paper-spec.md (旧 motivation)
- reviews/scoreboard.md (找到 finding 已稳定的 round)
- latex/main.tex 或 output/tab_main.tex (实证发现)
- logs/post-findings-lit.md (若存在)

## Behavior
1. 读取已有 finding 和当前 paper-spec.md 的 mismatch
2. 提出 2-3 个 reframed motivation 选项，每个解释：
   - 为何更贴合现有 finding
   - 在 literature 中的位置
   - 与原 motivation 的差异
3. 用户选 1
4. 备份 paper-spec.md → versions/paper-spec/v{N}_rebase-on-findings.md (M3)
5. 用新 motivation 重写 paper-spec.md 的 Research Question + Main Claim + Closest Papers
6. **不动** Data And Sample / Identification Strategy / 已有 finding 引用
7. 输出 logs/idea-rebase-note.md 解释 reframe rationale
8. 更新 project-state.md → NEEDS_REBASE_PLAN（提示下次 write-round 要按新 motivation 重写 intro/abstract）
```

**收益**：
- **直接回答用户诉求**：「我已经有 finding 但想改 motivation」→ 重新调用 idea-formation 有专门入口
- 反向循环不再是"重做+手动 merge"，而是有 first-class 的 entry point

---

### M6 — Bidirectional Dependencies / Reverse Loops（双向依赖与反向循环）🟡

**原则**：command 之间不只有"前向依赖"（idea → spec → write），也要支持"反向触发"：

```
init-paper → idea-formation → novelty-check → viability-check → data-pipeline → write-round (×N) → READY
                  ↑                                                    │
                  └──────────  rebase on findings (RL1, M5)  ──────────┘
                  ↑                                                    │
                  └─── post-findings lit search (RL3 = P6) ────────────┘
                                                                       │
                                                                       └─── re-run only review-c (RL5)
                                                                              ↓
                                                              (no need to redo drafting)
```

**实现要点**：
- 反向循环触发后，**不删除下游已有产物**
- 但把受影响的下游 state 标为 stale（在 `project-state.md` 的 Stale Components 部分列出）
- 产生一份 `*-rebase-note.md` 记录"为何回头、改了什么、对下游意味着什么"
- 下游的 command（如 write-round）启动时读 stale 标记，提示作者"上游已变，建议重做某些章节"

**Catalog of Reverse Loops**：详见 Section 8 (RL1-RL7)。

**落地难度**：中。需要 M2 和 M3 作为基础。**~5 小时**核心机制 + 每个用例 1-2 小时。

**收益**：
- 用户的核心诉求"反复循环使用某一个 command"得到正式支持
- 项目研究过程的"forking paths"被显式记录（与 P11 同源）

---

### M7 — Idempotency Audit（幂等性审查）🔴

**原则**：把现有 10 个 command 全部 audit 一遍，判定每个是否幂等、不幂等的破坏面有多大、是否需要加保护。

**幂等性等级（定义）**：

| 级别 | 含义 | 举例 |
|---|---|---|
| **Pure** | 同输入 → 同输出，无副作用 | 不可能（LLM 都有随机性） |
| **Idempotent** | 二次运行**不会破坏已有数据**，可能产生新版本 | review-status (只读) |
| **Conditionally Idempotent** | 默认会覆盖，但有 re-entry guard | init-paper (默认 abort if exists) |
| **Destructive** | 二次运行会丢数据，必须显式 --force | data-pipeline 当前是这样 |

**审查产出**：一份 `docs/idempotency-audit.md`（与本备忘录同目录），列每个 command 的：
- 当前幂等性级别
- 二次运行的破坏面
- 推荐改造（add re-entry guard / version backup / abort-by-default）

**落地难度**：低。**~3 小时** audit + 每个 command 改造 0.5-1 小时。

**收益**：
- 防止用户/Claude 二次调用把数据搞坏
- 是 M3（版本化）和 M5（re-entry）的前置审查

---

### M8 — Modular First, Pipeline Second（模块优先，流水线次之）🟡

**原则**：
- 每个 command 必须**单独可用** 1st-class，**不假设**有上游/下游
- `/full-loop` 只是 orchestrator，按 state machine 推进，**不是**每个 command 唯一入口
- 如果用户从中间某 command 进入（如直接 `/write-round` 但 paper-spec.md 还没填），command 自己负责报错并指路（M4）

**对 `/full-loop` 的具体要求**：
- 启动时读 `project-state.md`，判断从哪个 phase 开始
- 跳过已完成的 phase（如 `IDEA_VALIDATED` 已达到则跳 idea-formation）
- 检测到 stale components 时，先做 rebase 再继续
- 用户可指定 `/full-loop --from-phase=write-round` 或 `--skip=novelty-check`

**落地难度**：中-高。`/full-loop` 重构 **~6 小时**；其他 command 因为已经是独立 markdown，改动较小。

**收益**：
- 用户调用任何 command 都得到一致体验
- pipeline 与单点工具不二分

---

## Section 8 — Reverse Loop Catalog (RL1-RL7)

> **本 Section 是 v2 新增**。列出 7 种用户会用到的反向循环用例，每个配 command 接口、输入/输出契约、对下游 state 的影响。**RL1 是用户提的核心用例**。

### RL1. Motivation Rebase After Findings 🔴

**场景**：已有实证发现，但发现原 motivation 不再贴合，想换 framing。**这是用户提的核心用例**。

**Command**：`/idea-formation --rebase-on-findings`

**Inputs Required**：
- 当前 paper-spec.md (v_current, 旧 motivation)
- reviews/scoreboard.md (找到 finding 已稳定的 round)
- latex/main.tex (含 main result) 或 output/tab_main.tex
- logs/post-findings-lit.md (若存在，用于参考)

**Outputs**：
- `versions/paper-spec/v{N+1}_rebase-on-findings.md` (备份旧版, M3)
- 重写 paper-spec.md 的 Research Question / Main Claim / Closest Papers
- `logs/idea-rebase-note.md`：解释 reframe rationale + 与原 motivation 对比

**State Impact**：
- `project-state.md` 增加 `NEEDS_REBASE_PLAN` 标记
- PROJECT_PLAN.md 的 Thesis Snapshot 章节标 stale
- 下次 `/write-round` 自动提示"intro / abstract 需要按新 motivation 重写"

**不会改的**：Data And Sample / Identification Strategy / `code/` / `output/` / 已有 tables/figures（实证工作完整保留，这是用户的核心诉求）

**依赖**：M1, M3, M5, M6

---

### RL2. Spec Rebase After Reviewer Feedback 🟡

**场景**：reviewer 反复指 "research question unclear"，需要回头改 spec。

**Command**：`/idea-formation --rebase-on-review-feedback`

**Inputs**：paper-spec.md, reviews/round-N-scorecard.md (必须含 must-fix 涉及 RQ 的)

**Outputs**：
- 备份 paper-spec.md → versions/
- 更新 paper-spec.md 的 Research Question 和 Novelty Hypothesis
- `logs/idea-rebase-note.md` (citing reviewer)

**State Impact**：PROJECT_PLAN.md 进入 `NEEDS_REBASE`

**依赖**：M1, M3, M5

---

### RL3. Novelty Re-Check After Findings 🟡 (= P6)

**场景**：finding 出来后，最合适的 closest papers 不是原 spec 列的那批。

**Command**：`/novelty-check --rebase-on-findings`

**Inputs**：latex/main.tex (含 finding), 当前 paper-spec.md 的 Closest Papers

**Outputs**：
- `logs/post-findings-lit.md`：新识别的 closest papers
- 建议（不自动改）更新 paper-spec.md 的 Closest Papers
- 用户手动 confirm 后再写入 paper-spec.md

**State Impact**：paper-spec.md::Closest_Papers 标 stale（待用户 review）

**依赖**：M1, M5, M6

**关系**：本质上 P6 就是 RL3 的实现。

---

### RL4. Data Pipeline Rebase After Viability Update 🟡

**场景**：viability-check 第一次说 GO，但后来发现某些 variable 不可用，需要重做 pipeline。

**Command**：`/data-pipeline --rebase-on-viability`

**Inputs**：新 viability-check.md, 旧 code/

**Outputs**：
- 标记 deprecated 旧脚本（保留但加 `.deprecated` 后缀，不删除）
- 新建 code/01_clean_v2.py 等
- `code/_rebase-note.md`：解释为何 rebase 和影响范围

**State Impact**：DATA_READY → NEEDS_REBASE_DATA → DATA_READY (after rerun)

**依赖**：M1, M3, M5, M7

---

### RL5. Selective Re-Review 🟢

**场景**：上轮 Review C 指出 bug 已修，但其他 reviewer 没问题，想只重跑 C 验证。

**Command**：`/write-round --reviewer-only=c`

**Inputs**：当前 latex/main.tex, 上轮 reviews/round-N-review-c.md (作为 context)

**Outputs**：
- 仅 reviews/round-(N+1)-review-c.md
- scorecard 部分更新（只改 C 的分数和 Evidence 维度加权平均）

**State Impact**：scoreboard.md 增量 row，但标记为 "partial: c-only"

**依赖**：M1, M5

**配套**：与 P5 (Methods Audit 拆分) 共生：拆分后用户可独立调用 `/write-round --reviewer-only=c --methods-audit` 跑深度 methods audit。

---

### RL6. Review-Only Round 🟢

**场景**：作者自己改了 draft 的某段，想看 reviewer 反应，不想触发 drafting 阶段。

**Command**：`/write-round --skip-drafting`

**Inputs**：用户已手动 edit 过的 latex/main.tex

**Outputs**：正常 4 reviewer + scorecard，但 drafting 阶段跳过

**State Impact**：ROUND_N_DRAFTED → ROUND_N_REVIEWED (跳过 drafting 直接进 review)

**依赖**：M1, M5

---

### RL7. Project Fork 🟢

**场景**：想 fork 项目，保留所有数据但换新假设（如同一数据测两个不同 mechanism）。

**Command**：`/idea-formation --fork --name=<new-fork-name>`

**Outputs**：
- 新建子目录 `_forks/<new-fork-name>/`
- 复制 data/ 引用（不复制实际数据，用 symlink）
- 复制 paper-spec.md 模板，让用户填新假设
- 父项目 project-state.md 记录 fork 关系

**State Impact**：父项目状态不变；fork 是独立 sub-project

**依赖**：M1, M3, M5, M8

---

## Section 9 — 每个 Command 的 Modularity 改造表

> **本 Section 是 v2 新增**。把现有 10 个 command 在 modularity 视角下需要的改造列清楚，便于阶段化实施。

| Command | 当前 Modularity 缺口 | 需要的 M 改造 | RL 接入 | 工作量 |
|---|---|---|---|---|
| `init-paper` | 二次运行行为不明；可能 clobber | M1 (header), M7 (abort if exists, 加 `--force`) | — | 1h |
| `idea-formation` | 单向、无 rebase 模式 | M1, M3 (版本化 paper-spec), M5 (rebase mode for findings/feedback/fork) | RL1, RL2, RL7 | 4h |
| `novelty-check` | 已 idempotent (产 fresh log)，但不支持 post-findings rebase | M1, M5 (rebase-on-findings = P6) | RL3 | 2h |
| `viability-check` (P1 新加) | 一开始就按 M1 设计 | M1 全套, M2 集成 | — | 含在 P1 工作量内 |
| `data-pipeline` | 重复运行可能覆盖 code/ | M1, M3 (版本化 critical files), M7 (re-entry guard), M5 (`--rebase-on-viability`, `--append`) | RL4 | 3h |
| `write-round` | 按 round 增量已 OK，但 reviewer 不可单独触发 | M1, M3 (版本化 PROJECT_PLAN), M5 (`--reviewer-only`, `--skip-drafting`), M8 | RL5, RL6 | 5h |
| `full-loop` | 线性假设过强 | M2 (state-machine driven), M8 (smart resume, `--from-phase`) | — | 6h |
| `review-status` | 已经只读、OK | 只需 M1 (header) | — | 0.5h |
| `referee-report` | 已经只读、OK | 只需 M1 (header) | — | 0.5h |
| `finishing-pass` (P10 新加) | 全新设计，一开始按 M1 | M1 全套, M4 (precondition: consensus ≥ 8) | — | 含在 P10 工作量内 |
| `findings-exploration` (P9 新加, 可选) | 全新设计 | M1, M2 (新 phase: FINDINGS_EXPLORED), M5 (fork mode) | RL7 (共生) | 含在 P9 工作量内 |

**仅 modularity 改造工作量**（不含 P 系列新功能）：~22h

---

## Section 10 — 阶段化落地路线 (Phase 0-4)

> **本 Section 是 v2 新增**，升级了 Section 5 的"三批"路线。把 M / P / RL 系列按依赖关系编入 5 个阶段，每阶段独立可发布、独立可验证。

### 阶段 0：架构基础（M 系列核心子集，~14h）

**做什么**：M1 + M2 + M7

| 项 | 说明 | 工作量 |
|---|---|---|
| M1 | 10 个 command 加 Self-Diagnostic Header | ~5h |
| M2 | 搭 `project-state.md` 状态机 + 每个 command 集成读写 | ~6h |
| M7 | 幂等性审查 + 加 re-entry guards | ~3h |

**完成后能力**：每个 command 都"知道自己在哪、能做什么、二次调用安全"。这是后续所有 P 和 RL 的基础。

**验证**：跑 `/init-paper` 两次（第二次必须 abort）；跑 `/review-status` 应该输出当前 phase。

---

### 阶段 1：高优先级 P + M5 核心子集（~16h）

**做什么**：P1 + P3 + P4 + P8 + M5 核心（idea-formation / novelty-check 的 `--rebase` 模式）

| 项 | 说明 | 工作量 |
|---|---|---|
| P1 | Viability Gate：新 `commands/viability-check.md` + state machine 集成 | ~2h |
| P3 | Resolution Ledger：write-round 加 Step | ~3h |
| P4 | sample_support + dropped_findings：2 个 template + 4 个 review agent prompt 改 | ~2h |
| P8 | Anti-hedging：review-a/b prompt + scorecard 维度细化 | ~1.5h |
| M5 核心 | `/idea-formation --rebase-on-findings` 落地（**直接回应用户核心诉求**） | ~6h |
| M5 子 | `/novelty-check --rebase-on-findings` 落地（= P6） | ~2h |

**完成后能力**：用户提的"finding 完了想改 motivation"用例（RL1）端到端可跑。Viability gate 拦住不可行选题。Hedging drift 被显式监控。

**验证**：跑 RL1 完整流程，用一个已经做完两轮的项目 demo。

---

### 阶段 2：版本化 + 反向循环完整（~10h）

**做什么**：M3 + M4 + M6 + RL1-RL3 完善

| 项 | 说明 | 工作量 |
|---|---|---|
| M3 | critical files 版本化基础设施（versions/ 目录 + 备份逻辑） | ~3h |
| M4 | 每个 command 入口加 state diagnosis Step 0 | ~6h |
| M6 | 反向循环的元机制（stale marking + rebase-note 标准） | ~5h（与上面有重叠）|
| RL1-RL3 完善 | 加 dry-run mode、加 `/state-diff` 命令 | ~2h |

**完成后能力**：所有 rebase 都有版本化保护；用户随时回滚；state diagnosis 防呆。

**验证**：手动改一次 paper-spec.md 然后跑 `--rebase`，验证 versions/ 留下完整历史。

---

### 阶段 3：中优先级 P + RL 余下用例（~18h）

**做什么**：P2 + P5 + P7 + RL4-RL7

| 项 | 说明 | 工作量 |
|---|---|---|
| P2 | Number Trace：write-round 加 step + 一份 Codex prompt | ~4-5h |
| P5 | Methods Audit 拆分：review-c.md prompt 重构 + method-specific checklist 库 | ~5-6h |
| P7 | Harmonization Audit：data-pipeline 加 step + `_harmonization_audit.md` 生成 | ~4-5h |
| RL4 | data-pipeline 加 `--rebase-on-viability` | ~2h |
| RL5 | write-round 加 `--reviewer-only=<c/d/...>` | ~2h |
| RL6 | write-round 加 `--skip-drafting` | ~1h |
| RL7 | idea-formation 加 `--fork --name=<X>` | ~3h |

**完成后能力**：所有反向循环用例都有专门入口；review C 拆成 data audit + methods audit 两道把关；harmonization 防 coherence 漂移。

---

### 阶段 4：M8 + 低优先级 P（~22h）

**做什么**：M8 + P9 + P10 + P11

| 项 | 说明 | 工作量 |
|---|---|---|
| M8 | `/full-loop` 重构成 state-machine driven，支持 `--from-phase` / `--skip` | ~6h |
| P9 | Parallel Findings Packages：新 `/findings-exploration` 命令 | ~8-10h |
| P10 | Finishing Pass：新 `/finishing-pass` 命令（citation / de-robotification / table） | ~6-7h |
| P11 | Forking-Paths Log：worklog 模板加 section | ~1h |

**完成后能力**：完整 PF 移植 + modular 改造完成。`/full-loop` 智能化，任意点可恢复。可选的探索性 + 终审能力。

---

### 总工作量与阶段路线图

| 阶段 | 工作量 | 累计 | 核心增量 |
|---|---|---|---|
| 阶段 0 | ~14h | 14h | 架构基础（每个 command 有 header + state machine + 幂等保护） |
| 阶段 1 | ~16h | 30h | 4 条核心 P + 用户核心反向循环用例（RL1） |
| 阶段 2 | ~10h | 40h | 版本化 + state diagnosis 全面铺开 |
| 阶段 3 | ~18h | 58h | 计量审计深化 + 反向循环用例完整 |
| 阶段 4 | ~22h | 80h | 完整 PF 移植 + finishing 阶段 |

**总计 ~80h**。每阶段独立可发布、独立可验证。

### 实施建议

- **不必一次做完**：阶段 0 + 阶段 1 已经能大幅改善体验，~30h 内可达
- **跨阶段并行风险**：M3 (版本化) 是 RL1-RL7 的前置，阶段 1 的 M5 核心子集如果要严格做，需要前置 M3 的最小子集（只对 paper-spec.md 版本化）。**实操中阶段 1 可以做 M3 mini**
- **每阶段后跑 1-2 篇真实 paper**：测试新机制是否稳定，再决定下一阶段

---

## Section 11 — 引用与索引

### PF 论文关键页码速查

| 主题 | 页码 |
|---|---|
| Workflow 总图 (Figure 1) | p.9 |
| Data audit prompt 摘录 (Figure 2) | p.12 |
| Viability gate 描述 | p.8 |
| 6 个并行 findings + critic | p.10 |
| 7 类 extensions + architecture | p.10-11 |
| Resolution ledger (FIX/DOWNGRADE/DROP/NEW_ANALYSIS) | p.11 |
| 失败模式总结 | pp.13-15 |
| 设计原则 (Quality control / Division of labor / Coordination / Infrastructure) | pp.15-18 |
| 修订循环 hedging 警示 | pp.14-15 |
| Honesty & forking-paths 论证 | pp.24-25 |
| Inequality & infrastructure 风险 | pp.27-28 |

### paper-loop 受影响文件速查

| 文件 | 涉及的 P-编号 |
|---|---|
| `commands/viability-check.md` (新) | P1 |
| `commands/write-round.md` | P3, P4, P6, P8, P11 |
| `commands/data-pipeline.md` | P7 |
| `commands/full-loop.md` | P1, P8 |
| `commands/findings-exploration.md` (新, 可选) | P9 |
| `commands/finishing-pass.md` (新, 可选) | P10 |
| `agents/review-a.md` | P4, P8 |
| `agents/review-b.md` | P4, P8 |
| `agents/review-c.md` | P2, P4, P5, P7 |
| `agents/review-d.md` | P4 |
| `templates/sample_support_template.md` (新) | P4 |
| `templates/dropped_findings_template.md` (新) | P4 |
| `templates/worklog_template.md` | P11 |
| `skills/literature-novelty/` | P6 |
| `logs/kill_memo.md` (新, 条件输出) | P1 |
| `logs/viability-check.md` (新, 条件输出) | P1 |
| `logs/post-findings-lit.md` (新, 条件输出) | P6 |
| `reviews/round-N-resolution-ledger.md` (新, 条件输出) | P3 |
| `reviews/round-N-number-trace.md` (新, 条件输出) | P2 |
| `reviews/finishing-report.md` (新, 条件输出) | P10 |
| `code/_harmonization_audit.md` (新, 条件输出) | P7 |

### v2 新增 — 涉及 M / RL 的文件速查

| 文件 | 涉及的 M / RL 编号 |
|---|---|
| `project-state.md` (新, 持久状态机) | M2, M4 (所有 command 读写) |
| `versions/paper-spec/v{N}_*.md` (新, 版本化备份) | M3, RL1, RL2 |
| `versions/PROJECT_PLAN/v{N}_*.md` (新, 版本化备份) | M3 |
| 所有 `commands/*.md` 文件头部 | M1 (Command Contract section) |
| 所有 `commands/*.md` 文件 Step 0 | M4 (state diagnosis on entry) |
| `commands/idea-formation.md` | M5 (`--rebase-on-findings` / `--rebase-on-review-feedback` / `--fork`), RL1, RL2, RL7 |
| `commands/novelty-check.md` | M5 (`--rebase-on-findings`), RL3 (= P6) |
| `commands/data-pipeline.md` | M5 (`--rebase-on-viability` / `--append`), RL4 |
| `commands/write-round.md` | M5 (`--reviewer-only=<a/b/c/d>` / `--skip-drafting`), RL5, RL6 |
| `commands/full-loop.md` | M2 (state-machine driven), M8 (`--from-phase=<X>` / `--skip=<cmd>`) |
| `commands/init-paper.md` | M7 (abort if exists, `--force` flag) |
| `logs/idea-rebase-note.md` (新, 条件输出) | RL1, RL2 |
| `logs/post-findings-lit.md` (新, 条件输出) | RL3, P6 |
| `code/_rebase-note.md` (新, 条件输出) | RL4 |
| `_forks/<fork-name>/` (新, 条件目录) | RL7 |

### ⭐ v3 — 涉及 F 系列的文件速查（当前实施目标）

| 文件 | 涉及的 F-编号 | 改动类型 |
|---|---|---|
| `commands/idea-formation.md` | F1 | 加 Expert Critique step（调用 Codex） |
| `commands/data-pipeline.md` | F2 | 加 "Read & Honor Preregistration" step |
| `commands/quick-test.md` (新) | F3 | 新 command 文件（最简 OLS + 5 档 verdict） |
| `templates/paper-spec.md` | F2 | 加 Preregistered Specifications 章节 |
| `agents/review-c.md` | F2 | 加 Specification Audit mandatory section |
| `agents/review-a.md` | F2 (并入 P8) | 可选：加 Anti-hedging 指令 |
| `agents/review-b.md` | F2 (并入 P8) | 可选：加 Anti-hedging 指令 |
| `logs/idea-critique-{1,2,3}.md` (新, 条件输出) | F1 | 每个候选 idea 一份 critique |
| `logs/quick-test-report.md` (新, 条件输出) | F3 | quick-test verdict + recommendation |
| `code/_preregistration_deviations.md` (新, 条件输出) | F2 | 偏离 prereg 的记录 |

### 实施时的建议工作顺序

**⭐ v3 推荐（当前目标）**：F2 → F3 → F1
1. **Phase 1 (~6h)**：实施 **F2 (Spec Preregistration + Audit)** — 因为 F3 依赖它
2. **Phase 2 (~5h)**：实施 **F3 (Quick Viability Pre-Test)** — 立刻让用户感受到早期止损
3. **Phase 3 (~5h)**：实施 **F1 (Idea Quality Gate)** — 提升入口 idea 质量

**v1 顺序**（仅在你决定走完整 PF 移植时）：第一批 (P1+P3+P4+P8) → 测试 → 第二批 (P2+P5+P7) → 第三批

**v2 顺序**（DEFERRED，不推荐当前实施）：Phase 0 (M1+M2+M7) → Phase 1 (P + M5) → ... → Phase 4

---

**备忘录结束**。下次开实施会话：
- **v3 推荐入口（实施目标）**：直接说 "请实施 F2"、"请实施 F3"、或 "请实施 F1"
- 想看 v3 的完整方案：回到本文档顶部的 ⭐ v3 Focus 章节
- 想做 v1 推荐组合：直接说 "请实施 P1+P3+P4+P8"
- 想做 v2 架构层（DEFERRED）：直接说 "请实施 Phase 0 (M1+M2+M7)"
- 想解决核心反向循环用例（DEFERRED）：直接说 "请实施 RL1"
- 想看当前进度：跑 `/review-status`
