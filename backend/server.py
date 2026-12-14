import argparse
import functools
import http.server
import json
import pathlib
import socketserver
import urllib.parse
import webbrowser
from typing import Any, Dict

from game_engine import PRESETS, ROLES_CATALOG, RoomManager


ROOM_MANAGER = RoomManager()


class WerewolfHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler serving static files and multiplayer Werewolf APIs."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, format: str, *args: Any) -> None:
        # Keep terminal clean by skipping frequent polling logs
        if args and isinstance(args[0], str) and "/api/state" in args[0]:
            return
        super().log_message(format, *args)

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/roles":
            self._send_json(200, {"roles": ROLES_CATALOG, "presets": PRESETS})
            return

        if parsed.path == "/api/state":
            qs = urllib.parse.parse_qs(parsed.query)
            room_id = qs.get("room_id", [""])[0]
            player_id = qs.get("player_id", [""])[0]
            try:
                version = int(qs.get("v", ["-1"])[0])
            except ValueError:
                version = -1

            state = ROOM_MANAGER.get_state(room_id, player_id, version)
            if state is None:
                self._send_json(404, {"error": "Phòng không tồn tại."})
            else:
                self._send_json(200, state)
            return

        super().do_GET()

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        try:
            data = self._read_json_body()
        except Exception:
            self._send_json(400, {"error": "Dữ liệu JSON không hợp lệ."})
            return

        path = parsed.path

        if path == "/api/room/create":
            state, pid = ROOM_MANAGER.create_room(data.get("name", ""))
            self._send_json(200, {"state": state, "player_id": pid})
            return

        if path == "/api/room/join":
            state, pid, err = ROOM_MANAGER.join_room(data.get("room_id", ""), data.get("name", ""))
            if err:
                self._send_json(400, {"error": err})
            else:
                self._send_json(200, {"state": state, "player_id": pid})
            return

        room_id = data.get("room_id", "")
        player_id = data.get("player_id", "")

        if path == "/api/room/bot":
            ok, msg = ROOM_MANAGER.add_bot(room_id, player_id)
        elif path == "/api/room/leave":
            ok, msg = ROOM_MANAGER.remove_player(room_id, player_id, data.get("target_id", player_id))
        elif path == "/api/room/config":
            ok, msg = ROOM_MANAGER.update_config(
                room_id,
                player_id,
                data.get("role_counts"),
                data.get("phase_timers"),
            )
        elif path == "/api/room/start":
            ok, msg = ROOM_MANAGER.start_game(room_id, player_id)
        elif path == "/api/room/reset":
            ok, msg = ROOM_MANAGER.reset_to_lobby(room_id, player_id)
        elif path == "/api/game/night":
            ok, msg = ROOM_MANAGER.submit_night_action(room_id, player_id, data.get("action", {}))
        elif path == "/api/game/vote":
            ok, msg = ROOM_MANAGER.submit_vote(room_id, player_id, data.get("target_id"))
        elif path == "/api/game/hunter":
            ok, msg = ROOM_MANAGER.submit_hunter_shot(room_id, player_id, data.get("target_id"))
        elif path == "/api/game/day_action":
            ok, msg = ROOM_MANAGER.submit_day_action(room_id, player_id, data.get("action", {}))
        elif path == "/api/game/chat":
            ok, msg = ROOM_MANAGER.send_chat(
                room_id, player_id, data.get("text", ""), data.get("channel", "public")
            )
        elif path == "/api/game/advance":
            ok, msg = ROOM_MANAGER.advance_phase(room_id, player_id)
        else:
            self._send_json(404, {"error": "API không tồn tại."})
            return

        if not ok:
            self._send_json(400, {"error": msg})
            return

        state = ROOM_MANAGER.get_state(room_id, player_id, -1)
        self._send_json(200, {"ok": True, "message": msg, "state": state})


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> None:
    parser = argparse.ArgumentParser(description="Webserver & Game Ma Sói Multiplayer")
    parser.add_argument("--host", default="127.0.0.1", help="Địa chỉ host (mặc định: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Cổng chạy server (mặc định: 8000)")
    parser.add_argument("--no-open", action="store_true", help="Không tự mở trình duyệt")
    args = parser.parse_args()

    backend_dir = pathlib.Path(__file__).resolve().parent
    frontend_dir = backend_dir.parent / "frontend"
    static_dir = frontend_dir if frontend_dir.is_dir() else backend_dir
    handler = functools.partial(WerewolfHandler, directory=str(static_dir))
    url = f"http://{args.host}:{args.port}/index.html"

    with ThreadingHTTPServer((args.host, args.port), handler) as httpd:
        print(f"Ma Sói Multiplayer đang chạy tại: {url}")
        print(f"Xem bộ bài tại: http://{args.host}:{args.port}/roles.html")
        print("Nhấn Ctrl+C để dừng server.")
        if not args.no_open:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nĐã dừng server.")


if __name__ == "__main__":
    main()
