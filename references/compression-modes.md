# RAZOR Compression Modes & CLI Proxies

## 1. Mode Toggles (EN + ID)

| Mode | Command | Behavior |
| :--- | :--- | :--- |
| **`lite`** *(default)* | `razor lite` | Natural EN/ID sentences, zero fluff/greetings/recaps, answer-first. |
| **`full`** | `razor full` | Short fragments, drop articles (`a`/`an`/`the`), bulleted diffs only. |
| **`ultra`** | `razor ultra` | Maximum compression using arrows (`X -> Y`) & symbols. |
| **One-shot detail** | `elaborate` | Full explanation for 1 turn, then auto-resumes previous RAZOR mode. |
| **Off** | `normal mode` | Disables terse mode for the rest of the session. |

### Before / After

- **Normal (60+ tokens)**: *"Sure! I'd be happy to help you with that. The reason your build failed is because..."*
- **`razor lite` (18 tokens)**: *"Build gagal di `auth.py:42` — token expiry pakai `<` bukan `<=`. Sudah diperbaiki dan test lolos."*
- **`razor full` (12 tokens)**: *"`auth.py:42`: `<` -> `<=`. Fixed; tests pass."*

---

## 2. Input Token Compression (`trim_output.py`, `rtk`, `snip`)

- **Built-in zero-dep filter**:
  ```bash
  pytest -v | python -B scripts/trim_output.py --max-lines 40 --stats
  ```
- **Optional OS-wide CLI proxies**:
  - [`rtk-ai/rtk`](https://github.com/rtk-ai/rtk) (Rust Token Killer) — compresses `git diff`, `pytest`, `cargo`, `npm` by 60–90%.
  - [`edouard-claude/snip`](https://github.com/edouard-claude/snip) — declarative YAML output filters in Go.
- **Session Hygiene**: Run `/compact` when a chat grows long to summarize history.
