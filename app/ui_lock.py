"""Comic-book pop-art stretch checklist popup using QtWebEngine."""

from __future__ import annotations

import json
from typing import Callable

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QVBoxLayout, QWidget

from app.config import AppConfig
from app.i18n import get_strings

BREAK_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
  html, body {
    width: 100%; height: 100%; overflow: hidden;
    font-family: 'Pretendard', 'Segoe UI', 'Malgun Gothic', 'Yu Gothic UI', sans-serif;
    background: #FFE600;
    color: #09090B;
  }

  .comic-bg {
    position: fixed; inset: 0; pointer-events: none;
    background:
      radial-gradient(#09090B 1.6px, transparent 1.6px) 0 0 / 16px 16px,
      linear-gradient(125deg, #00E5FF 0%, #00E5FF 42%, #FFE600 42%, #FFE600 76%, #FF2A85 76%, #FF2A85 100%);
    opacity: 0.95;
  }
  .comic-halftone-fade {
    position: fixed; inset: 0; pointer-events: none;
    background: radial-gradient(circle at 50% 50%, rgba(255,255,255,0.16) 0%, rgba(9,9,11,0.18) 100%);
  }

  .shell {
    position: relative; z-index: 1;
    width: 100%; height: 100%;
    max-width: 980px; margin: 0 auto;
    padding: 32px 36px;
    display: flex; flex-direction: column; justify-content: center; gap: 22px;
  }

  .hud {
    display: flex; align-items: center; justify-content: space-between;
    background: #FFFFFF;
    border: 4px solid #09090B;
    box-shadow: 8px 8px 0 #09090B;
    padding: 12px 24px;
    transform: rotate(-0.5deg);
  }
  .hud-left { display: flex; align-items: center; gap: 14px; }
  .sfx-tag {
    background: #FF2A85; color: #FFFFFF;
    border: 3px solid #09090B; box-shadow: 4px 4px 0 #09090B;
    padding: 5px 14px;
    font-size: 16px; font-weight: 900; font-style: italic;
    transform: skewX(-10deg);
  }
  .hud-title { font-size: 18px; font-weight: 900; color: #09090B; }

  .energy-wrap { display: flex; align-items: center; gap: 12px; }
  .energy-label { font-size: 14px; font-weight: 900; font-style: italic; }
  .energy-bar {
    width: 180px; height: 22px;
    background: #18181B; border: 3px solid #09090B;
    padding: 2px;
  }
  .energy-fill {
    width: 0%; height: 100%;
    background: repeating-linear-gradient(
      -45deg, #00E5FF, #00E5FF 10px, #38BDF8 10px, #38BDF8 20px
    );
    transition: width 0.22s ease;
  }
  .energy-pct { font-size: 18px; font-weight: 900; font-style: italic; min-width: 48px; text-align: right; }

  .main-card {
    background: #FFFFFF;
    border: 4px solid #09090B;
    box-shadow: 12px 12px 0 #09090B;
    padding: 30px 32px;
    display: flex; flex-direction: column; gap: 22px;
    position: relative; overflow: hidden;
  }
  .main-card::before {
    content: ""; position: absolute; top: 0; right: 0; width: 180px; height: 180px;
    background: radial-gradient(#FF2A85 1.5px, transparent 1.5px) 0 0 / 8px 8px;
    opacity: 0.22; pointer-events: none;
  }

  .card-head { display: flex; flex-direction: column; gap: 8px; }
  .mission-kicker {
    display: inline-block; align-self: flex-start;
    background: #FFE600; color: #09090B;
    border: 3px solid #09090B; box-shadow: 3px 3px 0 #09090B;
    padding: 4px 12px; font-size: 12px; font-weight: 900; font-style: italic;
    transform: skewX(-8deg);
  }
  .mission-title { font-size: 32px; font-weight: 900; color: #09090B; letter-spacing: -0.02em; }
  .mission-desc { font-size: 15px; font-weight: 700; color: #3F3F46; }

  /* Checklist items */
  .checklist { display: flex; flex-direction: column; gap: 12px; }
  .check-item {
    display: flex; align-items: center; gap: 14px;
    background: #F4F4F5;
    border: 3px solid #09090B; box-shadow: 5px 5px 0 #09090B;
    padding: 14px 18px; cursor: pointer;
    transition: transform 0.08s ease, background 0.15s ease;
  }
  .check-item:hover { background: #FEF9C3; }
  .check-item:active { transform: translate(2px, 2px); }
  .check-item.checked { background: #CCFBF1; }
  .check-box {
    width: 28px; height: 28px; flex-shrink: 0;
    background: #FFFFFF; border: 3px solid #09090B;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; font-weight: 900; color: #09090B;
  }
  .check-item.checked .check-box { background: #00E5FF; }
  .check-text { font-size: 16px; font-weight: 800; color: #09090B; }
  .check-item.checked .check-text { color: #0F766E; }

  /* Mascot + Bubble + SFX */
  .bottom-row { display: flex; align-items: center; gap: 16px; }
  .mascot-box {
    width: 80px; height: 80px; flex-shrink: 0;
    background: #FFE600; border: 3px solid #09090B; box-shadow: 4px 4px 0 #09090B;
    display: flex; align-items: center; justify-content: center;
  }
  .speech-bubble {
    flex: 1; background: #FFFFFF; border: 4px solid #09090B;
    border-radius: 22px; box-shadow: 6px 6px 0 #09090B;
    padding: 14px 18px;
  }
  .bubble-sfx {
    font-size: 22px; font-weight: 900; font-style: italic;
    text-shadow: 2px 2px 0 #FFE600;
  }
  .bubble-sub { font-size: 13px; font-weight: 700; color: #3F3F46; margin-top: 4px; }

  #sfx-sticker {
    position: fixed; top: 22%; right: 14%; z-index: 10;
    transform: scale(0) rotate(-8deg);
    background: #FF2A85; color: #FFFFFF;
    border: 4px solid #09090B; box-shadow: 6px 6px 0 #09090B;
    padding: 10px 24px; font-size: 36px; font-weight: 900; font-style: italic;
    pointer-events: none; opacity: 0;
    transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.2s ease;
  }
  #sfx-sticker.show { transform: scale(1) rotate(-6deg); opacity: 1; }

  .actions { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
  .actions-left { display: flex; gap: 12px; }
  .btn {
    border: 3.5px solid #09090B; box-shadow: 5px 5px 0 #09090B;
    padding: 12px 22px; background: #FFFFFF; color: #09090B;
    font-family: inherit; font-size: 14px; font-weight: 900;
    cursor: pointer; transition: transform 0.08s ease, box-shadow 0.08s ease;
  }
  .btn:hover { background: #FFE600; }
  .btn:active { transform: translate(3px, 3px); box-shadow: 2px 2px 0 #09090B; }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; background: #E4E4E7; }
  .btn-finish { background: #E4E4E7; color: #71717A; cursor: not-allowed; }
  .btn-finish.ready { background: #00E5FF; color: #09090B; cursor: pointer; }
  .btn-finish.ready:hover { background: #FFE600; }
</style>
</head>
<body>
  <div class="comic-bg"></div>
  <div class="comic-halftone-fade"></div>
  <div id="sfx-sticker">POW!</div>

  <div class="shell">
    <div class="hud">
      <div class="hud-left">
        <div class="sfx-tag" id="hud-sfx">BREAK!</div>
        <div class="hud-title" id="hud-title">45분이 지났어요!</div>
      </div>
      <div class="energy-wrap">
        <span class="energy-label">POWER</span>
        <div class="energy-bar"><div class="energy-fill" id="hp-fill"></div></div>
        <span class="energy-pct" id="hp-pct">0%</span>
      </div>
    </div>

    <div class="main-card">
      <div class="card-head">
        <div class="mission-kicker" id="quest-kicker">ISSUE #01 · STRETCH CHECK</div>
        <h1 class="mission-title" id="quest-title">잠깐 자리에서 몸 풀기</h1>
        <p class="mission-desc" id="quest-desc">아래 동작을 따라 한 뒤 하나씩 체크해 주세요.</p>
      </div>

      <div class="checklist">
        <div class="check-item" id="item-0" onclick="toggleCheck(0)">
          <div class="check-box" id="box-0"></div>
          <div class="check-text" id="txt-0">목 좌우로 천천히 기울여 풀기 (10초)</div>
        </div>
        <div class="check-item" id="item-1" onclick="toggleCheck(1)">
          <div class="check-box" id="box-1"></div>
          <div class="check-text" id="txt-1">자리에서 일어나 양팔 만세 기지개 켜기</div>
        </div>
        <div class="check-item" id="item-2" onclick="toggleCheck(2)">
          <div class="check-box" id="box-2"></div>
          <div class="check-text" id="txt-2">물 한 잔 마시고 먼 곳 바라보기</div>
        </div>
      </div>

      <div class="bottom-row">
        <div class="mascot-box">
          <svg width="62" height="62" viewBox="0 0 80 80">
            <rect x="16" y="14" width="48" height="52" rx="18" fill="#00E5FF" stroke="#09090B" stroke-width="4"/>
            <g id="eyes-sleepy">
              <line x1="27" y1="36" x2="35" y2="36" stroke="#09090B" stroke-width="4" stroke-linecap="round"/>
              <line x1="45" y1="36" x2="53" y2="36" stroke="#09090B" stroke-width="4" stroke-linecap="round"/>
              <circle cx="40" cy="49" r="3.5" fill="#09090B"/>
            </g>
            <g id="eyes-active" style="display:none;">
              <circle cx="31" cy="35" r="4" fill="#09090B"/>
              <circle cx="49" cy="35" r="4" fill="#09090B"/>
              <path d="M 33 47 Q 40 54 47 47" fill="none" stroke="#09090B" stroke-width="3.5" stroke-linecap="round"/>
            </g>
            <g id="eyes-hero" style="display:none;">
              <polygon points="31,29 33,34 38,34 34,37 35,42 31,39 27,42 28,37 24,34 29,34" fill="#FF2A85" stroke="#09090B" stroke-width="1.5"/>
              <polygon points="49,29 51,34 56,34 52,37 53,42 49,39 45,42 46,37 42,34 47,34" fill="#FF2A85" stroke="#09090B" stroke-width="1.5"/>
              <path d="M 32 48 Q 40 57 48 48" fill="none" stroke="#09090B" stroke-width="4" stroke-linecap="round"/>
            </g>
          </svg>
        </div>
        <div class="speech-bubble">
          <div class="bubble-sfx" id="bubble-main">HEY! 스트레칭 시간!</div>
          <div class="bubble-sub" id="bubble-sub">가볍게 몸을 풀고 체크박스를 눌러주세요.</div>
        </div>
      </div>
    </div>

    <div class="actions">
      <div class="actions-left">
        <button class="btn" id="btn-snooze" onclick="triggerAction('snooze')">5분만 미루기</button>
        <button class="btn" id="btn-skip" onclick="triggerAction('skip')">그냥 닫기</button>
      </div>
      <button class="btn btn-finish" id="btn-finish" onclick="if(this.classList.contains('ready')) triggerAction('complete')">완료! 다음 45분 시작</button>
    </div>
  </div>

  <script>
    let checked = [false, false, false];
    let strings = {};
    let stickerTimer = null;

    function triggerAction(name) {
      document.title = 'mb-action:' + name + ':' + Date.now();
    }

    function showSticker(text) {
      const el = document.getElementById('sfx-sticker');
      el.textContent = text;
      el.classList.add('show');
      if (stickerTimer) clearTimeout(stickerTimer);
      stickerTimer = setTimeout(() => el.classList.remove('show'), 750);
    }

    window.initBreakUI = function(s, canSnooze) {
      strings = s;
      document.getElementById('hud-sfx').textContent = s.hud_sfx;
      document.getElementById('hud-title').textContent = s.hud_title;
      document.getElementById('quest-kicker').textContent = s.quest_kicker;
      document.getElementById('quest-title').textContent = s.quest_title;
      document.getElementById('quest-desc').textContent = s.quest_desc;
      document.getElementById('txt-0').textContent = s.check_1;
      document.getElementById('txt-1').textContent = s.check_2;
      document.getElementById('txt-2').textContent = s.check_3;
      document.getElementById('btn-snooze').textContent = s.btn_snooze;
      document.getElementById('btn-snooze').disabled = !canSnooze;
      document.getElementById('btn-skip').textContent = s.btn_skip;
      document.getElementById('btn-finish').textContent = s.btn_finish;
      renderProgress(false);
    };

    function toggleCheck(idx) {
      checked[idx] = !checked[idx];
      const item = document.getElementById('item-' + idx);
      const box = document.getElementById('box-' + idx);
      item.classList.toggle('checked', checked[idx]);
      box.textContent = checked[idx] ? '✓' : '';
      renderProgress(checked[idx]);
    }

    function renderProgress(justChecked) {
      const count = checked.filter(Boolean).length;
      const pct = Math.round((count / 3) * 100);
      document.getElementById('hp-pct').textContent = pct + '%';
      document.getElementById('hp-fill').style.width = pct + '%';

      document.getElementById('eyes-sleepy').style.display = count === 0 ? 'block' : 'none';
      document.getElementById('eyes-active').style.display = (count > 0 && count < 3) ? 'block' : 'none';
      document.getElementById('eyes-hero').style.display = count === 3 ? 'block' : 'none';

      const finishBtn = document.getElementById('btn-finish');
      finishBtn.classList.toggle('ready', count === 3);

      if (count === 0) {
        document.getElementById('bubble-main').textContent = strings.bubble_start || '';
        document.getElementById('bubble-sub').textContent = strings.bubble_start_sub || '';
      } else if (count < 3) {
        document.getElementById('bubble-main').textContent = strings.bubble_mid || '';
        document.getElementById('bubble-sub').textContent = strings.bubble_mid_sub || '';
        if (justChecked) showSticker(count === 1 ? 'POW!' : 'BOUNCE!');
      } else {
        document.getElementById('bubble-main').textContent = strings.bubble_done || '';
        document.getElementById('bubble-sub').textContent = strings.bubble_done_sub || '';
        if (justChecked) showSticker('CLEAR!');
      }
    }
  </script>
</body>
</html>
"""


class _SecondaryBackdrop(QWidget):
    """Comic halftone backdrop covering non-primary monitors during a break."""

    def __init__(self, geometry) -> None:
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:1, "
            "stop:0 #00E5FF, stop:0.5 #FFE600, stop:1 #FF2A85);"
        )
        self.setGeometry(geometry)


class BreakLockOverlay(QWidget):
    """Fullscreen comic-book break checklist popup."""

    def __init__(
        self,
        config: AppConfig,
        can_snooze: bool,
        on_closed: Callable[[str], None],
        interval_minutes: int = 45,
    ) -> None:
        super().__init__()
        self.config = config
        self.can_snooze = can_snooze
        self.on_closed = on_closed
        self.interval_minutes = interval_minutes
        self._backdrops: list[_SecondaryBackdrop] = []
        self._closed = False

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )

        primary = QGuiApplication.primaryScreen()
        for scr in QGuiApplication.screens():
            if scr != primary:
                bd = _SecondaryBackdrop(scr.geometry())
                bd.show()
                self._backdrops.append(bd)

        self.setGeometry(primary.geometry())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.webview = QWebEngineView(self)
        self.webview.loadFinished.connect(self._on_page_loaded)
        self.webview.titleChanged.connect(self._on_title_changed)
        self.webview.setHtml(BREAK_HTML, QUrl("about:blank"))
        layout.addWidget(self.webview)

        esc_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc_shortcut.setContext(Qt.ShortcutContext.ApplicationShortcut)
        esc_shortcut.activated.connect(lambda: self._finish("skip"))

    def _on_page_loaded(self, ok: bool) -> None:
        s_js = json.dumps(
            get_strings(self.config.language, self.interval_minutes),
            ensure_ascii=False,
        )
        can_js = "true" if self.can_snooze else "false"
        self.webview.page().runJavaScript(f"window.initBreakUI({s_js}, {can_js});")

    def start(self) -> None:
        self.showFullScreen()
        self.raise_()
        self.activateWindow()

    def _on_title_changed(self, title: str) -> None:
        if not title.startswith("mb-action:"):
            return
        parts = title.split(":")
        action = parts[1] if len(parts) > 1 else ""
        if action in ("complete", "snooze", "skip"):
            self._finish(action)

    def _finish(self, result: str) -> None:
        if self._closed:
            return
        self._closed = True
        for bd in self._backdrops:
            bd.close()
            bd.deleteLater()
        self._backdrops.clear()
        self.webview.deleteLater()
        self.close()
        self.deleteLater()
        self.on_closed(result)

    def closeEvent(self, event) -> None:
        if not self._closed:
            self._finish("skip")
            event.accept()
            return
        super().closeEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self._finish("skip")
            return
        super().keyPressEvent(event)
