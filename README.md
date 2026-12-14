# RAZOR — 4-Axis AI Agent Token Optimization

![RAZOR Showcase](https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/assets/showcase/showcase_razor.jpg)

AI Agent Skill for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Cuts **30–75% output tokens** and **60–90% noisy terminal input tokens** by combining terse prose (`lite`/`full`/`ultra`), thinking-budget discipline for High/Extra-High models, YAGNI-first coding, and a zero-dependency CLI log compressor.

---

## Quick Install (Claude Code / Codex / Antigravity)

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/RAZOR` |
| **Claude Code** | `~/.claude/skills/RAZOR` | `.claude/skills/RAZOR` |
| **OpenAI Codex** | `~/.codex/skills/RAZOR` | `.agents/skills/RAZOR` |

```bash
git clone https://github.com/triwahyu45/RAZOR.git ~/.claude/skills/RAZOR
```

---

## Requirements & Dependencies

- **Runtime**: **Python 3.10+** (pure stdlib)
- **Optional CLI Proxies**: `rtk` (`rtk-ai/rtk`) or `snip` (`edouard-claude/snip`)
- **API Keys / Secrets**: None

---

## Included Files

- `SKILL.md` — 4-Axis Token Diet, mode toggles, & Self-Audit Gate
- `references/compression-modes.md` — EN/ID before-after examples (`lite`/`full`/`ultra`), domain packs, & `rtk`/`snip` notes
- `scripts/trim_output.py` — Zero-dependency ANSI/duplicate-stripping CLI log compressor
- `scripts/razor_profile.py` — On-demand plugin & MCP profile switcher (`lean`, `on`, `off`, `full`, `restore`) with reversible backup
- `tests/test_razor.py` — Automated compression & profile-switcher test suite

## When to Trigger / Search Keywords

`razor`, `save tokens`, `hemat token`, `concise`, `caveman`, `terse`, `short answer`, `trim_output`, `rtk`
