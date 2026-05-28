#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import os
import selectors
import signal
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_prompt(mode: str, input_path: Path, input_text: str) -> str:
    task = (
        "You are acting as a strict peer reviewer.\n"
        "Produce exactly 12 numbered review findings.\n"
        "Each finding must contain four labeled fields on separate lines:\n"
        "Title:\n"
        "Evidence:\n"
        "Why it matters:\n"
        "Concrete fix:\n"
        "Keep each finding concise but specific.\n"
        "Do not add an introduction or conclusion.\n"
    )

    if mode == "model-only":
        return (
            f"{task}\n"
            "Review the paper excerpt embedded below.\n\n"
            "=== BEGIN PAPER ===\n"
            f"{input_text}\n"
            "=== END PAPER ===\n"
        )

    return (
        f"{task}\n"
        f"Read the file at this exact path before answering: {input_path}\n"
        "Review only the content of that file.\n"
    )


def safe_json_loads(line: str) -> Any:
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        return {"unparsed": line.rstrip("\n")}


def summarize_event(wrapper: dict[str, Any], summary: dict[str, Any]) -> None:
    payload = wrapper.get("payload", {})
    kind = payload.get("type", "unknown")
    summary["event_counts"][kind] += 1

    if kind == "stream_event":
        nested = payload.get("event", {}).get("type", "unknown")
        summary["stream_event_counts"][nested] += 1
        if nested == "content_block_delta":
            delta = payload.get("event", {}).get("delta", {})
            if delta.get("type") == "text_delta":
                summary["assistant_partial_chunks"] += 1
                summary["assistant_partial_chars"] += len(delta.get("text", ""))
        if nested == "message_delta":
            stop_reason = payload.get("event", {}).get("delta", {}).get("stop_reason")
            if stop_reason:
                summary["stream_stop_reason"] = stop_reason

    if kind == "assistant":
        summary["assistant_messages"] += 1
        content = payload.get("message", {}).get("content", [])
        text = "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
        summary["final_assistant_chars"] = len(text)

    if kind == "result":
        summary["result_subtype"] = payload.get("subtype")
        summary["result_stop_reason"] = payload.get("stop_reason")
        summary["result_duration_ms"] = payload.get("duration_ms")
        summary["result_text_preview"] = str(payload.get("result", ""))[:400]


def terminate_process(proc: subprocess.Popen[str], reason: str) -> None:
    if proc.poll() is not None:
        return
    try:
        proc.send_signal(signal.SIGTERM)
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)
    print(f"[mre] terminated process: {reason}", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a minimal Claude review reproduction experiment.")
    parser.add_argument("mode", choices=["model-only", "local-read"])
    parser.add_argument(
        "--input",
        default=str(Path(__file__).with_name("sample-paper.md")),
        help="Text or markdown file to review.",
    )
    parser.add_argument("--model", default="opus", help="Claude model alias or full model name.")
    parser.add_argument("--effort", default="high", choices=["low", "medium", "high", "max"])
    parser.add_argument("--idle-timeout", type=int, default=180, help="Terminate after this many idle seconds.")
    parser.add_argument("--wall-timeout", type=int, default=900, help="Terminate after this many total seconds.")
    parser.add_argument(
        "--output-root",
        default=str(Path(__file__).with_name("runs")),
        help="Directory where logs and summaries are written.",
    )
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent
    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists():
        print(f"[mre] input file not found: {input_path}", file=sys.stderr)
        return 2

    input_text = input_path.read_text(encoding="utf-8")
    prompt = build_prompt(args.mode, input_path, input_text)

    output_root = Path(args.output_root).expanduser().resolve()
    run_dir = output_root / f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{args.mode}"
    run_dir.mkdir(parents=True, exist_ok=True)

    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")

    empty_mcp = script_dir / "empty-mcp.json"
    minimal_settings = script_dir / "minimal-settings.json"

    cmd = [
        "claude",
        "-p",
        "--verbose",
        "--output-format",
        "stream-json",
        "--include-partial-messages",
        "--no-session-persistence",
        "--strict-mcp-config",
        "--mcp-config",
        str(empty_mcp),
        "--settings",
        str(minimal_settings),
        "--model",
        args.model,
        "--effort",
        args.effort,
    ]

    if args.mode == "model-only":
        cmd.extend(["--tools", ""])
    else:
        cmd.extend(["--tools", "Read,Grep,Glob", "--add-dir", str(input_path.parent)])

    env = os.environ.copy()
    env["ENABLE_CLAUDEAI_MCP_SERVERS"] = "false"

    stdout_log_path = run_dir / "stream.ndjson"
    stderr_log_path = run_dir / "stderr.log"
    summary_path = run_dir / "summary.json"

    start_monotonic = time.monotonic()
    start_at = utc_now()

    proc = subprocess.Popen(
        cmd,
        cwd=repo_root,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    assert proc.stdin and proc.stdout and proc.stderr
    proc.stdin.write(prompt)
    proc.stdin.close()

    selector = selectors.DefaultSelector()
    selector.register(proc.stdout, selectors.EVENT_READ, data="stdout")
    selector.register(proc.stderr, selectors.EVENT_READ, data="stderr")

    summary: dict[str, Any] = {
        "mode": args.mode,
        "model": args.model,
        "effort": args.effort,
        "input_file": str(input_path),
        "command": cmd,
        "run_dir": str(run_dir),
        "start_at": start_at,
        "event_counts": Counter(),
        "stream_event_counts": Counter(),
        "assistant_partial_chunks": 0,
        "assistant_partial_chars": 0,
        "assistant_messages": 0,
        "final_assistant_chars": 0,
        "largest_gap_seconds": 0.0,
        "result_subtype": None,
        "result_stop_reason": None,
        "result_duration_ms": None,
        "result_text_preview": None,
        "stream_stop_reason": None,
        "timeout_reason": None,
    }

    last_activity = time.monotonic()
    last_event_time = None

    with stdout_log_path.open("w", encoding="utf-8") as stdout_log, stderr_log_path.open(
        "w", encoding="utf-8"
    ) as stderr_log:
        while selector.get_map():
            now = time.monotonic()
            if now - start_monotonic > args.wall_timeout:
                summary["timeout_reason"] = f"wall-timeout>{args.wall_timeout}s"
                terminate_process(proc, summary["timeout_reason"])
                break
            if now - last_activity > args.idle_timeout:
                summary["timeout_reason"] = f"idle-timeout>{args.idle_timeout}s"
                terminate_process(proc, summary["timeout_reason"])
                break

            events = selector.select(timeout=1.0)
            if not events and proc.poll() is not None:
                for key in list(selector.get_map().values()):
                    selector.unregister(key.fileobj)
                break

            for key, _ in events:
                stream_name = key.data
                fileobj = key.fileobj
                line = fileobj.readline()
                if line == "":
                    selector.unregister(fileobj)
                    continue

                last_activity = time.monotonic()
                wrapper = {
                    "received_at": utc_now(),
                    "stream": stream_name,
                    "payload": safe_json_loads(line),
                }

                if stream_name == "stdout":
                    if last_event_time is not None:
                        gap = time.monotonic() - last_event_time
                        summary["largest_gap_seconds"] = max(summary["largest_gap_seconds"], gap)
                    last_event_time = time.monotonic()
                    summarize_event(wrapper, summary)
                    stdout_log.write(json.dumps(wrapper, ensure_ascii=False) + "\n")
                    stdout_log.flush()
                else:
                    stderr_log.write(line)
                    stderr_log.flush()

        exit_code = proc.wait()

    end_at = utc_now()
    duration_seconds = time.monotonic() - start_monotonic

    summary["end_at"] = end_at
    summary["duration_seconds"] = round(duration_seconds, 3)
    summary["exit_code"] = exit_code
    summary["event_counts"] = dict(summary["event_counts"])
    summary["stream_event_counts"] = dict(summary["stream_event_counts"])

    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[mre] run_dir={run_dir}")
    print(
        "[mre] exit_code={exit_code} duration={duration:.1f}s result={result} stop={stop} "
        "partials={partials} max_gap={gap:.1f}s timeout={timeout}".format(
            exit_code=summary["exit_code"],
            duration=summary["duration_seconds"],
            result=summary["result_subtype"],
            stop=summary["result_stop_reason"] or summary["stream_stop_reason"],
            partials=summary["assistant_partial_chunks"],
            gap=summary["largest_gap_seconds"],
            timeout=summary["timeout_reason"],
        )
    )
    return 0 if exit_code == 0 else exit_code


if __name__ == "__main__":
    raise SystemExit(main())
