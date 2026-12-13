"""Floating mini timer widget, comic-book settings dialog, and system tray integration."""

from __future__ import annotations

import ctypes
import sys
import time
from typing import Optional

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QSpinBox,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from app.config import AppConfig
from app.i18n import get_strings
from app.ui_lock import BreakLockOverlay


def _get_idle_seconds() -> float:
    """Return user input idle duration in seconds (Windows GetLastInputInfo)."""
    if sys.platform != "win32":
        return 0.0
    try:
        class _LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

        lii = _LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(_LASTINPUTINFO)
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii)):
            ctypes.windll.kernel32.GetTickCount.restype = ctypes.c_uint32
            tick = ctypes.windll.kernel32.GetTickCount()
            elapsed_ms = (tick - lii.dwTime) & 0xFFFFFFFF
            return elapsed_ms / 1000.0
    except Exception:
        pass
    return 0.0


def _create_tray_icon(color_hex: str = "#00E5FF") -> QIcon:
    pix = QPixmap(32, 32)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setBrush(QColor(color_hex))
    p.setPen(QPen(QColor("#09090B"), 3))
    p.drawRect(3, 3, 25, 25)
    p.setBrush(QColor("#FFE600"))
    p.drawRect(11, 11, 9, 9)
    p.end()
    return QIcon(pix)


class SettingsDialog(QDialog):
    """Comic-book styled settings dialog with ko/en/ja language selector."""

    def __init__(self, config: AppConfig, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.config = config
        s = get_strings(config.language)
        self.setWindowTitle(s["settings_title"])
        self.setMinimumWidth(420)
        self.setStyleSheet(
            "QDialog { background-color: #FFFFFF; color: #09090B; border: 3px solid #09090B; }"
            "QLabel { color: #09090B; font-size: 13px; font-weight: 800; }"
            "QSpinBox, QComboBox { background-color: #F4F4F5; color: #09090B; "
            "padding: 7px 10px; border: 2.5px solid #09090B; font-size: 13px; font-weight: 700; }"
            "QSpinBox:focus, QComboBox:focus { background-color: #FEF9C3; }"
            "QComboBox QAbstractItemView { background-color: #FFFFFF; color: #09090B; "
            "selection-background-color: #00E5FF; selection-color: #09090B; border: 2.5px solid #09090B; }"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        header = QLabel(s["settings_header"])
        header.setStyleSheet(
            "background-color: #FFE600; color: #09090B; border: 2.5px solid #09090B; "
            "padding: 6px 12px; font-size: 15px; font-weight: 900; font-style: italic;"
        )
        layout.addWidget(header)

        form = QFormLayout()
        form.setVerticalSpacing(12)
        form.setHorizontalSpacing(14)

        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 180)
        self.interval_spin.setValue(config.interval_minutes)
        self.interval_spin.setSuffix(s["suffix_min"])
        form.addRow(s["lbl_interval"], self.interval_spin)

        self.snooze_spin = QSpinBox()
        self.snooze_spin.setRange(0, 5)
        self.snooze_spin.setValue(config.max_snoozes)
        self.snooze_spin.setSuffix(s["suffix_cnt"])
        form.addRow(s["lbl_snooze"], self.snooze_spin)

        self.lang_combo = QComboBox()
        self.lang_combo.addItem("Auto (System)", "auto")
        self.lang_combo.addItem("한국어 (Korean)", "ko")
        self.lang_combo.addItem("English", "en")
        self.lang_combo.addItem("日本語 (Japanese)", "ja")
        idx = self.lang_combo.findData(config.language)
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        form.addRow(s["lbl_lang"], self.lang_combo)

        layout.addLayout(form)

        stats_label = QLabel(
            s["stats_fmt"].format(today=config.today_breaks, streak=config.streak_days)
        )
        stats_label.setStyleSheet(
            "background-color: #E0F2FE; color: #09090B; border: 2px solid #09090B; "
            "padding: 6px 10px; font-size: 12px; font-weight: 800;"
        )
        layout.addWidget(stats_label)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        btn_row.addStretch()

        cancel_btn = QPushButton(s["btn_cancel"])
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet(
            "QPushButton { background-color: #FFFFFF; color: #09090B; padding: 8px 18px; "
            "border: 2.5px solid #09090B; font-size: 13px; font-weight: 800; }"
            "QPushButton:hover { background-color: #F4F4F5; }"
        )
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton(s["btn_save"])
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.setStyleSheet(
            "QPushButton { background-color: #00E5FF; color: #09090B; padding: 8px 22px; "
            "border: 2.5px solid #09090B; font-size: 13px; font-weight: 900; font-style: italic; }"
            "QPushButton:hover { background-color: #FFE600; }"
        )
        save_btn.clicked.connect(self._save_and_accept)

        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def _save_and_accept(self) -> None:
        self.config.interval_minutes = self.interval_spin.value()
        self.config.max_snoozes = self.snooze_spin.value()
        self.config.language = str(self.lang_combo.currentData())
        self.config.save()
        self.accept()


class FloatingTimerWidget(QWidget):
    """Always-on-top comic-book HUD widget showing remaining work time."""

    IDLE_PAUSE_THRESHOLD_SEC = 300.0  # 5 minutes without user input

    def __init__(
        self,
        config: AppConfig,
        demo_lock: bool = False,
        interval_override: Optional[int] = None,
        lang_override: Optional[str] = None,
    ) -> None:
        super().__init__()
        self.config = config
        self._interval_override = interval_override
        self._lang_override = lang_override
        self.total_seconds = max(60, self._active_interval() * 60)
        self.remaining_seconds = self.total_seconds
        self.snoozes_used = 0
        self.paused = False
        self._auto_idle_paused = False
        self._drag_offset: Optional[QPoint] = None
        self._lock_window: Optional[BreakLockOverlay] = None
        self._accent_hex = "#00E5FF"
        self._ratio = 1.0
        self._last_mono = time.monotonic()
        self._base_pos: Optional[QPoint] = None
        self.tray: Optional[QSystemTrayIcon] = None
        self._tray_menu: Optional[QMenu] = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(266, 84)

        screen_geo = QApplication.primaryScreen().availableGeometry()
        wx = max(screen_geo.left() + 20, min(config.widget_x, screen_geo.right() - self.width() - 20))
        wy = max(screen_geo.top() + 20, min(config.widget_y, screen_geo.bottom() - self.height() - 20))
        if config.widget_x == 40 and config.widget_y == 40:
            wx = screen_geo.right() - self.width() - 28
            wy = screen_geo.top() + 68
        self.move(wx, wy)
        self._base_pos = self.pos()

        self._build_ui()
        self._setup_tray()
        self._refresh_display()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)

        if demo_lock:
            QTimer.singleShot(250, self.trigger_break)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 8, 14, 14)
        outer.setSpacing(6)

        top_row = QHBoxLayout()
        top_row.setSpacing(7)

        self.badge_label = QLabel("FOCUS")
        self.badge_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge_label.setStyleSheet(
            "background-color: #00E5FF; color: #09090B; border: 2px solid #09090B; "
            "padding: 2px 7px; font-size: 10px; font-weight: 900; font-style: italic;"
        )
        top_row.addWidget(self.badge_label)

        self.time_label = QLabel("45:00")
        self.time_label.setStyleSheet(
            "color: #09090B; font-size: 22px; font-weight: 900; font-style: italic; "
            "font-family: 'Segoe UI', Consolas, sans-serif; border: none;"
        )
        top_row.addWidget(self.time_label)
        top_row.addStretch()

        self.pause_btn = QPushButton("II")
        self.pause_btn.setFixedSize(26, 26)
        self.pause_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pause_btn.setStyleSheet(
            "QPushButton { background-color: #FFE600; color: #09090B; "
            "font-size: 11px; font-weight: 900; border: 2px solid #09090B; }"
            "QPushButton:hover { background-color: #00E5FF; }"
        )
        self.pause_btn.clicked.connect(self._toggle_pause)
        top_row.addWidget(self.pause_btn)

        self.menu_btn = QPushButton("⋯")
        self.menu_btn.setFixedSize(26, 26)
        self.menu_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.menu_btn.setStyleSheet(
            "QPushButton { background-color: #FFFFFF; color: #09090B; "
            "font-size: 14px; font-weight: 900; border: 2px solid #09090B; }"
            "QPushButton:hover { background-color: #FFE600; }"
        )
        self.menu_btn.clicked.connect(self._open_menu)
        top_row.addWidget(self.menu_btn)

        outer.addLayout(top_row)
        outer.addStretch()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#09090B"))
        p.drawRect(8, 8, self.width() - 12, self.height() - 12)

        card_w = self.width() - 12
        card_h = self.height() - 12
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(QColor("#09090B"), 3))
        p.drawRect(2, 2, card_w, card_h)

        bar_x, bar_y = 10, card_h - 12
        bar_w, bar_h = card_w - 16, 8
        p.setBrush(QColor("#18181B"))
        p.setPen(QPen(QColor("#09090B"), 2))
        p.drawRect(bar_x, bar_y, bar_w, bar_h)

        fill_w = max(0, int((bar_w - 2) * self._ratio))
        if fill_w > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(self._accent_hex))
            p.drawRect(bar_x + 1, bar_y + 1, fill_w, bar_h - 2)
        p.end()

    def _active_interval(self) -> int:
        return self._interval_override if self._interval_override else self.config.interval_minutes

    def _active_language(self) -> str:
        return self._lang_override if self._lang_override else self.config.language

    def _setup_tray(self) -> None:
        s = get_strings(self._active_language(), self._active_interval())
        if self.tray is None:
            self.tray = QSystemTrayIcon(_create_tray_icon(), self)
            self.tray.show()
        self.tray.setToolTip(s["tray_tooltip"])
        self._tray_menu = QMenu()
        self._tray_menu.addAction(s["tray_toggle"], self._toggle_visibility)
        self._tray_menu.addAction(s["menu_break_now"], self.trigger_break)
        self._tray_menu.addAction(s["menu_settings"], self._open_settings)
        self._tray_menu.addSeparator()
        self._tray_menu.addAction(s["menu_quit"], QApplication.quit)
        self.tray.setContextMenu(self._tray_menu)

    def _toggle_visibility(self) -> None:
        self.setVisible(not self.isVisible())

    def _tick(self) -> None:
        now = time.monotonic()
        raw_elapsed = int(round(now - self._last_mono))
        self._last_mono = now
        # Clamp sleep/hibernate jump so waking up doesn't instantly trigger a break
        elapsed = 1 if raw_elapsed > 5 else max(1, raw_elapsed)

        if self.paused or self._lock_window is not None:
            return

        idle_sec = _get_idle_seconds()
        if idle_sec >= self.IDLE_PAUSE_THRESHOLD_SEC:
            if not self._auto_idle_paused:
                self._auto_idle_paused = True
                self._refresh_display()
            return
        elif self._auto_idle_paused:
            self._auto_idle_paused = False
            self.remaining_seconds = self.total_seconds
            self._refresh_display()
            return

        if self.remaining_seconds > 0:
            self.remaining_seconds = max(0, self.remaining_seconds - elapsed)
            self._refresh_display()
        if self.remaining_seconds <= 0:
            self.trigger_break()

    def _refresh_display(self) -> None:
        s = get_strings(self._active_language(), self._active_interval())
        mins, secs = divmod(max(0, self.remaining_seconds), 60)
        self.time_label.setText(f"{mins:02d}:{secs:02d}")
        self._ratio = self.remaining_seconds / max(1, self.total_seconds)

        if self.paused or self._auto_idle_paused:
            self._accent_hex = "#E4E4E7"
            status_text = s["badge_idle"] if self._auto_idle_paused else s["badge_paused"]
            text_color = "#09090B"
            self.pause_btn.setText("▶")
        elif self.remaining_seconds <= 60:
            self._accent_hex = "#FF2A85"
            status_text = s["badge_break"]
            text_color = "#FFFFFF"
            self.pause_btn.setText("II")
            if self._base_pos is not None and self._drag_offset is None:
                dx = 2 if (self.remaining_seconds % 2 == 0) else -2
                self.move(self._base_pos.x() + dx, self._base_pos.y())
        elif self.remaining_seconds <= 300:
            self._accent_hex = "#FFE600"
            status_text = s["badge_soon"]
            text_color = "#09090B"
            self.pause_btn.setText("II")
        else:
            self._accent_hex = "#00E5FF"
            status_text = s["badge_focus"]
            text_color = "#09090B"
            self.pause_btn.setText("II")

        self.badge_label.setText(status_text)
        self.badge_label.setStyleSheet(
            f"background-color: {self._accent_hex}; color: {text_color}; border: 2px solid #09090B; "
            "padding: 2px 7px; font-size: 10px; font-weight: 900; font-style: italic;"
        )
        self.update()

    def _open_menu(self) -> None:
        s = get_strings(self._active_language(), self._active_interval())
        menu = QMenu(self)
        menu.setStyleSheet(
            "QMenu { background-color: #FFFFFF; color: #09090B; border: 3px solid #09090B; padding: 4px; }"
            "QMenu::item { padding: 7px 16px; font-size: 13px; font-weight: 700; }"
            "QMenu::item:selected { background-color: #FFE600; color: #09090B; }"
            "QMenu::separator { height: 2px; background: #09090B; margin: 4px 6px; }"
        )
        menu.addAction(s["menu_break_now"], self.trigger_break)

        can_snooze = self.snoozes_used < self.config.max_snoozes
        snooze_act = QAction(
            s["menu_snooze"].format(left=self.config.max_snoozes - self.snoozes_used),
            menu,
        )
        snooze_act.setEnabled(can_snooze)
        snooze_act.triggered.connect(self._snooze)
        menu.addAction(snooze_act)

        pause_text = s["menu_resume"] if self.paused else s["menu_pause"]
        menu.addAction(pause_text, self._toggle_pause)
        menu.addSeparator()
        menu.addAction(
            s["stats_fmt"].format(today=self.config.today_breaks, streak=self.config.streak_days),
            self._open_settings,
        )
        menu.addAction(s["menu_settings"], self._open_settings)
        menu.addAction(s["menu_quit"], QApplication.quit)
        menu.exec(self.menu_btn.mapToGlobal(QPoint(0, self.menu_btn.height() + 4)))

    def _snooze(self) -> None:
        if self.snoozes_used >= self.config.max_snoozes:
            return
        self.snoozes_used += 1
        self.remaining_seconds += self.config.snooze_minutes * 60
        self.total_seconds = max(self.total_seconds, self.remaining_seconds)
        self._refresh_display()

    def _toggle_pause(self) -> None:
        self.paused = not self.paused
        self._last_mono = time.monotonic()
        self._refresh_display()

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self.config, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._interval_override = None
            self._lang_override = None
            self.total_seconds = max(60, self._active_interval() * 60)
            self.remaining_seconds = self.total_seconds
            self.snoozes_used = 0
            self._setup_tray()
            self._refresh_display()

    def trigger_break(self) -> None:
        if self._lock_window is not None:
            return
        if self._base_pos is not None:
            self.move(self._base_pos)
        self.hide()
        can_snooze = self.snoozes_used < self.config.max_snoozes
        self._lock_window = BreakLockOverlay(
            self.config,
            can_snooze,
            self._on_break_closed,
            interval_minutes=self._active_interval(),
        )
        self._lock_window.start()

    def _on_break_closed(self, result: str) -> None:
        self._lock_window = None
        self._last_mono = time.monotonic()
        if result == "complete":
            self.config.record_break_completed()
            self.total_seconds = max(60, self._active_interval() * 60)
            self.remaining_seconds = self.total_seconds
            self.snoozes_used = 0
        elif result == "snooze" and self.snoozes_used < self.config.max_snoozes:
            self.snoozes_used += 1
            self.remaining_seconds = self.config.snooze_minutes * 60
            self.total_seconds = max(60, self.remaining_seconds)
        else:
            self.total_seconds = max(60, self._active_interval() * 60)
            self.remaining_seconds = self.total_seconds
        self._refresh_display()
        self.show()

    def get_status_dict(self) -> dict:
        return {
            "running": True,
            "paused": self.paused or self._auto_idle_paused,
            "remaining_seconds": self.remaining_seconds,
            "language": self._active_language(),
            "today_breaks": self.config.today_breaks,
            "streak_days": self.config.streak_days,
        }

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        if self._drag_offset is not None:
            self._drag_offset = None
            pos = self.pos()
            self._base_pos = pos
            self.config.widget_x = pos.x()
            self.config.widget_y = pos.y()
            self.config.save()
            event.accept()

    def contextMenuEvent(self, event) -> None:
        self._open_menu()
