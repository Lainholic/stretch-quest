# StretchQuest

한국어 | [English](#english) | [日本語](#日本語)

장시간 코딩이나 PC 작업 중 45분마다 가볍게 몸을 풀 수 있게 도와주는 **코믹북 스타일 미니 타이머 위젯 & 스트레칭 체크 알림창**입니다.

![StretchQuest Break Popup](docs/screenshots/popup.png)

| Floating Timer Widget | Settings (KO / EN / JA) |
| :---: | :---: |
| ![Floating Timer Widget](docs/screenshots/widget.png) | ![Settings Dialog](docs/screenshots/settings.png) |

웹캠이나 복잡한 설정 없이 **화면에 뜨는 스트레칭 3가지 체크리스트**만 확인하면 바로 다음 집중 타이머로 넘어갑니다. **한국어 · English · 日本語** 3개국어를 지원합니다.

## 주요 기능

- **미니 플로팅 타이머 위젯**: 항상 위에 떠 있는 코믹북 HUD 위젯 (드래그 이동, 남은 시간 색상 변화, Windows 환경 5분 이상 미입력 시 자동 유휴 감지, 오늘 휴식 횟수 및 연속 달성일 기록)
- **전체화면 스트레칭 체크 알림창**: 목 풀기 · 만세 기지개 · 물 마시기 3가지를 체크하면 `POW! / BOUNCE! / CLEAR!` 연출과 함께 완료됩니다. 바쁠 때는 `5분만 미루기`, `그냥 닫기`, 또는 `ESC`로 바로 닫을 수 있습니다.
- **한·영·일 다국어 지원**: 시스템 언어 자동 감지 및 설정 창에서 즉시 전환 가능
- **로컬 설정 저장**: 설정과 통계는 사용자 홈 폴더의 `~/.stretch_quest/config.json`에만 저장됩니다.

## 설치 및 실행

Python 3.10 이상 환경에서 `PySide6` (QtWebEngine 포함, `PySide6-Essentials` 제외)를 설치하면 실행됩니다.

```bash
pip install -r requirements.txt
python app/main.py --detach
```

Windows에서는 `scripts/run.bat`을 더블클릭하면 콘솔 창 없이 바로 실행됩니다.

---

## English

A **comic-book style floating break timer & stretch checklist popup** for long coding or desk sessions. Supports **Korean, English, and Japanese**.

- **Floating HUD Widget**: Always-on-top draggable timer with color-coded countdown, Windows idle auto-pause (`GetLastInputInfo`), and local daily/streak stats (`~/.stretch_quest/config.json`).
- **Stretch Checklist Popup**: Check off 3 quick movements (neck tilt, overhead stretch, drink water & rest eyes) to recharge `POWER` to 100%, or snooze/skip anytime (`ESC` supported).
- **Install & Run**:
  ```bash
  pip install -r requirements.txt
  python app/main.py --detach
  ```
- **CLI Options**: `--interval <min>`, `--lang <auto|ko|en|ja>`, `--status`, `--stop`, `--demo-lock`, `--self-check`

---

## 日本語

長時間のコーディングやPC作業中に45分ごとにリフレッシュできる、**コミックブック風ミニタイマーウィジェット＆ストレッチチェック通知**です。**韓国語・英語・日本語**に対応しています。

- **フローティングHUDウィジェット**: 常に手前に表示されるタイマー（ドラッグ移動、残り時間に応じた色変化、Windows環境での無操作自動一時停止、ローカル統計 `~/.stretch_quest/config.json`）。
- **ストレッチチェック通知**: 3つの項目（首回し・背伸び・水分補給）にチェックを入れて完了するか、いつでも延長・スキップ（`ESC`対応）できます。
- **インストールと実行**:
  ```bash
  pip install -r requirements.txt
  python app/main.py --detach
  ```
