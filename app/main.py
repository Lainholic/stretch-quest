"""Entry point for StretchQuest with single-instance IPC and agent CLI options."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from PySide6.QtNetwork import QLocalServer, QLocalSocket  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from app.config import AppConfig  # noqa: E402
from app.i18n import resolve_language  # noqa: E402
from app.ui_widget import FloatingTimerWidget  # noqa: E402

IPC_SERVER_NAME = "stretch-quest-ipc-v1"


def _send_ipc_command(cmd: str, timeout_ms: int = 800) -> Optional[str]:
    sock = QLocalSocket()
    sock.connectToServer(IPC_SERVER_NAME)
    if not sock.waitForConnected(timeout_ms):
        return None
    sock.write(cmd.encode("utf-8"))
    sock.flush()
    if sock.waitForReadyRead(timeout_ms):
        resp = bytes(sock.readAll()).decode("utf-8", errors="replace")
    else:
        resp = ""
    sock.disconnectFromServer()
    return resp


def main() -> int:
    parser = argparse.ArgumentParser(description="StretchQuest - 45-min Stretch Break Timer")
    parser.add_argument("--interval", type=int, help="Override work interval in minutes")
    parser.add_argument("--lang", choices=["auto", "ko", "en", "ja"], help="UI language (auto/ko/en/ja)")
    parser.add_argument("--demo-lock", action="store_true", help="Open the break popup immediately")
    parser.add_argument("--self-check", action="store_true", help="Check PySide6 and config")
    parser.add_argument("--status", action="store_true", help="Query running instance status as JSON")
    parser.add_argument("--stop", action="store_true", help="Stop running MoveBreak instance")
    parser.add_argument("--detach", action="store_true", help="Launch detached background GUI process")
    args = parser.parse_args()

    if args.self_check:
        cfg = AppConfig.load()
        lang = resolve_language(args.lang or cfg.language)
        print(f"pyside6_ok=True lang={lang} interval={cfg.interval_minutes}")
        return 0

    if args.detach:
        cmd_args = [sys.executable, str(Path(__file__).resolve())]
        if args.interval and args.interval > 0:
            cmd_args.extend(["--interval", str(args.interval)])
        if args.lang:
            cmd_args.extend(["--lang", args.lang])
        if args.demo_lock:
            cmd_args.append("--demo-lock")
        kwargs: dict = {"cwd": str(ROOT_DIR)}
        if sys.platform == "win32":
            kwargs["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        subprocess.Popen(cmd_args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kwargs)
        print("StretchQuest started in detached mode.")
        return 0

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    if args.status:
        resp = _send_ipc_command("status")
        print(resp if resp is not None else json.dumps({"running": False}))
        return 0

    if args.stop:
        resp = _send_ipc_command("stop")
        print(resp if resp is not None else "StretchQuest is not running.")
        return 0

    existing = _send_ipc_command("lock" if args.demo_lock else "ping")
    if existing is not None:
        print("StretchQuest is already running.")
        return 0

    cfg = AppConfig.load()
    interval_override = args.interval if (args.interval and args.interval > 0) else None
    lang_override = args.lang if args.lang else None

    server = QLocalServer(app)
    server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
    if not server.listen(IPC_SERVER_NAME):
        QLocalServer.removeServer(IPC_SERVER_NAME)
        server.listen(IPC_SERVER_NAME)

    widget = FloatingTimerWidget(
        cfg,
        demo_lock=args.demo_lock,
        interval_override=interval_override,
        lang_override=lang_override,
    )
    widget.show()
    widget.raise_()

    def _on_new_connection() -> None:
        conn = server.nextPendingConnection()
        if conn is None:
            return
        if conn.waitForReadyRead(300):
            req = bytes(conn.readAll()).decode("utf-8", errors="replace").strip()
            if req == "status":
                conn.write(json.dumps(widget.get_status_dict(), ensure_ascii=False).encode("utf-8"))
            elif req == "stop":
                conn.write(b"stopping")
                conn.flush()
                conn.disconnectFromServer()
                app.quit()
                return
            elif req == "lock":
                widget.trigger_break()
                conn.write(b"locked")
            else:
                widget.show()
                widget.raise_()
                conn.write(b"pong")
            conn.flush()
        conn.disconnectFromServer()

    server.newConnection.connect(_on_new_connection)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
