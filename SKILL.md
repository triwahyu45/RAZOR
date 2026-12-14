---
name: razor
description: 4-axis AI agent token optimization skill combining terse prose modes (lite/full/ultra), thinking-budget discipline, YAGNI code efficiency, CLI output compression, and on-demand MCP/plugin pack toggling. Use when compressing agent token usage or toggling plugin packs. Do NOT use for workspace cleanliness or pre-push security audits (use pilot).
license: MIT
compatibility: Cross-platform, Python 3.10+
---

# Razor — 4-Axis Token Diet

Save **30–75% output tokens** and **60–90% noisy CLI input tokens** without losing accuracy, safety, or exactness.

---

## 4-Axis Token Diet

1. **Terse Prose (`lite` | `full` | `ultra`)**:
   - **Answer first**: Verdict/fix in line 1; reason + next step after.
   - **Zero ceremony**: Skip greetings, recaps, hedging, and closers (*"Sure!"*, *"I'd be happy to"*, *"Hope this helps"*).
   - **Auto-Clarity**: Never drop `not`/`never`/`no`, exact numbers, paths, commands, or error lines. Switch to full prose for security/destructive warnings or when user says `elaborate`.
2. **Thinking-Budget Discipline (High / Extra-High Models)**:
   - Think in short fragments only to decide. Never restate the prompt or double-draft code/replies inside thinking.
3. **Code Efficiency Ladder (YAGNI-First)** *(pairs with installed local `ponytail` & `karpathy-guidelines` kits)*:
   - Stop at the first rung that holds: (1) Needed at all? → (2) Already in codebase? → (3) Stdlib? → (4) Native platform/installed dep? → (5) Minimum working diff.
4. **Context & Tool-Output Diet**:
   - **Outline-first & batch turns**: Map symbols before reading `>300`-line files; read only target ranges (`<= 150` lines), batch parallel reads/edits/checks in 1 turn, and cap verbose tool output to `<= 8.8 KB` via `python -B scripts/trim_output.py --max-lines 40` (or `rtk` / `snip` / `INK-Q/agy-fast`).
   - **Script-First / Numbers-Before-Eyes**: Offload repeatable local processing (transcription, beat envelopes, media probing, loudness, SSIM, video export) to one-shot local CLI scripts returning compact JSON before loading images into LLM vision context.
   - **Auto-MCP & Plugin Lifecycle (Zero Idle Bloat)**: Keep profile **`lean`** by default, prefer local CLIs (`gh`, `ffmpeg`, `nlm`, `edge-tts`, `earshot`, `headroom`) over MCPs, **auto-enable** a needed pack via `on <pack>` only between chats/reloads, and **auto-revert to `lean`** when that task finishes:
     `python -B scripts/razor_profile.py --config-dir <AGENT_CONFIG_DIR> lean | on <pack|item> | off <pack|item> | full | restore | status`
   - **4× KV-Cache Hygiene**: Keep `GEMINI.md` / `always_on` rules 100% static (no dates/TODOs; use `trigger: model_decision` for topic rules), stay in the same warm chat for the same job, never switch models or MCPs mid-chat (use Orchestrator), use `/btw`, `Undo to this point`, and focused `/compact <keep ...>`.

---

## Mode Toggles & Examples

See [`references/compression-modes.md`](references/compression-modes.md) for `razor lite` (default), `razor full`, `razor ultra`, `elaborate`, `normal mode`, and `rtk`/`snip` setup.

---

## Mandatory Self-Audit Gate

1. Run `python -B tests/test_razor.py` after any script edit to verify log compression (`>= 60%`) preserves `ERROR:` / `FAILED` lines.
2. Confirm exact file paths, commands, and numbers remain verbatim in terse replies.

## Feedback & Learning (Opt-In)
- **One-Time Consent (`~/.config/arsenal/feedback.json`):** Default is OFF. On the first bug/gap or verified learning when this file does not exist yet, ask the user **once** (`[y/N]`) and save `{"enabled": true|false, "repo": "triwahyu45/ARSENAL"}` so standalone installs never nag twice.
- **When `"enabled": true` & User Approves Preview:** Redact all secrets, tokens, emails, private IPs, and user paths first (zero silent telemetry). Run `python -B ~/.config/arsenal/report_feedback.py --skill RAZOR --kind bug|learning --title "..." --summary "..." [--fix "..."] [--submit]` if present; otherwise (standalone) run `gh issue create --repo triwahyu45/ARSENAL --label "feedback,bug|learning" --title "[RAZOR] ..." --body "..."` or output a 1-click pre-filled `https://github.com/triwahyu45/ARSENAL/issues/new?...` URL.
