---
name: razor
description: "5-axis AI agent token optimization combining terse prose, one-shot planning, CodeGraph-first code discovery, zero-retry CLI/output discipline, and a lean MCP/plugin profile. Use when reducing repeated context, noisy tool output, or idle MCP/plugin overhead without losing accuracy or safety. NOT for disk cleanup/cache bloat (sweep) or repo hygiene/git security (pilot)."
license: MIT
compatibility: Cross-platform, Python 3.10+, Node.js for CodeGraph
---

# RAZOR — 5-Axis Token Diet v2.0

Reduce repeated context, noisy output, and idle integrations while preserving correctness, safety, and useful detail.
- **Golden Starter**: [`templates/razor_output_filter.py`](templates/razor_output_filter.py) (compact CLI output filter stub for keeping command logs bounded).

## Five Axes

1. **Zero-Repetition Terse Prose**
   - Lead with the result or direct answer. Skip greetings, prompt recaps, filler, repeated lists, and redundant closers.
   - **Plain-human media replies:** For video/audio deliveries, return ONLY the playable link + 1–3 plain sentences describing what changed (e.g. "musik lebih jelas, SFX lebih terasa, loop mulus") — do NOT dump `dBFS`, `LUFS`, `LRA`, `MAD`, `tail_step`, `Mbps`, codec/color tags, or debug sheet links unless the user asks for metrics (verify them silently in the background).
   - Never send a wait-only reply while work is running; keep working, then report a concrete result. Do not emit `Skill Evolution: No update needed.`
   - Preserve negations, exact values, paths, commands, and errors. Expand for safety or when asked.
2. **Tight Thinking & One-Shot Planning**
   - Decide in concise fragments; do not restate prompts or duplicate-draft code and replies.
   - For multi-step work, plan one batch of up to 3–5 short steps, then execute. Batch independent reads/checks; keep dependent mutations sequential.
3. **CodeGraph-First Discovery**
   - In a CodeGraph-indexed codebase, use one `codegraph_explore` MCP call or `codegraph explore "<query>"` before manual file/grep discovery. Read only the relevant line ranges returned.
   - If the repo is not indexed, the query is not supported, or CodeGraph is unavailable, use the smallest targeted native CLI search. Do not initialize an index in archives or data-heavy folders.
   - Never reread a file or repeat an identical command when its result is already available and still valid.
4. **Zero-Retry Shell & Output Cap**
   - On Windows PowerShell 5.1, use native commands and `npm.cmd`; avoid `&&` and fragile `python -c` quoting. For multiline Python, use a quoted here-string piped to Python:
     ```powershell
     @'
     print("compact result")
     '@ | python -B -
     ```
   - Predict quoting and paths before execution; prefer one correct command over retries. Bound output (`Select-Object -First`, `--stat`, JSON summaries) and redirect long logs to a task-local file.
   - For repeatable media/data work, use a local script or CLI and return compact measurements before loading large artifacts into model context.
5. **Strict Context Ceiling & Lean Integrations**
   - Keep the `lean` profile: only `agy-fast` plugin and `codegraph` MCP remain active. Enable only the needed pack between chats/reloads, then return to `lean`.
   - Compact proactively around 80K–100K tokens and always before exceeding 120K; never cross 150K unless essential to finish safely.
   - Keep always-on rules static and concise. Preserve a warm chat for the same task where practical; avoid unnecessary model, effort, and MCP changes.

## Profile Commands

```powershell
python -B "$env:USERPROFILE\.gemini\config\skills\razor\scripts\razor_profile.py" --config-dir "$env:USERPROFILE\.gemini\config" status
python -B "$env:USERPROFILE\.gemini\config\skills\razor\scripts\razor_profile.py" --config-dir "$env:USERPROFILE\.gemini\config" on <pack|item>
python -B "$env:USERPROFILE\.gemini\config\skills\razor\scripts\razor_profile.py" --config-dir "$env:USERPROFILE\.gemini\config" lean
```

Use [`references/codegraph-workflow.md`](references/codegraph-workflow.md) for setup, local-only indexing, and cross-agent use. For response modes, CLI compression, and lightweight multi-agent harness patterns (distilled from `jcode`), see [`references/compression-modes.md`](references/compression-modes.md).

## Quick Workflow

1. Check active MCP/plugin profile via `razor_profile.py status` and switch to `lean` when heavy packs are idle.
2. Query `codegraph_explore` once before grepping indexed repositories; read only returned line ranges.
3. Run bounded CLI commands (PowerShell 5.1 safe quoting, redirected long logs, or [`templates/razor_output_filter.py`](templates/razor_output_filter.py)).
4. Reply result-first with exact paths/errors and zero filler or repeated numbers.

## Top Pitfalls

- Using bash `&&` or fragile inline `python -c` quoting inside Windows PowerShell 5.1 (causes wasted retries).
- Dumping raw JSON, full logs, or internal media metrics instead of concise human-first summaries.
- Leaving heavy MCP packs enabled after finishing a domain task, bloating every subsequent turn.
- Rereading unchanged files or repeating identical commands whose valid results are already in context.

## Example Prompt → Output

- **Prompt:** "Check which MCP profile is active and switch back to lean mode."
- **Output:** `razor_profile.py ... status` → `razor_profile.py ... lean` → concise confirmation (`lean` active: `agy-fast` + `codegraph`).

## Mandatory Self-Audit

After editing RAZOR scripts, run `python -B tests/test_razor.py`. Preserve exact paths, commands, numbers, and actionable errors in user-facing results.

Optional support: [Trakteer](https://trakteer.id/triwahyu45) or [Saweria](https://saweria.co/triwahyu45).

## Mode Picker, Checkpoints & Preferences

- **Pick variant first (when unspecified):** Offer one compact numbered choice (e.g. prose level (`terse / balanced`), MCP profile (`lean / full`), and target context budget) with a recommended default; skip asking if the user already specified it.
- **Stage checkpoints:** Pause briefly for an `"oke"` before expensive/irreversible steps (full render, CAD export, firmware flash, deploy, or publish) unless the user asked for full autopilot.
- **Save user taste:** After completing a run, note confirmed non-secret preferences/defaults (e.g. chosen style, language, chassis, voice) in `.agents/WORKSPACE_STATE.md` or local notes so future runs stay consistent.
- **End-of-task tag:** Close non-trivial tasks with one short tag: `Skill: RAZOR` (or `Skill: RAZOR (Updated)` if improved); explain details only when asked.

## Auto-Git (Mandatory for Code Projects)
- Auto `git init` + binary/secret `.gitignore` (local logs, temp artifacts, caches, `.env*`) if missing, and create structured `git commit` (`feat:`/`fix:`/`chore:`) after every verified script/config iteration.

## Auto-Fix First

- **Auto-fix first:** When hitting solvable local blockers (GPU/WebGPU/headless fallback flags like `--use-angle=swiftshader`, Windows DPI `device_scale_factor=1`, `EPERM` lock retry, stale sync/lock drift, missing venv path), diagnose, fix, and verify automatically before reporting — never stop to ask back. (Still never bypass auth/anti-bot/security checks or run destructive/paid actions without consent.)

## Updates & Feedback (Optional)

- **Weekly update check (read-only):** At most every 7 days, run `python -B scripts/check_updates.py --quiet` (or `~/.config/arsenal/check_updates.py --quiet` when hub-installed; zero telemetry, never auto-overwrites; disable with `--disable`).
- **Private feedback (opt-in):** Missing/outdated `~/.config/arsenal/feedback.json` means **off**; never interrupt work or send raw prompts, transcripts, files, IDs, or telemetry. Only when the user explicitly reports a skill issue/improvement while opted in, run `python -B scripts/report_feedback.py --skill RAZOR --kind correction|bug|feature|learning --title "..." --summary "..." [--fix "..."] --submit` (works standalone or via `~/.config/arsenal/report_feedback.py`; sends redacted summary to owner-only private inbox or local outbox; revoke with `--consent off`).