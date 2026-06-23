# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

bf-skill is a Claude Code meta-skill that generates "digital twin" Skills. Users feed in their chat history with their girlfriend, and the system produces a Skill that mimics their speaking style, remembers shared context, and can chat on their behalf.

## Architecture

**Three-layer Memory-First design:**

- **Part A (关系记忆库, ~50%)** — Relationship memory: events, agreements, inside jokes, recent context. This is the anti-"穿帮" (anti-exposure) core. Recent context (近况) has highest priority.
- **Part B (说话风格, ~30%)** — Speaking style: extracted from the *user's own* messages (not the girlfriend's). Includes few-shot examples.
- **Part C (互动模式, ~20%)** — Interaction patterns: how the user responds in different scenarios (teasing, comforting, arguing).

**Key distinction from ex-skill:** ex-skill extracts *someone else's* style to present to the user. bf-skill extracts *the user's own* style to present to someone else. The parsers analyze `--self` (user's messages) for style, while analyzing both sides for memory/interaction.

## File Layout

- `SKILL.md` — Meta-skill entry point (the "creator" that Claude Code loads)
- `prompts/` — 11 prompt templates that guide each phase of creation/evolution
- `tools/` — Python CLI tools for parsing chat exports
- `profiles/{slug}/` — Generated twin data (gitignored, contains private data)

## Running Tools

```bash
# Parse WeChat export (extracts YOUR messages for style analysis)
python3 tools/wechat_parser.py --file <path> --self "你的名字" --target "她的名字" --output /tmp/out.txt

# Parse QQ export
python3 tools/qq_parser.py --file <path> --self "你的名字" --target "她的名字" --output /tmp/out.txt

# Scan social media directory
python3 tools/social_parser.py --dir <dir> --output /tmp/out.txt

# Photo EXIF analysis (requires Pillow)
python3 tools/photo_analyzer.py --dir <dir> --output /tmp/out.txt

# List all generated twins
python3 tools/skill_writer.py --action list --base-dir ./profiles

# Combine parts into SKILL.md
python3 tools/skill_writer.py --action combine --base-dir ./profiles --slug <slug>

# Version backup/rollback
python3 tools/version_manager.py --action backup --slug <slug> --base-dir ./profiles
python3 tools/version_manager.py --action rollback --slug <slug> --version <v> --base-dir ./profiles
```

Optional dependency: `pip3 install Pillow` (for photo EXIF extraction only).

## Key Design Decisions

1. **Memory over style** — When token budget is tight, preserve all 近况 (recent context) and cut style examples. A wrong fact exposes the twin instantly; a slightly off tone does not.
2. **近况 14-day expiry** — Recent context entries older than 14 days get marked `[可能已过期]` and are deprioritized in compact exports.
3. **Self-test before export** — The `/{slug}-test` mode lets the user role-play as their girlfriend to catch issues before deployment.
4. **Three export tiers** — Full (~unlimited tokens), Compact (≤8k tokens), Skill (Claude Code SKILL.md format).
5. **Corrections are instant** — During self-test, corrections modify the source files immediately and take effect on the next response without restart.

## Generated Profile Structure

Each `profiles/{slug}/` contains:
- `memory.md` — Part A (relationship memory)
- `style.md` — Part B (speaking style + few-shot examples)
- `dynamic.md` — Part C (interaction patterns)
- `SKILL.md` — Combined runnable Skill
- `prompt.md` — Exported full system prompt
- `compact.md` — Exported compact prompt
- `meta.json` — Metadata and version info
- `versions/` — Version archives

## Language

This skill is primarily Chinese-facing. All prompts, templates, and generated content default to Chinese unless the user writes in English.
