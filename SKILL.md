---
name: stretch-quest
description: >-
  Start, check status, stop, or configure a lightweight floating stretch break timer
  and comic-book checklist popup (Korean, English, Japanese). Use when the user asks
  to launch the break timer, take a stretch break, change language, or check break status.
---

# StretchQuest Skill

Keep users from sitting nonstop during long coding sessions by running a floating
countdown widget that pops up a comic-book stretch checklist every 45 minutes.

## Quick Commands

Run from the skill root folder (or pass the full path to `app/main.py`):

1. **Check environment**:
   ```bash
   python <skill-root>/app/main.py --self-check
   ```
2. **Start in detached background mode (recommended for agents)**:
   ```bash
   python <skill-root>/app/main.py --detach
   ```
3. **Start with a temporary interval or language (`auto`, `ko`, `en`, `ja`)**:
   ```bash
   python <skill-root>/app/main.py --detach --interval 45 --lang ko
   ```
4. **Check running status (JSON; returns `{"running": false}` when stopped)**:
   ```bash
   python <skill-root>/app/main.py --status
   ```
5. **Stop running timer**:
   ```bash
   python <skill-root>/app/main.py --stop
   ```
6. **Preview the stretch checklist popup immediately**:
   ```bash
   python <skill-root>/app/main.py --demo-lock
   ```

## First-Time Setup

Requires a desktop display session and full `PySide6` (including QtWebEngine):

```bash
pip install -r <skill-root>/requirements.txt
```
