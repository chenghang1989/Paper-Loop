# Claude Code 审稿最小复现实验

这个实验把变量压到最少，用来判断问题到底出在：

- 模型流式输出本身
- 本地文件读取和工具编排
- MCP / 插件 / VS Code 扩展层

## 运行方式

先在仓库根目录执行：

```bash
python3 diagnostics/run_claude_review_mre.py model-only
python3 diagnostics/run_claude_review_mre.py local-read
```

如果要对你自己的文本稿件做测试：

```bash
python3 diagnostics/run_claude_review_mre.py model-only --input /absolute/path/to/paper.md
python3 diagnostics/run_claude_review_mre.py local-read --input /absolute/path/to/paper.md
```

建议先用 `.md` 或 `.txt`。如果你的原稿是 PDF，先转成文本，避免把 PDF 解析也混进实验变量。

## 两个模式的区别

`model-only`

- 完全禁用内置工具
- 完全禁用 MCP
- 禁用本仓库插件和 GitHub 插件
- 直接把论文文本嵌进 prompt
- 如果这个模式都卡住，问题基本不在 MCP 或本地读文件

`local-read`

- 只允许 `Read,Grep,Glob`
- 完全禁用 MCP
- 禁用本仓库插件和 GitHub 插件
- 让 Claude 自己读取本地文件再审稿
- 如果 `model-only` 正常但 `local-read` 卡住，问题更像工具编排或文件规模

## 输出结果

每次运行会生成一个目录：

```text
diagnostics/runs/YYYYMMDD-HHMMSS-<mode>/
```

其中包含：

- `prompt.txt`: 实际发送给 Claude 的 prompt
- `stream.ndjson`: 带接收时间戳的原始流事件
- `stderr.log`: Claude CLI stderr
- `summary.json`: 关键摘要

## 如何读结果

重点看 `summary.json` 里的这些字段：

- `exit_code`
- `duration_seconds`
- `result_subtype`
- `result_stop_reason`
- `assistant_partial_chunks`
- `largest_gap_seconds`
- `timeout_reason`

### 判断逻辑

1. `model-only` 就失败

- 更像 Claude CLI / 网络 / 账号会话 / API 流问题
- 不是 Zotero、GitHub MCP、也不是本地文件读取问题

2. `model-only` 成功，`local-read` 失败

- 更像内置工具编排、文件规模、上下文压缩或文件内容导致的长思考

3. 两个 CLI 实验都成功，但 VS Code 里还会卡

- 更像 VS Code 扩展层的部分消息显示、旧会话残留或扩展内流式回放问题

4. 样例文件成功，你自己的稿件失败

- 更像任务太大、文件过长、提示词过于开放，或你的稿件本身触发了长链路推理

## 建议阈值

- `largest_gap_seconds < 30`：基本正常
- `30 <= largest_gap_seconds < 120`：偏慢，但还能接受
- `largest_gap_seconds >= 120`：已经值得怀疑
- 出现 `timeout_reason`：说明这轮已经实质性卡住

## 更贴近你当前使用习惯的跑法

如果你平时审稿时喜欢更深推理，可以加：

```bash
python3 diagnostics/run_claude_review_mre.py local-read --effort max
```

如果你怀疑是特定模型版本问题，可以切换：

```bash
python3 diagnostics/run_claude_review_mre.py local-read --model opus
python3 diagnostics/run_claude_review_mre.py local-read --model sonnet
```
