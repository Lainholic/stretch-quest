"""Internationalization strings for Korean, English, and Japanese."""

from __future__ import annotations

import locale

STRINGS = {
    "ko": {
        "lang_name": "한국어",
        "hud_sfx": "BREAK!",
        "hud_title": "{minutes}분이 지났어요! 잠깐 스트레칭 체크하고 가실래요?",
        "quest_kicker": "ISSUE #01 · STRETCH CHECK",
        "quest_title": "잠깐 자리에서 몸 풀기",
        "quest_desc": "아래 동작을 따라 한 뒤 하나씩 체크해 주세요. 모두 체크하면 퀘스트가 완료됩니다!",
        "check_1": "목 좌우로 천천히 기울여 풀기 (10초)",
        "check_2": "자리에서 일어나 양팔 만세 기지개 켜기",
        "check_3": "물 한 잔 마시고 먼 곳 바라보기",
        "progress_label": "CHECKLIST PROGRESS",
        "clear_suffix": "% CLEAR",
        "bubble_start": "HEY! 스트레칭 시간!",
        "bubble_start_sub": "가볍게 몸을 풀고 체크박스를 눌러주세요.",
        "bubble_mid": "NICE! 조금만 더!",
        "bubble_mid_sub": "어깨와 허리도 쭉 펴주세요!",
        "bubble_done": "CLEAR!! 체력 100% 회복!",
        "bubble_done_sub": "좋아요! 이제 다음 {minutes}분 집중을 시작해 볼까요?",
        "btn_snooze": "5분만 미루기",
        "btn_skip": "그냥 닫기",
        "btn_finish": "완료! 다음 {minutes}분 시작",
        "settings_title": "StretchQuest 설정",
        "settings_header": "ISSUE SETTINGS // 환경 설정",
        "lbl_interval": "알림 타이머 간격",
        "suffix_min": " 분",
        "lbl_snooze": "5분 미루기 한도",
        "suffix_cnt": " 회",
        "lbl_lang": "언어 / Language / 言語",
        "stats_fmt": "오늘 휴식: {today}회  |  연속 달성: {streak}일",
        "btn_cancel": "취소",
        "btn_save": "저장하기!",
        "menu_break_now": "지금 바로 스트레칭!",
        "menu_snooze": "5분 미루기 ({left}회 남음)",
        "menu_pause": "일시정지",
        "menu_resume": "타이머 재개",
        "menu_settings": "설정...",
        "menu_quit": "종료",
        "tray_toggle": "위젯 보이기/숨기기",
        "tray_tooltip": "StretchQuest - 스트레칭 타이머",
        "badge_focus": "FOCUS",
        "badge_soon": "SOON",
        "badge_break": "BREAK!",
        "badge_paused": "PAUSED",
        "badge_idle": "IDLE",
    },
    "en": {
        "lang_name": "English",
        "hud_sfx": "BREAK!",
        "hud_title": "{minutes} min passed! Ready for a quick stretch check?",
        "quest_kicker": "ISSUE #01 · STRETCH CHECK",
        "quest_title": "Quick Desk Stretch",
        "quest_desc": "Do each quick movement below and check it off to recharge your focus!",
        "check_1": "Gently tilt neck left and right (10s)",
        "check_2": "Stand up and reach both arms overhead",
        "check_3": "Drink a sip of water & rest your eyes",
        "progress_label": "CHECKLIST PROGRESS",
        "clear_suffix": "% CLEAR",
        "bubble_start": "HEY! Stretch time!",
        "bubble_start_sub": "Loosen up your shoulders and check the boxes.",
        "bubble_mid": "NICE! Keep going!",
        "bubble_mid_sub": "Stretch your back and take a deep breath!",
        "bubble_done": "CLEAR!! Fully recharged!",
        "bubble_done_sub": "Awesome! Ready for your next {minutes}-min focus session.",
        "btn_snooze": "Snooze 5m",
        "btn_skip": "Skip",
        "btn_finish": "Done! Start Next {minutes}m",
        "settings_title": "StretchQuest Settings",
        "settings_header": "ISSUE SETTINGS // PREFERENCES",
        "lbl_interval": "Break Interval",
        "suffix_min": " min",
        "lbl_snooze": "Max Snoozes (5m)",
        "suffix_cnt": " times",
        "lbl_lang": "Language / 언어 / 言語",
        "stats_fmt": "Today: {today} breaks  |  Streak: {streak} days",
        "btn_cancel": "Cancel",
        "btn_save": "Save!",
        "menu_break_now": "Take a Break Now!",
        "menu_snooze": "Snooze 5 min ({left} left)",
        "menu_pause": "Pause",
        "menu_resume": "Resume",
        "menu_settings": "Settings...",
        "menu_quit": "Quit",
        "tray_toggle": "Show / Hide Widget",
        "tray_tooltip": "StretchQuest - Stretch Timer",
        "badge_focus": "FOCUS",
        "badge_soon": "SOON",
        "badge_break": "BREAK!",
        "badge_paused": "PAUSED",
        "badge_idle": "IDLE",
    },
    "ja": {
        "lang_name": "日本語",
        "hud_sfx": "BREAK!",
        "hud_title": "{minutes}分経過！軽くストレッチしてチェックしましょう！",
        "quest_kicker": "ISSUE #01 · STRETCH CHECK",
        "quest_title": "サクッとデスクストレッチ",
        "quest_desc": "下の動きをやってチェックを入れてください。全部チェックするとクリア！",
        "check_1": "首を左右にゆっくり傾けてほぐす（10秒）",
        "check_2": "立ち上がって両腕を上に大きく伸ばす",
        "check_3": "お水を一口飲んで遠くを見て目を休める",
        "progress_label": "CHECKLIST PROGRESS",
        "clear_suffix": "% CLEAR",
        "bubble_start": "HEY! 休憩タイム！",
        "bubble_start_sub": "軽く体を動かしてチェックしてください。",
        "bubble_mid": "NICE! あと少し！",
        "bubble_mid_sub": "背中と肩もしっかり伸ばしましょう！",
        "bubble_done": "CLEAR!! パワー100%回復！",
        "bubble_done_sub": "ナイス！次の{minutes}分も集中して進みましょう！",
        "btn_snooze": "5分延長",
        "btn_skip": "スキップ",
        "btn_finish": "完了！次の{minutes}分開始",
        "settings_title": "StretchQuest 設定",
        "settings_header": "ISSUE SETTINGS // 環境設定",
        "lbl_interval": "タイマー間隔",
        "suffix_min": " 分",
        "lbl_snooze": "5分延長の上限",
        "suffix_cnt": " 回",
        "lbl_lang": "言語 / Language / 언어",
        "stats_fmt": "今日: {today}回  |  連続達成: {streak}日",
        "btn_cancel": "キャンセル",
        "btn_save": "保存する！",
        "menu_break_now": "今すぐストレッチ！",
        "menu_snooze": "5分延長（残り{left}回）",
        "menu_pause": "一時停止",
        "menu_resume": "再開",
        "menu_settings": "設定...",
        "menu_quit": "終了",
        "tray_toggle": "ウィジェット表示/非表示",
        "tray_tooltip": "StretchQuest - ストレッチタイマー",
        "badge_focus": "FOCUS",
        "badge_soon": "SOON",
        "badge_break": "BREAK!",
        "badge_paused": "PAUSED",
        "badge_idle": "IDLE",
    },
}


def resolve_language(pref: str) -> str:
    """Resolve 'auto' or explicit language code into 'ko', 'en', or 'ja'."""
    if pref in STRINGS:
        return pref
    try:
        loc = (locale.getlocale()[0] or "").lower()
    except Exception:
        loc = ""
    if loc.startswith("ko"):
        return "ko"
    if loc.startswith("ja") or "japanese" in loc:
        return "ja"
    if "korean" in loc:
        return "ko"
    return "en"


def get_strings(pref: str, interval_minutes: int = 45) -> dict[str, str]:
    raw = STRINGS[resolve_language(pref)]
    return {
        k: v.format(minutes=interval_minutes) if "{minutes}" in v else v
        for k, v in raw.items()
    }
