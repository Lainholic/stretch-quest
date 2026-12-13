"""Configuration and local streak stats management for StretchQuest."""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import asdict, dataclass
from pathlib import Path

CONFIG_DIR = Path.home() / ".stretch_quest"
CONFIG_FILE = CONFIG_DIR / "config.json"


@dataclass
class AppConfig:
    interval_minutes: int = 45
    snooze_minutes: int = 5
    max_snoozes: int = 2
    language: str = "auto"  # auto | ko | en | ja
    widget_x: int = 40
    widget_y: int = 40
    today_date: str = ""
    today_breaks: int = 0
    streak_days: int = 0

    @classmethod
    def load(cls) -> "AppConfig":
        if not CONFIG_FILE.exists():
            return cls()
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
            cfg = cls(**valid)
            if cfg.language not in ("auto", "ko", "en", "ja"):
                cfg.language = "auto"
            cfg._rollover_day(save_if_changed=False)
            return cfg
        except Exception:
            return cls()

    def _rollover_day(self, save_if_changed: bool = True) -> None:
        today = dt.date.today().isoformat()
        if not self.today_date:
            self.today_date = today
            return
        if self.today_date != today:
            try:
                prev = dt.date.fromisoformat(self.today_date)
                gap = (dt.date.today() - prev).days
                if gap > 1 or self.today_breaks == 0:
                    self.streak_days = 0
            except Exception:
                self.streak_days = 0
            self.today_date = today
            self.today_breaks = 0
            if save_if_changed:
                self.save()

    def record_break_completed(self) -> None:
        self._rollover_day(save_if_changed=False)
        if self.today_breaks == 0:
            self.streak_days += 1
        self.today_breaks += 1
        self.save()

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(
            json.dumps(asdict(self), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
