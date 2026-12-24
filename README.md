# RAZOR — 5-Axis AI Agent Token Optimization

![RAZOR Showcase](https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/assets/showcase/showcase_razor.jpg)

AI Agent Skill for **Antigravity**, **Claude Code**, and **OpenAI Codex**. Reduces repeated context and noisy CLI output through terse prose, one-shot planning, CodeGraph-first code discovery, bounded shell output, and an on-demand lean MCP/plugin profile.

## Quick Install (Claude Code / Codex / Antigravity)

| Agent | Global Install Path | Project-Local Path |
| :--- | :--- | :--- |
| **Antigravity** | Global Antigravity skills dir | `.agents/skills/RAZOR` |
| **Claude Code** | `~/.claude/skills/RAZOR` | `.claude/skills/RAZOR` |
| **OpenAI Codex** | `~/.codex/skills/RAZOR` | `.agents/skills/RAZOR` |

```bash
git clone https://github.com/triwahyu45/RAZOR.git ~/.claude/skills/RAZOR
```

## Requirements

- Python 3.10+ (standard library) for profile management and output compression.
- Optional: `@colbymchenry/codegraph` for local code discovery. CodeGraph is not required; targeted native search remains the fallback.
- No API keys required by RAZOR.

## Included Files

- `SKILL.md` — five-axis token diet and operating rules.
- `references/codegraph-workflow.md` — local-only setup, focused exploration, and agent interoperability.
- `references/compression-modes.md` — `lite`/`full`/`ultra`, CLI output compression, and examples.
- `scripts/trim_output.py` — zero-dependency ANSI/duplicate-stripping CLI log compressor.
- `scripts/razor_profile.py` — reversible plugin/MCP profile switching (`lean`, `on`, `off`, `full`, `restore`).
- `tests/test_razor.py` — automated compression and profile-switcher tests.

## Trigger Keywords

`razor`, `save tokens`, `hemat token`, `concise`, `short answer`, `trim_output`, `codegraph`

## Optional Support (Global & Indonesia)

All ARSENAL skills are **100% free & open source (MIT License)**. If this skill saved you time or helped your project, any optional tip genuinely helps keep it maintained and free for everyone!

| Platform | Best For | Payment Methods |
| :--- | :--- | :--- |
| **Direct QRIS** | **Indonesia · 0% Fee (Scan below)** | All m-Banking & E-Wallets (GoPay · DANA · OVO · ShopeePay) |
| [**SociaBuzz TRIBE**](https://sociabuzz.com/triwahyu45/tribe) | **Global / International** | PayPal · Visa · Mastercard · Amex · UnionPay · Apple Pay · Google Pay |
| [**Trakteer**](https://trakteer.id/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · Bank Transfer |
| [**Saweria**](https://saweria.co/triwahyu45) | **Indonesia** | QRIS · GoPay · DANA · OVO · ShopeePay · Virtual Account |

<p align="center">
  <img src="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png" width="220" alt="Direct QRIS DETRONICS ID - ELECTRONICS NMID ID1026581652942" /><br />
  <sub><b>DETRONICS ID - ELECTRONICS</b> · NMID: <code>ID1026581652942</code> · <a href="https://raw.githubusercontent.com/triwahyu45/ARSENAL/main/docs/assets/qris-detronics.png">Download QRIS</a></sub>
</p>

More skills, live demos & audio: [**ARSENAL Launcher**](https://triwahyu45.github.io/ARSENAL/#support-hub) · [**GitHub Hub**](https://github.com/triwahyu45/ARSENAL)
