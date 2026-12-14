import json
import pathlib
import random
import string
import threading
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple


ROOT_DIR = pathlib.Path(__file__).resolve().parent
ROLES_FILE = ROOT_DIR / "werewolf_roles-v2.json"

WOLF_PACK_ROLES = {"Sói thường", "Sói lớn xấu xa", "Người cha của sói", "Sói lửa"}
WOLF_ROLES = WOLF_PACK_ROLES | {"Sói trắng"}

NIGHT_DURATION = 45
DISCUSS_DURATION = 60
VOTE_DURATION = 35
HUNTER_DURATION = 20

PRESETS: Dict[str, Dict[str, int]] = {
    "6": {
        "Sói thường": 2,
        "Tiên tri": 1,
        "Bảo vệ": 1,
        "Phù thủy": 1,
        "Dân làng": 1,
    },
    "8": {
        "Sói thường": 2,
        "Tiên tri": 1,
        "Bảo vệ": 1,
        "Phù thủy": 1,
        "Thợ săn": 1,
        "Dân làng": 2,
    },
    "10": {
        "Sói thường": 2,
        "Sói lớn xấu xa": 1,
        "Tiên tri": 1,
        "Bảo vệ": 1,
        "Phù thủy": 1,
        "Thợ săn": 1,
        "Cupid (Thần tình yêu)": 1,
        "Dân làng": 2,
    },
    "12": {
        "Sói thường": 2,
        "Người cha của sói": 1,
        "Sói trắng": 1,
        "Tiên tri": 1,
        "Bảo vệ": 1,
        "Phù thủy": 1,
        "Thợ săn": 1,
        "Cupid (Thần tình yêu)": 1,
        "Già làng": 1,
        "Dân làng": 2,
    },
}


def load_roles_catalog() -> Dict[str, Dict[str, str]]:
    with open(ROLES_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return {
        k: v
        for k, v in raw.items()
        if k != "total_cards" and isinstance(v, dict)
    }


ROLES_CATALOG = load_roles_catalog()


def is_wolf_role(role: str) -> bool:
    return role in WOLF_ROLES


def is_wolf_pack_faction(role: str) -> bool:
    return role in WOLF_PACK_ROLES


class RoomManager:
    """Thread-safe manager for all active Werewolf multiplayer rooms."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._rooms: Dict[str, Dict[str, Any]] = {}

    def _gen_room_id(self) -> str:
        chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        while True:
            rid = "".join(random.choices(chars, k=6))
            if rid not in self._rooms:
                return rid

    def create_room(self, host_name: str) -> Tuple[Dict[str, Any], str]:
        with self._lock:
            room_id = self._gen_room_id()
            player_id = uuid.uuid4().hex[:12]
            now = time.time()
            room = {
                "room_id": room_id,
                "host_id": player_id,
                "phase": "lobby",  # lobby | night | hunter_shot | day_discuss | day_vote | ended
                "day_number": 0,
                "phase_deadline": 0.0,
                "version": 1,
                "players": [
                    self._new_player(player_id, host_name.strip() or "Chủ phòng", is_bot=False)
                ],
                "role_counts": dict(PRESETS["6"]),
                "phase_timers": {
                    "night": NIGHT_DURATION,
                    "day_discuss": DISCUSS_DURATION,
                    "day_vote": VOTE_DURATION,
                },
                "logs": [
                    {
                        "id": uuid.uuid4().hex[:8],
                        "type": "system",
                        "text": f"Phòng {room_id} đã được tạo.",
                        "ts": now,
                    }
                ],
                "wolf_chat": [],
                "night_actions": {},
                "night_meta": {},
                "votes": {},
                "lovers": [],  # [player_id_1, player_id_2]
                "wild_model": {},  # wild_child_id -> model_id
                "enchanted": set(),
                "last_protected": None,
                "witch_potions": {},  # player_id -> {"heal": True, "poison": True}
                "infect_used": set(),  # father_wolf_id
                "elder_lives": {},  # elder_id -> int
                "villager_powers_lost": False,
                "fox_disabled": set(),
                "cursed_player": None,
                "hunter_queue": [],  # [{"player_id": str, "next_phase": str}]
                "avenger_queue": [],  # [{"player_id": str, "next_phase": str}]
                "thief_choices": {},  # thief_id -> [role1, role2]
                "shadow_target": {},  # shadow_id -> target_id
                "avenger_faction": {},  # avenger_id -> "village" | "wolf"
                "cult_groups": {},  # player_id -> "A" | "B"
                "actor_roles": {},  # actor_id -> [r1, r2, r3]
                "actor_active": {},  # actor_id -> active_role_tonight
                "rusty_poisoned_wolves": set(),
                "silenced_abilities": set(),
                "apothecary_potions": {},
                "silenced_today": set(),
                "puppeteer_used": set(),
                "arsonist_used": set(),
                "hypnotist_last": {},
                "medium_uses": {},
                "first_dead_id": None,
                "last_dead_id": None,
                "sheriff_id": None,
                "deputy_id": None,
                "knight_used": set(),
                "judge_used": set(),
                "judge_double_vote": False,
                "vote_history_counts": {},
                "servant_ready": set(),
                "dead_wolves_count": 0,
                "fire_wolf_uses": {},
                "assassin_last_night": {},
                "winner": None,  # {"team": str, "reason": str}
            }
            self._rooms[room_id] = room
            return self._serialize_for_player(room, player_id), player_id

    def join_room(self, room_id: str, player_name: str) -> Tuple[Optional[Dict[str, Any]], Optional[str], Optional[str]]:
        with self._lock:
            rid = room_id.strip().upper()
            room = self._rooms.get(rid)
            if not room:
                return None, None, "Không tìm thấy phòng với ID này."
            is_spectator = room["phase"] != "lobby"
            if len(room["players"]) >= 18:
                return None, None, "Phòng đã đầy (tối đa 18 người)."

            clean_name = player_name.strip() or f"Người chơi {len(room['players']) + 1}"
            existing_names = {p["name"].lower() for p in room["players"]}
            if clean_name.lower() in existing_names:
                clean_name = f"{clean_name} #{len(room['players']) + 1}"

            player_id = uuid.uuid4().hex[:12]
            room["players"].append(self._new_player(player_id, clean_name, is_bot=False, is_spectator=is_spectator))
            if is_spectator:
                self._add_log(room, "system", f"{clean_name} đã vào phòng (Chế độ người chờ / quan sát).")
            else:
                self._add_log(room, "system", f"{clean_name} đã tham gia phòng.")
            room["version"] += 1
            return self._serialize_for_player(room, player_id), player_id, None

    def _new_player(self, pid: str, name: str, is_bot: bool, is_spectator: bool = False) -> Dict[str, Any]:
        return {
            "id": pid,
            "name": name,
            "is_bot": is_bot,
            "is_spectator": is_spectator,
            "role": None,
            "original_role": None,
            "alive": not is_spectator,
            "death_cause": None,
            "revealed_idiot": False,
            "secrets": [],
        }

    def add_bot(self, room_id: str, actor_id: str) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["host_id"] != actor_id or room["phase"] != "lobby":
                return False, "Không thể thêm bot lúc này."
            if len(room["players"]) >= 18:
                return False, "Phòng đã đạt tối đa 18 người."
            bot_num = sum(1 for p in room["players"] if p["is_bot"]) + 1
            pid = f"bot_{uuid.uuid4().hex[:8]}"
            name = f"Bot {bot_num}"
            room["players"].append(self._new_player(pid, name, is_bot=True))
            self._add_log(room, "system", f"{name} đã được thêm vào phòng.")
            room["version"] += 1
            return True, "OK"

    def remove_player(self, room_id: str, actor_id: str, target_id: str) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["phase"] != "lobby":
                return False, "Chỉ có thể rời/xóa người chơi ở sảnh."
            if actor_id != room["host_id"] and actor_id != target_id:
                return False, "Bạn không có quyền xóa người chơi này."
            target = self._get_player(room, target_id)
            if not target:
                return False, "Không tìm thấy người chơi."
            room["players"] = [p for p in room["players"] if p["id"] != target_id]
            self._add_log(room, "system", f"{target['name']} đã rời phòng.")
            if target_id == room["host_id"] and room["players"]:
                next_human = next((p for p in room["players"] if not p["is_bot"]), room["players"][0])
                room["host_id"] = next_human["id"]
                self._add_log(room, "system", f"{next_human['name']} trở thành chủ phòng mới.")
            room["version"] += 1
            return True, "OK"

    def update_config(
        self,
        room_id: str,
        actor_id: str,
        role_counts: Optional[Dict[str, int]] = None,
        phase_timers: Optional[Dict[str, int]] = None,
    ) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["host_id"] != actor_id or room["phase"] != "lobby":
                return False, "Không thể chỉnh cấu hình lúc này."
            if role_counts is not None:
                cleaned: Dict[str, int] = {}
                for role, cnt in role_counts.items():
                    if role in ROLES_CATALOG and isinstance(cnt, int) and cnt > 0:
                        cleaned[role] = min(cnt, 10)
                room["role_counts"] = cleaned
            if isinstance(phase_timers, dict):
                timers = dict(room.get("phase_timers", {}))
                for key in ("night", "day_discuss", "day_vote"):
                    if key in phase_timers:
                        try:
                            val = int(phase_timers[key])
                        except (TypeError, ValueError):
                            continue
                        timers[key] = 0 if val <= 0 else max(10, min(val, 600))
                room["phase_timers"] = timers
            room["version"] += 1
            return True, "OK"

    def start_game(self, room_id: str, actor_id: str) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["host_id"] != actor_id or room["phase"] != "lobby":
                return False, "Không thể bắt đầu game."

            players = room["players"]
            if len(players) < 4:
                return False, "Cần ít nhất 4 người chơi để bắt đầu."

            deck: List[str] = []
            for role, count in room["role_counts"].items():
                deck.extend([role] * count)

            if len(deck) != len(players):
                return False, f"Tổng số lá bài ({len(deck)}) phải bằng số người chơi ({len(players)})."

            random.shuffle(deck)
            room["game_uid"] = uuid.uuid4().hex[:8]
            room["day_number"] = 1
            room["lovers"] = []
            room["wild_model"] = {}
            room["enchanted"] = set()
            room["last_protected"] = None
            room["witch_potions"] = {}
            room["infect_used"] = set()
            room["elder_lives"] = {}
            room["villager_powers_lost"] = False
            room["fox_disabled"] = set()
            room["cursed_player"] = None
            room["hunter_queue"] = []
            room["avenger_queue"] = []
            room["thief_choices"] = {}
            room["shadow_target"] = {}
            room["avenger_faction"] = {}
            room["cult_groups"] = {}
            room["actor_roles"] = {}
            room["actor_active"] = {}
            room["rusty_poisoned_wolves"] = set()
            room["silenced_abilities"] = set()
            room["apothecary_potions"] = {}
            room["silenced_today"] = set()
            room["puppeteer_used"] = set()
            room["arsonist_used"] = set()
            room["hypnotist_last"] = {}
            room["medium_uses"] = {}
            room["first_dead_id"] = None
            room["last_dead_id"] = None
            room["sheriff_id"] = None
            room["deputy_id"] = None
            room["knight_used"] = set()
            room["judge_used"] = set()
            room["judge_double_vote"] = False
            room["vote_history_counts"] = {}
            room["servant_ready"] = set()
            room["dead_wolves_count"] = 0
            room["fire_wolf_uses"] = {}
            room["assassin_last_night"] = {}
            room["winner"] = None
            room["wolf_chat"] = []

            used_roles = set(deck)
            unused_pool = [r for r in ROLES_CATALOG.keys() if r not in used_roles and r not in ("Cảnh sát trưởng (Trưởng làng)", "Cảnh sát")]
            if len(unused_pool) < 3:
                unused_pool = [r for r in ROLES_CATALOG.keys() if r not in ("Cảnh sát trưởng (Trưởng làng)", "Cảnh sát")]

            for p, role in zip(players, deck):
                p["role"] = role
                p["original_role"] = role
                p["alive"] = True
                p["death_cause"] = None
                p["revealed_idiot"] = False
                p["secrets"] = [f"Bạn nhận được lá bài: {role}."]
                if role == "Phù thủy":
                    room["witch_potions"][p["id"]] = {"heal": True, "poison": True}
                elif role == "Dược sĩ":
                    room["apothecary_potions"][p["id"]] = {"sedative": True, "antidote": True}
                elif role == "Già làng":
                    room["elder_lives"][p["id"]] = 2
                elif role == "Ăn trộm":
                    room["thief_choices"][p["id"]] = random.sample(unused_pool, min(2, len(unused_pool)))
                elif role == "Diễn viên":
                    non_wolf_pool = [r for r in ROLES_CATALOG.keys() if not is_wolf_role(r) and r not in ("Cảnh sát trưởng (Trưởng làng)", "Cảnh sát", "Diễn viên", "Ăn trộm")]
                    room["actor_roles"][p["id"]] = random.sample(non_wolf_pool, min(3, len(non_wolf_pool)))

            # Sibling & Cult initializations
            sisters = [p for p in players if p["role"] == "Hai chị em"]
            if len(sisters) >= 2:
                names = ", ".join(s["name"] for s in sisters)
                for s in sisters:
                    s["secrets"].append(f"Hai chị em nhận mặt nhau: {names}.")
            brothers = [p for p in players if p["role"] == "Ba anh em"]
            if len(brothers) >= 2:
                names = ", ".join(b["name"] for b in brothers)
                for b in brothers:
                    b["secrets"].append(f"Ba anh em nhận mặt nhau: {names}.")
            cultists = [p for p in players if p["role"] == "Thành viên giáo phái"]
            if cultists:
                shuffled = list(players)
                random.shuffle(shuffled)
                mid = max(1, len(shuffled) // 2)
                for i, pl in enumerate(shuffled):
                    grp = "A" if i < mid else "B"
                    room["cult_groups"][pl["id"]] = grp
                for c in cultists:
                    my_grp = room["cult_groups"][c["id"]]
                    allies = [pl["name"] for pl in players if room["cult_groups"].get(pl["id"]) == my_grp]
                    c["secrets"].append(f"Giáo phái của bạn là Nhóm {my_grp} (gồm: {', '.join(allies)}). Thắng nếu toàn bộ nhóm đối địch bị loại!")

            self._add_log(room, "system", "Ván chơi bắt đầu! Màn đêm buông xuống...")
            self._enter_night(room)
            room["version"] += 1
            return True, "OK"

    def reset_to_lobby(self, room_id: str, actor_id: str) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["host_id"] != actor_id:
                return False, "Chỉ chủ phòng mới có thể đưa về sảnh."
            room["phase"] = "lobby"
            room["day_number"] = 0
            room["phase_deadline"] = 0.0
            room["winner"] = None
            room["lovers"] = []
            room["enchanted"] = set()
            room["wolf_chat"] = []
            for p in room["players"]:
                p["role"] = None
                p["original_role"] = None
                p["alive"] = True
                p["death_cause"] = None
                p["is_spectator"] = False
                p["revealed_idiot"] = False
                p["secrets"] = []
            self._add_log(room, "system", "Đã quay lại sảnh chờ.")
            room["version"] += 1
            return True, "OK"

    def send_chat(self, room_id: str, player_id: str, text: str, channel: str = "public") -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room:
                return False, "Không tìm thấy phòng."
            player = self._get_player(room, player_id)
            if not player:
                return False, "Không tìm thấy người chơi."
            if player.get("is_spectator"):
                return False, "Bạn đang ở chế độ người chờ (quan sát), không thể chat."
            msg = text.strip()[:300]
            if not msg:
                return False, "Tin nhắn trống."

            if channel == "wolf":
                if room["phase"] != "night" or not player["alive"] or not is_wolf_role(player["role"] or ""):
                    return False, "Chỉ Ma sói còn sống mới chat được ở kênh Sói vào ban đêm."
                room["wolf_chat"].append({
                    "id": uuid.uuid4().hex[:8],
                    "sender": player["name"],
                    "text": msg,
                    "ts": time.time(),
                })
                room["wolf_chat"] = room["wolf_chat"][-50:]
            else:
                if room["phase"] in ("night",) and player["alive"]:
                    return False, "Ban đêm làng đang ngủ, không thể chat công khai."
                if player_id in room.get("silenced_today", set()) and room["phase"] not in ("lobby", "ended"):
                    return False, "Bạn đang bị Dược sĩ gây mê, không thể nói chuyện hôm nay."
                if not player["alive"] and room["phase"] not in ("lobby", "ended"):
                    return False, "Người đã chết không thể chat công khai trong lúc chơi."
                self._add_log(room, "chat", f"{player['name']}: {msg}")

            room["version"] += 1
            return True, "OK"

    def submit_night_action(self, room_id: str, player_id: str, action: Dict[str, Any]) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["phase"] != "night":
                return False, "Hiện không phải ban đêm."
            player = self._get_player(room, player_id)
            if not player or not player["alive"]:
                return False, "Bạn không thể thực hiện hành động."

            role = player["role"]
            if player_id in room.get("silenced_abilities", set()):
                return False, "Năng lực đặc biệt của bạn đã bị Sói lửa thiêu rụi vĩnh viễn!"
            if room["villager_powers_lost"] and not is_wolf_role(role) and role not in ("Sói trắng", "Người thổi sáo", "Thiên sứ", "Đứa trẻ hoang dã", "Ảnh tử", "Kẻ báo thù", "Ăn trộm"):
                return False, "Già làng đã bị phe Dân loại bỏ, toàn bộ chức năng Dân làng đã mất!"

            # Diễn viên (Actor) can pick a role from their 3 cards for tonight
            if role == "Diễn viên":
                if "actor_role" in action:
                    chosen = action["actor_role"]
                    avail = room.get("actor_roles", {}).get(player_id, [])
                    if chosen not in avail:
                        return False, "Vai trò này không khả dụng."
                    avail.remove(chosen)
                    room["actor_active"][player_id] = chosen
                    player["secrets"].append(f"Đêm {room['day_number']}: Diễn viên hóa thân thành {chosen}.")
                    room["version"] += 1
                    return True, f"Bạn đang nhập vai {chosen} cho đêm nay! Hãy thực hiện kỹ năng."
                active_role = room.get("actor_active", {}).get(player_id)
                if not active_role:
                    if action.get("skip"):
                        room["night_actions"].setdefault("submitted", set()).add(player_id)
                        room["version"] += 1
                        if self._all_night_ready(room):
                            self._resolve_night(room)
                        return True, "Diễn viên bỏ qua lượt đêm nay."
                    return False, "Hãy chọn 1 trong 3 lá bài của Diễn viên trước."
                role = active_role

            # Validate & store action
            if role in WOLF_ROLES:
                wolf_done = False
                if "wolf_target" in action and action["wolf_target"]:
                    target = self._get_player(room, action["wolf_target"])
                    if not target or not target["alive"]:
                        return False, "Mục tiêu không hợp lệ."
                    room["night_actions"].setdefault("wolf_votes", {})[player_id] = action["wolf_target"]
                    wolf_done = True
                # Người cha của sói infect (can toggle before or together with wolf_target)
                if role == "Người cha của sói" and "infect" in action:
                    if player_id in room["infect_used"]:
                        return False, "Bạn đã dùng kỹ năng lây nhiễm rồi."
                    if action["infect"]:
                        room["night_actions"]["infect_by"] = player_id
                    elif room["night_actions"].get("infect_by") == player_id:
                        room["night_actions"].pop("infect_by", None)
                    if not wolf_done and player_id not in room["night_actions"].get("wolf_votes", {}):
                        room["version"] += 1
                        return True, "Đã bật chế độ Lây nhiễm! Hãy chọn nạn nhân để lây nhiễm."
                    wolf_done = True
                # Sói lớn xấu xa extra kill
                if role == "Sói lớn xấu xa" and "extra_target" in action and action["extra_target"]:
                    if self._any_wolf_dead(room):
                        return False, "Đã có Sói chết nên Sói lớn xấu xa mất kỹ năng ăn thêm."
                    room["night_actions"]["big_bad_wolf"] = action["extra_target"]
                    if player_id not in room["night_actions"].get("wolf_votes", {}):
                        room["version"] += 1
                        return True, "Đã chọn nạn nhân thứ 2! Hãy chọn mục tiêu chính của bầy Sói."
                    wolf_done = True
                # Sói lửa silence ability
                if role == "Sói lửa" and "fire_wolf_target" in action and action["fire_wolf_target"]:
                    dead_w = room.get("dead_wolves_count", 0)
                    max_uses = 2 if dead_w >= 2 else (1 if dead_w >= 1 else 0)
                    used = room.get("fire_wolf_uses", {}).get(player_id, 0)
                    if used >= max_uses:
                        return False, "Sói lửa chưa đủ điều kiện hoặc đã hết lượt thiêu rụi năng lực."
                    room["night_actions"]["fire_wolf"] = (player_id, action["fire_wolf_target"])
                    if player_id not in room["night_actions"].get("wolf_votes", {}):
                        room["version"] += 1
                        return True, "Đã chọn mục tiêu thiêu rụi năng lực! Hãy chọn mục tiêu cắn của bầy Sói."
                    wolf_done = True
                # Sói trắng kill wolf
                if role == "Sói trắng" and "white_wolf_target" in action and action["white_wolf_target"]:
                    if room["day_number"] % 2 != 0:
                        return False, "Sói trắng chỉ được giết Sói khác vào đêm chẵn."
                    room["night_actions"]["white_wolf"] = action["white_wolf_target"]
                    if player_id not in room["night_actions"].get("wolf_votes", {}):
                        room["version"] += 1
                        return True, "Đã chọn Sói bị giết! Hãy chọn mục tiêu chung của bầy Sói."
                    wolf_done = True
                if action.get("skip"):
                    wolf_done = True
                if wolf_done:
                    room["night_actions"].setdefault("submitted", set()).add(player_id)
                room["version"] += 1
                if wolf_done and self._all_night_ready(room):
                    self._resolve_night(room)
                return True, "Đã ghi nhận hành động bầy Sói."
            elif role == "Ăn trộm" and room["day_number"] == 1:
                chosen = action.get("thief_role")
                choices = room.get("thief_choices", {}).get(player_id, [])
                if chosen not in choices:
                    return False, "Lựa chọn bài không hợp lệ."
                has_wolf = any(is_wolf_role(c) for c in choices)
                if has_wolf and not is_wolf_role(chosen):
                    return False, "Có lá Ma sói trong 2 lá dư, Ăn trộm bắt buộc phải chọn Ma sói!"
                player["role"] = chosen
                player["secrets"].append(f"Ăn trộm đã chọn vai trò: {chosen} cho cả ván!")
                if chosen == "Phù thủy":
                    room["witch_potions"][player_id] = {"heal": True, "poison": True}
                elif chosen == "Dược sĩ":
                    room["apothecary_potions"][player_id] = {"sedative": True, "antidote": True}
                elif chosen == "Già làng":
                    room["elder_lives"][player_id] = 2
                room["night_actions"].setdefault("submitted", set()).add(player_id)
                room["version"] += 1
                if self._all_night_ready(room):
                    self._resolve_night(room)
                return True, f"Bạn đã hóa thân thành {chosen}!"
            elif role == "Ảnh tử" and room["day_number"] == 1:
                t = action.get("target_id")
                target = self._get_player(room, t)
                if not target or t == player_id:
                    return False, "Hãy chọn 1 người chơi khác để liên kết."
                room["shadow_target"][player_id] = t
                player["secrets"].append(f"Ảnh tử đã liên kết với {target['name']}. Nếu họ chết, bạn sẽ kế thừa vai trò của họ.")
            elif role == "Kẻ báo thù" and room["day_number"] == 1:
                fac = action.get("faction")
                if fac not in ("village", "wolf"):
                    return False, "Hãy chọn theo Phe dân làng hoặc Phe sói."
                room["avenger_faction"][player_id] = fac
                player["secrets"].append(f"Kẻ báo thù đã chọn theo: {'Phe sói' if fac == 'wolf' else 'Phe dân làng'}.")
            elif role == "Dược sĩ":
                pots = room.get("apothecary_potions", {}).get(player_id, {})
                apo_act = room["night_actions"].setdefault("apothecary", {}).setdefault(player_id, {})
                if action.get("sedative_target"):
                    if not pots.get("sedative"):
                        return False, "Bạn đã hết bình thuốc mê."
                    apo_act["sedative_target"] = action["sedative_target"]
                if action.get("antidote_target"):
                    if not pots.get("antidote"):
                        return False, "Bạn đã hết bình hồi phục."
                    apo_act["antidote_target"] = action["antidote_target"]
                if action.get("skip"):
                    apo_act["done"] = True
                can_sed = pots.get("sedative", False) and not apo_act.get("sedative_target")
                can_ant = pots.get("antidote", False) and not apo_act.get("antidote_target")
                apo_done = bool(apo_act.get("done")) or (not can_sed and not can_ant)
                if apo_done:
                    room["night_actions"].setdefault("submitted", set()).add(player_id)
                room["version"] += 1
                if apo_done and self._all_night_ready(room):
                    self._resolve_night(room)
                return True, "Đã ghi nhận hành động Dược sĩ."
            elif role == "Thầy thôi miên":
                t = action.get("target_id")
                target = self._get_player(room, t)
                if not target or not target["alive"] or t == player_id:
                    return False, "Mục tiêu không hợp lệ."
                if t == room.get("hypnotist_last", {}).get(player_id):
                    return False, "Không được thôi miên cùng một người 2 đêm liên tiếp."
                room["night_actions"].setdefault("hypnotist", {})[player_id] = t
            elif role == "Người múa rối":
                if action.get("skip"):
                    pass
                else:
                    if player_id in room.get("puppeteer_used", set()):
                        return False, "Bạn đã dùng năng lực Người múa rối rồi."
                    t = action.get("target_id")
                    target = self._get_player(room, t)
                    if not target or not target["alive"]:
                        return False, "Mục tiêu không hợp lệ."
                    room["night_actions"]["puppeteer"] = (player_id, t)
            elif role == "Kẻ đốt nhà":
                if action.get("skip"):
                    pass
                else:
                    if player_id in room.get("arsonist_used", set()):
                        return False, "Bạn đã dùng năng lực Kẻ đốt nhà rồi."
                    t = action.get("target_id")
                    target = self._get_player(room, t)
                    if not target or not target["alive"]:
                        return False, "Mục tiêu không hợp lệ."
                    room["night_actions"]["arsonist"] = (player_id, t)
            elif role == "Bà đồng":
                if action.get("skip"):
                    pass
                else:
                    used = room.get("medium_uses", {}).get(player_id, 0)
                    if used >= 5:
                        return False, "Bà đồng đã dùng hết 5 lần Gọi hồn."
                    first_id = room.get("first_dead_id")
                    if not first_id:
                        return False, "Chưa có người chết đầu tiên trong ván để hỏi."
                    q = action.get("question", "is_wolf")
                    room["night_actions"].setdefault("medium", {})[player_id] = q
            elif role == "Người gọi hồn":
                room["night_actions"].setdefault("necromancer", set()).add(player_id)
            elif role == "Sát thủ":
                if action.get("skip"):
                    pass
                else:
                    votes_rec = room.get("vote_history_counts", {}).get(player_id, 0)
                    last_n = room.get("assassin_last_night", {}).get(player_id, -10)
                    if votes_rec < 4 or (room["day_number"] - last_n) < 2:
                        return False, "Sát thủ cần tích lũy đủ 4 phiếu và cách 2 đêm mới được ám sát."
                    t = action.get("target_id")
                    target = self._get_player(room, t)
                    if not target or not target["alive"] or t == player_id:
                        return False, "Mục tiêu không hợp lệ."
                    room["night_actions"]["assassin"] = (player_id, t)
            elif role == "Tiên tri":
                if player_id in room["night_actions"].get("seer", {}):
                    return False, "Bạn đã soi trong đêm nay rồi."
                target_id = action.get("target_id")
                target = self._get_player(room, target_id)
                if not target or not target["alive"] or target_id == player_id:
                    return False, "Mục tiêu không hợp lệ."
                room["night_actions"].setdefault("seer", {})[player_id] = target_id
                is_w = is_wolf_role(target["role"] or "")
                seer_msg = f"Đêm {room['day_number']}: {target['name']} {'LÀ Ma sói' if is_w else 'KHÔNG phải Ma sói'}."
                player["secrets"].append(seer_msg)
                room["night_actions"].setdefault("seer_resolved", set()).add(player_id)
                room["night_actions"].setdefault("submitted", set()).add(player_id)
                room["version"] += 1
                if self._all_night_ready(room):
                    self._resolve_night(room)
                return True, seer_msg
            elif role == "Bảo vệ":
                target_id = action.get("target_id")
                target = self._get_player(room, target_id)
                if not target or not target["alive"]:
                    return False, "Mục tiêu không hợp lệ."
                if target_id == room["last_protected"]:
                    return False, "Không được bảo vệ cùng một người 2 đêm liên tiếp."
                room["night_actions"]["protect"] = target_id
            elif role == "Phù thủy":
                potions = room["witch_potions"].get(player_id, {})
                witch_act = room["night_actions"].setdefault("witch", {}).setdefault(player_id, {})
                if action.get("heal"):
                    if not potions.get("heal"):
                        return False, "Bạn đã hết thuốc cứu."
                    witch_act["heal"] = True
                if "poison_target" in action and action["poison_target"]:
                    if not potions.get("poison"):
                        return False, "Bạn đã hết thuốc độc."
                    target = self._get_player(room, action["poison_target"])
                    if not target or not target["alive"]:
                        return False, "Mục tiêu đầu độc không hợp lệ."
                    witch_act["poison_target"] = action["poison_target"]
                if action.get("skip"):
                    witch_act["done"] = True

                can_still_heal = potions.get("heal", False) and not witch_act.get("heal", False)
                can_still_poison = potions.get("poison", False) and not witch_act.get("poison_target")
                witch_done = bool(witch_act.get("done")) or (not can_still_heal and not can_still_poison)
                if witch_done:
                    room["night_actions"].setdefault("submitted", set()).add(player_id)
                room["version"] += 1
                if witch_done and self._all_night_ready(room):
                    self._resolve_night(room)
                return True, (
                    "Đã ghi nhận hành động Phù thủy."
                    if witch_done
                    else "Đã chọn! Bạn có thể dùng thêm bình thuốc còn lại hoặc bấm Xong."
                )
            elif role == "Cupid (Thần tình yêu)" and room["day_number"] == 1:
                t1, t2 = action.get("target1"), action.get("target2")
                if not t1 or not t2 or t1 == t2:
                    return False, "Hãy chọn 2 người khác nhau."
                room["night_actions"]["cupid"] = [t1, t2]
            elif role == "Đứa trẻ hoang dã" and room["day_number"] == 1:
                t = action.get("target_id")
                if not t or t == player_id:
                    return False, "Hãy chọn 1 người khác làm hình mẫu."
                room["night_actions"]["wild_child"] = (player_id, t)
            elif role == "Con quạ":
                t = action.get("target_id")
                if not self._get_player(room, t):
                    return False, "Mục tiêu không hợp lệ."
                room["night_actions"]["raven"] = t
            elif role == "Cáo":
                if player_id in room["fox_disabled"]:
                    return False, "Cáo đã mất năng lực."
                t = action.get("target_id")
                if not self._get_player(room, t):
                    return False, "Mục tiêu không hợp lệ."
                room["night_actions"].setdefault("fox", {})[player_id] = t
            elif role == "Nguyệt Nữ":
                t = action.get("target_id")
                if not self._get_player(room, t):
                    return False, "Mục tiêu không hợp lệ."
                room["night_actions"]["moon_girl"] = t
            elif role == "Người thổi sáo":
                targets = action.get("targets", [])
                if not isinstance(targets, list) or not (1 <= len(targets) <= 2):
                    return False, "Chọn 1 hoặc 2 người để thôi miên."
                room["night_actions"]["piper"] = targets
            elif role == "Cô bé":
                room["night_actions"]["little_girl"] = player_id

            room["night_actions"].setdefault("submitted", set()).add(player_id)
            room["version"] += 1

            # Check if all active night players (humans) have submitted
            if self._all_night_ready(room):
                self._resolve_night(room)
            return True, "Đã ghi nhận hành động đêm."

    def submit_vote(self, room_id: str, player_id: str, target_id: Optional[str]) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["phase"] != "day_vote":
                return False, "Hiện không phải lúc bỏ phiếu."
            player = self._get_player(room, player_id)
            if not player or not player["alive"]:
                return False, "Bạn không thể bỏ phiếu."
            if player["revealed_idiot"]:
                return False, "Thằng ngốc đã lộ bài nên mất quyền bỏ phiếu."
            if player_id in room.get("silenced_today", set()):
                return False, "Bạn đang bị Dược sĩ gây mê, mất quyền biểu quyết hôm nay."

            if target_id and target_id != "SKIP":
                target = self._get_player(room, target_id)
                if not target or not target["alive"]:
                    return False, "Mục tiêu không hợp lệ."

            room["votes"][player_id] = target_id or "SKIP"
            room["version"] += 1

            voters = [
                p for p in room["players"]
                if p["alive"] and not p["revealed_idiot"] and p["id"] not in room.get("silenced_today", set())
            ]
            if all(p["id"] in room["votes"] for p in voters):
                self._resolve_votes(room)
            return True, "Đã bỏ phiếu."

    def submit_day_action(self, room_id: str, player_id: str, action: Dict[str, Any]) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room:
                return False, "Không tìm thấy phòng."
            player = self._get_player(room, player_id)
            if not player:
                return False, "Không tìm thấy người chơi."

            atype = action.get("type")
            if atype == "avenger_shot":
                if room["phase"] != "avenger_shot" or not room.get("avenger_queue"):
                    return False, "Không phải lượt trả thù của Kẻ báo thù."
                cur = room["avenger_queue"][0]
                if cur["player_id"] != player_id:
                    return False, "Không phải lượt của bạn."
                self._execute_avenger_shot(room, action.get("target_id"))
                room["version"] += 1
                return True, "Đã thực hiện đòn trả thù!"

            if not player["alive"]:
                return False, "Người đã chết không thể thực hiện hành động này."

            if atype == "knight_challenge":
                if room["phase"] != "day_discuss" or player["role"] != "Kị sĩ":
                    return False, "Chỉ Kị sĩ mới có thể thử thách vào ban ngày."
                if player_id in room.get("knight_used", set()) or player_id in room.get("silenced_abilities", set()):
                    return False, "Kị sĩ đã dùng kỹ năng hoặc bị mất năng lực."
                target = self._get_player(room, action.get("target_id"))
                if not target or not target["alive"] or target["id"] == player_id:
                    return False, "Mục tiêu thử thách không hợp lệ."
                room["knight_used"].add(player_id)
                if is_wolf_role(target["role"] or ""):
                    self._add_log(room, "system", f"Kị sĩ {player['name']} lật bài thử thách {target['name']} — ĐÚNG LÀ MA SÓI! Con Sói bị tiêu diệt và ngày kết thúc ngay lập tức!")
                    self._kill_player(room, target["id"], cause="knight", next_phase="night")
                    if not self._check_winner(room):
                        self._advance_to_next_night(room)
                else:
                    self._add_log(room, "system", f"Kị sĩ {player['name']} thử thách nhầm {target['name']} (không phải Sói)! Kị sĩ hy sinh ngay lập tức.")
                    self._kill_player(room, player_id, cause="knight", next_phase="day_discuss")
                    self._check_winner(room)
                room["version"] += 1
                return True, "Đã thực hiện thử thách Kị sĩ!"

            if atype == "judge_double_vote":
                if room["phase"] != "day_vote" or player["role"] != "Thẩm phán lắp bắp":
                    return False, "Chỉ Thẩm phán lắp bắp mới có thể kích hoạt bỏ phiếu kép."
                if player_id in room.get("judge_used", set()) or player_id in room.get("silenced_abilities", set()):
                    return False, "Bạn đã dùng kỹ năng này rồi."
                room["judge_used"].add(player_id)
                room["judge_double_vote"] = True
                self._add_log(room, "system", "Thẩm phán lắp bắp đã ra ám hiệu: Hôm nay sẽ có thêm một lượt bỏ phiếu thứ hai!")
                room["version"] += 1
                return True, "Đã kích hoạt lượt bỏ phiếu thứ hai!"

            if atype == "servant_swap":
                if room["phase"] != "day_vote" or player["role"] != "Người đầy tớ tận tụy":
                    return False, "Chỉ Người đầy tớ tận tụy mới dùng được trong lúc bỏ phiếu."
                if player_id in room.get("servant_ready", set()):
                    room["servant_ready"].discard(player_id)
                    msg = "Đã hủy trạng thái đổi vai."
                else:
                    room["servant_ready"].add(player_id)
                    msg = "Đã kích hoạt: Nếu có người bị treo cổ hôm nay, bạn sẽ tráo vai trò với họ!"
                room["version"] += 1
                return True, msg

            if atype == "elect_sheriff":
                if room["phase"] != "day_discuss" or room.get("sheriff_id"):
                    return False, "Hiện không thể bầu Cảnh sát trưởng."
                target = self._get_player(room, action.get("target_id"))
                if not target or not target["alive"]:
                    return False, "Mục tiêu không hợp lệ."
                room["sheriff_id"] = target["id"]
                self._add_log(room, "system", f"{target['name']} đã được bổ nhiệm làm Cảnh sát trưởng (phiếu x2 & quyết định khi hòa)!")
                room["version"] += 1
                return True, "Đã bổ nhiệm Cảnh sát trưởng!"

            if atype == "appoint_deputy":
                if room.get("sheriff_id") != player_id:
                    return False, "Chỉ Cảnh sát trưởng mới có quyền bổ nhiệm Cảnh sát."
                target = self._get_player(room, action.get("target_id"))
                if not target or not target["alive"] or target["id"] == player_id:
                    return False, "Không thể tự bổ nhiệm mình hoặc mục tiêu không hợp lệ."
                room["deputy_id"] = target["id"]
                self._add_log(room, "system", f"Cảnh sát trưởng {player['name']} đã bổ nhiệm {target['name']} làm Cảnh sát!")
                room["version"] += 1
                return True, "Đã bổ nhiệm Cảnh sát!"

            return False, "Hành động không hợp lệ."

    def submit_hunter_shot(self, room_id: str, player_id: str, target_id: Optional[str]) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["phase"] != "hunter_shot" or not room["hunter_queue"]:
                return False, "Không phải lượt bắn của Thợ săn."
            current = room["hunter_queue"][0]
            if current["player_id"] != player_id:
                return False, "Không phải lượt của bạn."

            self._execute_hunter_shot(room, target_id)
            room["version"] += 1
            return True, "Đã bắn!"

    def advance_phase(self, room_id: str, actor_id: str) -> Tuple[bool, str]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room or room["host_id"] != actor_id:
                return False, "Chỉ chủ phòng mới có thể chuyển pha sớm."
            self._advance_current_phase(room)
            room["version"] += 1
            return True, "OK"

    def get_state(self, room_id: str, player_id: str, client_version: int = -1) -> Optional[Dict[str, Any]]:
        with self._lock:
            room = self._rooms.get(room_id.upper())
            if not room:
                return None

            # Auto-advance timer if deadline passed
            if room["phase"] in ("night", "day_discuss", "day_vote", "hunter_shot", "avenger_shot"):
                if room["phase_deadline"] and time.time() >= room["phase_deadline"]:
                    self._advance_current_phase(room)
                    room["version"] += 1

            if client_version == room["version"]:
                return {"unchanged": True, "version": room["version"]}
            return self._serialize_for_player(room, player_id)

    # ---------------- Internal Engine Logic ----------------

    def _get_player(self, room: Dict[str, Any], pid: Optional[str]) -> Optional[Dict[str, Any]]:
        if not pid:
            return None
        return next((p for p in room["players"] if p["id"] == pid), None)

    def _add_log(self, room: Dict[str, Any], log_type: str, text: str) -> None:
        room["logs"].append({
            "id": uuid.uuid4().hex[:8],
            "type": log_type,
            "text": text,
            "ts": time.time(),
        })
        room["logs"] = room["logs"][-120:]

    def _any_wolf_dead(self, room: Dict[str, Any]) -> bool:
        return any((not p["alive"]) and is_wolf_role(p["role"] or "") for p in room["players"])

    def _enter_night(self, room: Dict[str, Any]) -> None:
        room["phase"] = "night"
        dur = room.get("phase_timers", {}).get("night", NIGHT_DURATION)
        room["phase_deadline"] = (time.time() + dur) if dur > 0 else 0.0
        room["night_actions"] = {"submitted": set()}
        room["cursed_player"] = None
        room["silenced_today"] = set()
        room["actor_active"] = {}
        room["judge_double_vote"] = False
        room["servant_ready"] = set()
        self._run_bot_night_actions(room)
        if self._all_night_ready(room):
            self._resolve_night(room)

    def _run_bot_night_actions(self, room: Dict[str, Any]) -> None:
        alive = [p for p in room["players"] if p["alive"]]
        non_wolves = [p for p in alive if not is_wolf_role(p["role"] or "")]
        for p in alive:
            if not p["is_bot"]:
                continue
            role = p["role"]
            if p["id"] in room.get("silenced_abilities", set()) and role not in WOLF_ROLES:
                room["night_actions"]["submitted"].add(p["id"])
                continue
            if role in WOLF_ROLES and non_wolves:
                target = random.choice(non_wolves)
                room["night_actions"].setdefault("wolf_votes", {})[p["id"]] = target["id"]
                if role == "Sói lớn xấu xa" and not self._any_wolf_dead(room):
                    room["night_actions"]["big_bad_wolf"] = random.choice(non_wolves)["id"]
                if role == "Sói trắng" and room["day_number"] % 2 == 0:
                    other_wolves = [w for w in alive if is_wolf_role(w["role"] or "") and w["id"] != p["id"]]
                    if other_wolves and random.random() < 0.5:
                        room["night_actions"]["white_wolf"] = random.choice(other_wolves)["id"]
            elif role == "Ăn trộm" and room["day_number"] == 1:
                choices = room.get("thief_choices", {}).get(p["id"], [])
                if choices:
                    wolves_c = [c for c in choices if is_wolf_role(c)]
                    p["role"] = wolves_c[0] if wolves_c else random.choice(choices)
                    p["secrets"].append(f"Ăn trộm đã chọn vai trò: {p['role']}.")
            elif role == "Ảnh tử" and room["day_number"] == 1:
                choices = [x for x in alive if x["id"] != p["id"]]
                if choices:
                    room["shadow_target"][p["id"]] = random.choice(choices)["id"]
            elif role == "Kẻ báo thù" and room["day_number"] == 1:
                room["avenger_faction"][p["id"]] = random.choice(["village", "wolf"])
            elif role == "Tiên tri":
                choices = [x for x in alive if x["id"] != p["id"]]
                if choices:
                    room["night_actions"].setdefault("seer", {})[p["id"]] = random.choice(choices)["id"]
            elif role == "Bảo vệ":
                choices = [x for x in alive if x["id"] != room["last_protected"]]
                if choices:
                    room["night_actions"]["protect"] = random.choice(choices)["id"]
            elif role == "Cupid (Thần tình yêu)" and room["day_number"] == 1 and len(alive) >= 2:
                pair = random.sample(alive, 2)
                room["night_actions"]["cupid"] = [pair[0]["id"], pair[1]["id"]]
            elif role == "Đứa trẻ hoang dã" and room["day_number"] == 1:
                choices = [x for x in alive if x["id"] != p["id"]]
                if choices:
                    room["night_actions"]["wild_child"] = (p["id"], random.choice(choices)["id"])
            elif role == "Con quạ":
                choices = [x for x in alive if x["id"] != p["id"]]
                if choices:
                    room["night_actions"]["raven"] = random.choice(choices)["id"]
            elif role == "Người thổi sáo":
                choices = [x for x in alive if x["id"] != p["id"] and x["id"] not in room["enchanted"]]
                if choices:
                    room["night_actions"]["piper"] = [x["id"] for x in random.sample(choices, min(2, len(choices)))]
            room["night_actions"]["submitted"].add(p["id"])

    def _all_night_ready(self, room: Dict[str, Any]) -> bool:
        submitted = room["night_actions"].get("submitted", set())
        for p in room["players"]:
            if not p["alive"] or p["is_bot"]:
                continue
            if p["id"] in room.get("silenced_abilities", set()) and not is_wolf_role(p["role"] or ""):
                continue
            role = p["role"]
            needs_action = False
            if role in WOLF_ROLES:
                needs_action = True
            elif role in ("Tiên tri", "Bảo vệ", "Phù thủy", "Con quạ", "Nguyệt Nữ", "Người thổi sáo", "Cô bé", "Dược sĩ", "Thầy thôi miên", "Người gọi hồn"):
                if not room["villager_powers_lost"] or role == "Người thổi sáo":
                    needs_action = True
            elif role == "Cáo" and p["id"] not in room["fox_disabled"] and not room["villager_powers_lost"]:
                needs_action = True
            elif role == "Người múa rối" and p["id"] not in room.get("puppeteer_used", set()) and not room["villager_powers_lost"]:
                needs_action = True
            elif role == "Kẻ đốt nhà" and p["id"] not in room.get("arsonist_used", set()) and not room["villager_powers_lost"]:
                needs_action = True
            elif role == "Bà đồng" and room.get("first_dead_id") and room.get("medium_uses", {}).get(p["id"], 0) < 5 and not room["villager_powers_lost"]:
                needs_action = True
            elif role == "Diễn viên" and room.get("actor_roles", {}).get(p["id"]) and not room["villager_powers_lost"]:
                needs_action = True
            elif role == "Sát thủ" and room.get("vote_history_counts", {}).get(p["id"], 0) >= 4 and (room["day_number"] - room.get("assassin_last_night", {}).get(p["id"], -10)) >= 2 and not room["villager_powers_lost"]:
                needs_action = True
            elif role in ("Cupid (Thần tình yêu)", "Đứa trẻ hoang dã", "Ăn trộm", "Ảnh tử", "Kẻ báo thù") and room["day_number"] == 1:
                needs_action = True

            if needs_action and p["id"] not in submitted:
                return False
        return True

    def _resolve_night(self, room: Dict[str, Any]) -> None:
        actions = room["night_actions"]
        blocked_id = actions.get("moon_girl")

        # 1. Night 1 setups (Cupid & Wild Child)
        if "cupid" in actions:
            t1, t2 = actions["cupid"]
            p1, p2 = self._get_player(room, t1), self._get_player(room, t2)
            if p1 and p2:
                room["lovers"] = [t1, t2]
                p1["secrets"].append(f"Cupid đã ghép đôi bạn với {p2['name']} ({p2['role']}).")
                p2["secrets"].append(f"Cupid đã ghép đôi bạn với {p1['name']} ({p1['role']}).")

        if "wild_child" in actions:
            wc_id, model_id = actions["wild_child"]
            room["wild_model"][wc_id] = model_id
            wc = self._get_player(room, wc_id)
            model = self._get_player(room, model_id)
            if wc and model:
                wc["secrets"].append(f"Hình mẫu của bạn là {model['name']}.")

        # 2. Protect (Bảo vệ cannot be blocked by Nguyệt Nữ)
        protected_id = actions.get("protect")
        room["last_protected"] = protected_id

        # 3. Wolf target (majority vote among wolves)
        wolf_votes = actions.get("wolf_votes", {})
        wolf_target_id: Optional[str] = None
        if wolf_votes:
            counts: Dict[str, int] = {}
            for _, tid in wolf_votes.items():
                counts[tid] = counts.get(tid, 0) + 1
            wolf_target_id = max(counts.items(), key=lambda x: x[1])[0]

        # Puppeteer (Người múa rối) redirect
        if "puppeteer" in actions:
            pup_id, pup_target = actions["puppeteer"]
            if pup_id != blocked_id:
                room.setdefault("puppeteer_used", set()).add(pup_id)
                wolf_target_id = pup_target

        # Arsonist (Kẻ đốt nhà) house protection/trap
        arsonist_protected = None
        if "arsonist" in actions:
            ars_id, ars_target = actions["arsonist"]
            if ars_id != blocked_id:
                room.setdefault("arsonist_used", set()).add(ars_id)
                arsonist_protected = ars_target

        deaths: List[Tuple[str, str]] = []  # (player_id, cause)

        # Rusty Sword Knight delayed poison from previous night
        for r_wolf_id in list(room.get("rusty_poisoned_wolves", set())):
            rw = self._get_player(room, r_wolf_id)
            if rw and rw["alive"]:
                deaths.append((r_wolf_id, "poison"))
        room["rusty_poisoned_wolves"] = set()

        # Check Father of Wolves infection
        infected_target: Optional[str] = None
        if "infect_by" in actions and wolf_target_id and actions["infect_by"] != blocked_id:
            father_id = actions["infect_by"]
            room["infect_used"].add(father_id)
            infected_target = wolf_target_id
        elif wolf_target_id and wolf_target_id != arsonist_protected:
            # Check Witch heal
            healed = False
            for wid, wact in actions.get("witch", {}).items():
                if wid == blocked_id:
                    continue
                if wact.get("heal"):
                    room["witch_potions"][wid]["heal"] = False
                    healed = True
            if not healed and wolf_target_id != protected_id:
                target = self._get_player(room, wolf_target_id)
                if target and target["alive"]:
                    if target["role"] == "Nửa người nửa sói":
                        target["role"] = "Sói thường"
                        target["secrets"].append("Bạn đã bị Sói cắn và hóa thành Ma sói!")
                        room["wolf_chat"].append({"id": uuid.uuid4().hex[:8], "sender": "Hệ thống", "text": f"{target['name']} (Nửa người nửa sói) đã gia nhập bầy Sói!", "ts": time.time()})
                    elif target["role"] == "Già làng" and room["elder_lives"].get(target["id"], 0) > 1:
                        room["elder_lives"][target["id"]] -= 1
                        target["secrets"].append("Bạn đã bị Sói cắn nhưng nhờ 2 mạng nên vẫn sống sót!")
                    else:
                        deaths.append((wolf_target_id, "wolf"))

        if infected_target:
            target = self._get_player(room, infected_target)
            if target and target["alive"]:
                target["role"] = "Sói thường"
                target["secrets"].append("Bạn đã bị Người cha của sói lây nhiễm và trở thành Ma sói!")
                room["wolf_chat"].append({"id": uuid.uuid4().hex[:8], "sender": "Hệ thống", "text": f"{target['name']} đã bị lây nhiễm và gia nhập bầy Sói!", "ts": time.time()})

        # Big Bad Wolf extra kill
        bbw_target = actions.get("big_bad_wolf")
        if bbw_target and bbw_target != protected_id and bbw_target != wolf_target_id and bbw_target != arsonist_protected:
            deaths.append((bbw_target, "wolf"))

        # White Wolf kill
        ww_target = actions.get("white_wolf")
        if ww_target:
            deaths.append((ww_target, "wolf"))

        # Fire Wolf silence ability
        if "fire_wolf" in actions:
            fw_id, fw_target = actions["fire_wolf"]
            if fw_id != blocked_id:
                room.setdefault("silenced_abilities", set()).add(fw_target)
                room.setdefault("fire_wolf_uses", {})[fw_id] = room.get("fire_wolf_uses", {}).get(fw_id, 0) + 1
                ft = self._get_player(room, fw_target)
                if ft:
                    ft["secrets"].append("Bạn đã bị Sói lửa thiêu rụi năng lực đặc biệt vĩnh viễn!")

        # Apothecary (Dược sĩ) sedative & antidote
        antidote_saved = set()
        for aid, aact in actions.get("apothecary", {}).items():
            if aid == blocked_id:
                continue
            if aact.get("sedative_target"):
                room["apothecary_potions"][aid]["sedative"] = False
                st = aact["sedative_target"]
                room.setdefault("silenced_today", set()).add(st)
                stp = self._get_player(room, st)
                if stp:
                    stp["secrets"].append("Bạn đã bị Dược sĩ gây mê: mất quyền biểu quyết và nói chuyện hôm nay.")
            if aact.get("antidote_target"):
                room["apothecary_potions"][aid]["antidote"] = False
                antidote_saved.add(aact["antidote_target"])

        # Witch poison (can be saved by Apothecary antidote)
        for wid, wact in actions.get("witch", {}).items():
            if wid == blocked_id:
                continue
            pt = wact.get("poison_target")
            if pt:
                room["witch_potions"][wid]["poison"] = False
                if pt not in antidote_saved:
                    deaths.append((pt, "poison"))

        # Assassin (Sát thủ) kill
        if "assassin" in actions:
            as_id, as_target = actions["assassin"]
            if as_id != blocked_id:
                room.setdefault("assassin_last_night", {})[as_id] = room["day_number"]
                deaths.append((as_target, "hunter"))

        # Hypnotist (Thầy thôi miên) substitution
        for hid, htarget in actions.get("hypnotist", {}).items():
            if hid == blocked_id:
                continue
            room.setdefault("hypnotist_last", {})[hid] = htarget
            if any(pid == hid for pid, _ in deaths):
                deaths = [(htarget if pid == hid else pid, cause) for pid, cause in deaths]
                hp = self._get_player(room, hid)
                if hp:
                    hp["secrets"].append("Kỹ năng Thầy thôi miên đã giúp bạn thoát chết thay thế!")

        # Medium (Bà đồng) question
        for mid, q in actions.get("medium", {}).items():
            if mid == blocked_id:
                continue
            first_p = self._get_player(room, room.get("first_dead_id"))
            if first_p:
                room.setdefault("medium_uses", {})[mid] = room.get("medium_uses", {}).get(mid, 0) + 1
                if q == "is_wolf":
                    ans = "CÓ" if is_wolf_role(first_p["role"] or "") else "KHÔNG"
                    q_txt = f"{first_p['name']} có phải Ma sói không?"
                else:
                    ans = "KHÔNG" if is_wolf_role(first_p["role"] or "") else "CÓ"
                    q_txt = f"{first_p['name']} có phải Phe Dân/Thiện không?"
                mp = self._get_player(room, mid)
                if mp:
                    mp["secrets"].append(f"Bà đồng gọi hồn ({q_txt}): Linh hồn trả lời '{ans}'.")

        # Necromancer (Người gọi hồn) clue
        for nid in actions.get("necromancer", set()):
            if nid == blocked_id:
                continue
            np = self._get_player(room, nid)
            last_dead = self._get_player(room, room.get("last_dead_id"))
            alive_others = [p for p in room["players"] if p["alive"] and p["id"] != nid]
            if np and last_dead and alive_others:
                wolves_alive = [p for p in alive_others if is_wolf_role(p["role"] or "")]
                suspect = random.choice(wolves_alive) if (wolves_alive and random.random() < 0.65) else random.choice(alive_others)
                np["secrets"].append(f"Đêm {room['day_number']}: Linh hồn {last_dead['name']} chỉ tay nghi ngờ {suspect['name']}.")

        # Seer (for bots or unresolved)
        resolved_seers = actions.get("seer_resolved", set())
        for sid, tid in actions.get("seer", {}).items():
            if sid in resolved_seers:
                continue
            if sid == blocked_id:
                seer = self._get_player(room, sid)
                if seer:
                    seer["secrets"].append(f"Đêm {room['day_number']}: Kỹ năng của bạn đã bị Nguyệt Nữ vô hiệu hóa.")
                continue
            seer = self._get_player(room, sid)
            target = self._get_player(room, tid)
            if seer and target:
                is_w = is_wolf_role(target["role"] or "")
                seer["secrets"].append(
                    f"Đêm {room['day_number']}: {target['name']} {'LÀ Ma sói' if is_w else 'KHÔNG phải Ma sói'}."
                )

        # Fox
        for fid, tid in actions.get("fox", {}).items():
            if fid == blocked_id:
                continue
            fox = self._get_player(room, fid)
            alive_players = [p for p in room["players"] if p["alive"]]
            idx = next((i for i, p in enumerate(alive_players) if p["id"] == tid), -1)
            if fox and idx != -1 and len(alive_players) >= 3:
                trio = [
                    alive_players[(idx - 1) % len(alive_players)],
                    alive_players[idx],
                    alive_players[(idx + 1) % len(alive_players)],
                ]
                has_wolf = any(is_wolf_role(x["role"] or "") for x in trio)
                if has_wolf:
                    fox["secrets"].append(f"Đêm {room['day_number']}: Có ít nhất 1 Ma sói quanh {alive_players[idx]['name']}.")
                else:
                    room["fox_disabled"].add(fid)
                    fox["secrets"].append(f"Đêm {room['day_number']}: Không có Ma sói nào. Cáo mất năng lực vĩnh viễn.")

        # Little girl peek
        lg_id = actions.get("little_girl")
        if lg_id and lg_id != blocked_id:
            lg = self._get_player(room, lg_id)
            wolves = [p for p in room["players"] if p["alive"] and is_wolf_role(p["role"] or "")]
            if lg and wolves:
                seen = random.choice(wolves)
                lg["secrets"].append(f"Đêm {room['day_number']}: Bạn lén thấy {seen['name']} là Ma sói!")

        # Raven curse
        raven_target = actions.get("raven")
        if raven_target:
            room["cursed_player"] = raven_target

        # Piper enchant
        for tid in actions.get("piper", []):
            t = self._get_player(room, tid)
            if t and t["alive"] and t["role"] != "Người thổi sáo":
                room["enchanted"].add(tid)
                t["secrets"].append("Bạn đã bị Người thổi sáo thôi miên.")

        # Apply deaths
        died_names: List[str] = []
        seen_dead = set()
        for pid, cause in deaths:
            if pid in seen_dead:
                continue
            seen_dead.add(pid)
            newly_dead = self._kill_player(room, pid, cause=cause, next_phase="day_discuss")
            died_names.extend(newly_dead)

        if died_names:
            self._add_log(room, "system", f"Sáng ngày {room['day_number']}: Đêm qua đã có người ngã xuống: {', '.join(died_names)}.")
        else:
            self._add_log(room, "system", f"Sáng ngày {room['day_number']}: Đêm qua là một đêm bình yên, không ai chết.")

        if room["cursed_player"]:
            cp = self._get_player(room, room["cursed_player"])
            if cp and cp["alive"]:
                self._add_log(room, "system", f"Lời nguyền Con quạ: {cp['name']} chịu sẵn 2 phiếu treo cổ hôm nay.")

        # Bear Tamer roar check
        self._check_bear_tamer(room)

        # Thiên sứ loses special win condition after Night 1 if still alive? (In rules: Night 1 or Day 1, so check after Day 1 vote)
        if self._check_winner(room):
            return

        if room["hunter_queue"]:
            self._start_hunter_phase(room)
        elif room.get("avenger_queue"):
            self._start_avenger_phase(room)
        else:
            self._enter_day_discuss(room)

    def _check_bear_tamer(self, room: Dict[str, Any]) -> None:
        if room["villager_powers_lost"]:
            return
        alive = [p for p in room["players"] if p["alive"]]
        if len(alive) < 3:
            return
        for i, p in enumerate(alive):
            if p["role"] == "Người thuần phục gấu":
                left = alive[(i - 1) % len(alive)]
                right = alive[(i + 1) % len(alive)]
                if is_wolf_role(left["role"] or "") or is_wolf_role(right["role"] or ""):
                    self._add_log(room, "system", "GẤU GẦM LÊN! Có Ma sói đang ngồi ngay sát cạnh Người thuần phục gấu!")

    def _kill_player(self, room: Dict[str, Any], pid: str, cause: str, next_phase: str) -> List[str]:
        p = self._get_player(room, pid)
        if not p or not p["alive"]:
            return []
        p["alive"] = False
        p["death_cause"] = cause
        dead_names = [p["name"]]

        if not room.get("first_dead_id"):
            room["first_dead_id"] = pid
        room["last_dead_id"] = pid

        if is_wolf_role(p["role"] or ""):
            room["dead_wolves_count"] = room.get("dead_wolves_count", 0) + 1

        # Sheriff transfer on death
        if room.get("sheriff_id") == pid:
            alive_next = [x for x in room["players"] if x["alive"] and x["id"] != pid]
            if alive_next:
                new_sh = random.choice(alive_next)
                room["sheriff_id"] = new_sh["id"]
                self._add_log(room, "system", f"Cảnh sát trưởng {p['name']} đã chuyển huy hiệu cho {new_sh['name']}.")
            else:
                room["sheriff_id"] = None

        # Hiệp sĩ kiếm gỉ (Rusty Sword Knight) -> poisons first alive wolf to the left
        if p["role"] == "Hiệp sĩ kiếm gỉ" and cause == "wolf" and not room["villager_powers_lost"]:
            all_p = room["players"]
            idx = next((i for i, x in enumerate(all_p) if x["id"] == pid), -1)
            if idx != -1:
                for step in range(1, len(all_p)):
                    cand = all_p[(idx - step) % len(all_p)]
                    if cand["alive"] and is_wolf_role(cand["role"] or ""):
                        room.setdefault("rusty_poisoned_wolves", set()).add(cand["id"])
                        cand["secrets"].append("Bạn đã trúng độc từ Hiệp sĩ kiếm gỉ và sẽ chết vào cuối đêm tiếp theo!")
                        break

        # Thiên sứ win condition (Day 1 or Night 1)
        if p["role"] == "Thiên sứ" and room["day_number"] == 1:
            room["winner"] = {
                "team": "Thiên sứ",
                "reason": f"{p['name']} (Thiên sứ) đã bị loại ngay vòng đầu tiên và giành chiến thắng!",
            }

        # Già làng killed by village/poison/hunter -> villagers lose powers
        if p["role"] == "Già làng" and cause in ("vote", "poison", "hunter"):
            room["villager_powers_lost"] = True
            self._add_log(room, "system", "Già làng đã bị phe Dân loại bỏ! Toàn bộ Dân làng mất chức năng đặc biệt!")

        # Thợ săn trigger
        if p["role"] == "Thợ săn" and not room["villager_powers_lost"] and pid not in room.get("silenced_abilities", set()):
            room["hunter_queue"].append({"player_id": p["id"], "next_phase": next_phase})

        # Kẻ báo thù trigger
        if p["role"] == "Kẻ báo thù" and pid not in room.get("silenced_abilities", set()):
            room.setdefault("avenger_queue", []).append({"player_id": p["id"], "next_phase": next_phase})

        # Ảnh tử (Shadow) transformation
        for sh_id, target_id in list(room.get("shadow_target", {}).items()):
            if target_id == pid:
                sh = self._get_player(room, sh_id)
                if sh and sh["alive"] and sh["role"] == "Ảnh tử":
                    inherited = p["role"]
                    sh["role"] = inherited
                    sh["secrets"].append(f"Mục tiêu {p['name']} đã chết! Ảnh tử biến đổi thành {inherited}!")
                    if inherited == "Phù thủy":
                        room["witch_potions"][sh_id] = {"heal": True, "poison": True}
                    elif inherited == "Dược sĩ":
                        room["apothecary_potions"][sh_id] = {"sedative": True, "antidote": True}
                    elif inherited == "Già làng":
                        room["elder_lives"][sh_id] = 2

        # Đứa trẻ hoang dã check
        for wc_id, model_id in room["wild_model"].items():
            if model_id == pid:
                wc = self._get_player(room, wc_id)
                if wc and wc["alive"] and wc["role"] == "Đứa trẻ hoang dã":
                    wc["role"] = "Sói thường"
                    wc["secrets"].append("Hình mẫu của bạn đã chết! Bạn đã hóa thành Ma sói!")
                    room["wolf_chat"].append({"id": uuid.uuid4().hex[:8], "sender": "Hệ thống", "text": f"{wc['name']} (Đứa trẻ hoang dã) đã hóa Sói!", "ts": time.time()})

        # Lovers chain death
        if pid in room["lovers"]:
            other_id = room["lovers"][1] if room["lovers"][0] == pid else room["lovers"][0]
            other = self._get_player(room, other_id)
            if other and other["alive"]:
                self._add_log(room, "system", f"{other['name']} chết theo người yêu ({p['name']}) vì quá đau buồn!")
                dead_names.extend(self._kill_player(room, other_id, cause="lover", next_phase=next_phase))

        return dead_names

    def _start_hunter_phase(self, room: Dict[str, Any]) -> None:
        room["phase"] = "hunter_shot"
        room["phase_deadline"] = time.time() + HUNTER_DURATION
        current = room["hunter_queue"][0]
        hunter = self._get_player(room, current["player_id"])
        self._add_log(room, "system", f"Thợ săn {hunter['name']} đang chọn một người để bắn theo!")
        if hunter["is_bot"]:
            alive = [p for p in room["players"] if p["alive"]]
            target_id = random.choice(alive)["id"] if alive else None
            self._execute_hunter_shot(room, target_id)

    def _execute_hunter_shot(self, room: Dict[str, Any], target_id: Optional[str]) -> None:
        current = room["hunter_queue"].pop(0)
        next_phase = current["next_phase"]
        if target_id:
            target = self._get_player(room, target_id)
            if target and target["alive"]:
                self._add_log(room, "system", f"Thợ săn đã bắn hạ {target['name']}!")
                self._kill_player(room, target_id, cause="hunter", next_phase=next_phase)

        if self._check_winner(room):
            return
        if room["hunter_queue"]:
            self._start_hunter_phase(room)
        elif room.get("avenger_queue"):
            self._start_avenger_phase(room)
        elif next_phase == "day_discuss":
            self._enter_day_discuss(room)
        else:
            self._advance_to_next_night(room)

    def _start_avenger_phase(self, room: Dict[str, Any]) -> None:
        room["phase"] = "avenger_shot"
        room["phase_deadline"] = time.time() + HUNTER_DURATION
        current = room["avenger_queue"][0]
        av = self._get_player(room, current["player_id"])
        self._add_log(room, "system", f"Kẻ báo thù {av['name']} đang tung đòn trả thù cuối cùng!")
        if av["is_bot"]:
            alive = [p for p in room["players"] if p["alive"]]
            target_id = random.choice(alive)["id"] if alive else None
            self._execute_avenger_shot(room, target_id)

    def _execute_avenger_shot(self, room: Dict[str, Any], target_id: Optional[str]) -> None:
        current = room["avenger_queue"].pop(0)
        av_id = current["player_id"]
        next_phase = current["next_phase"]
        fac = room.get("avenger_faction", {}).get(av_id, "village")
        if target_id:
            target = self._get_player(room, target_id)
            if target and target["alive"]:
                t_is_wolf = is_wolf_role(target["role"] or "")
                hit = (fac == "wolf" and not t_is_wolf) or (fac == "village" and t_is_wolf)
                if hit:
                    self._add_log(room, "system", f"Kẻ báo thù đã trả thù thành công, kéo theo {target['name']}!")
                    self._kill_player(room, target_id, cause="hunter", next_phase=next_phase)
                else:
                    self._add_log(room, "system", f"Kẻ báo thù chọn nhầm {target['name']} (cùng phe đã chọn), đòn trả thù vô hiệu!")

        if self._check_winner(room):
            return
        if room.get("hunter_queue"):
            self._start_hunter_phase(room)
        elif room.get("avenger_queue"):
            self._start_avenger_phase(room)
        elif next_phase == "day_discuss":
            self._enter_day_discuss(room)
        else:
            self._advance_to_next_night(room)

    def _enter_day_discuss(self, room: Dict[str, Any]) -> None:
        room["phase"] = "day_discuss"
        dur = room.get("phase_timers", {}).get("day_discuss", DISCUSS_DURATION)
        room["phase_deadline"] = (time.time() + dur) if dur > 0 else 0.0
        room["votes"] = {}

    def _enter_day_vote(self, room: Dict[str, Any]) -> None:
        room["phase"] = "day_vote"
        dur = room.get("phase_timers", {}).get("day_vote", VOTE_DURATION)
        room["phase_deadline"] = (time.time() + dur) if dur > 0 else 0.0
        room["votes"] = {}
        # Bot votes
        alive = [p for p in room["players"] if p["alive"]]
        for p in alive:
            if p["is_bot"] and not p["revealed_idiot"]:
                candidates = [x for x in alive if x["id"] != p["id"]]
                if candidates:
                    room["votes"][p["id"]] = random.choice(candidates)["id"]
        voters = [p for p in alive if not p["revealed_idiot"]]
        if voters and all(p["id"] in room["votes"] for p in voters):
            self._resolve_votes(room)

    def _resolve_votes(self, room: Dict[str, Any]) -> None:
        tally: Dict[str, int] = {}
        sheriff_id = room.get("sheriff_id")
        for voter_id, tid in room["votes"].items():
            if tid and tid != "SKIP":
                weight = 2 if voter_id == sheriff_id else 1
                tally[tid] = tally.get(tid, 0) + weight
                room.setdefault("vote_history_counts", {})[tid] = room.get("vote_history_counts", {}).get(tid, 0) + weight

        if room["cursed_player"]:
            cp = self._get_player(room, room["cursed_player"])
            if cp and cp["alive"]:
                tally[cp["id"]] = tally.get(cp["id"], 0) + 2

        if not tally:
            self._add_log(room, "system", "Làng quyết định không treo cổ ai hôm nay.")
        else:
            max_votes = max(tally.values())
            top = [tid for tid, c in tally.items() if c == max_votes]
            if len(top) > 1 and sheriff_id and room["votes"].get(sheriff_id) in top:
                top = [room["votes"][sheriff_id]]
            if len(top) > 1:
                scapegoat = next((p for p in room["players"] if p["alive"] and p["role"] == "Người thế thân"), None)
                if scapegoat:
                    self._add_log(room, "system", f"Phiếu bầu hòa ({max_votes} phiếu)! Người thế thân {scapegoat['name']} bị loại thay!")
                    self._kill_player(room, scapegoat["id"], cause="vote", next_phase="night")
                else:
                    self._add_log(room, "system", f"Phiếu bầu hòa ({max_votes} phiếu), không ai bị treo cổ hôm nay.")
            else:
                victim = self._get_player(room, top[0])
                if victim:
                    if victim["role"] == "Thằng ngốc" and not victim["revealed_idiot"]:
                        victim["revealed_idiot"] = True
                        self._add_log(room, "system", f"{victim['name']} lật bài là Thằng ngốc! Được tha mạng nhưng mất quyền bỏ phiếu.")
                    else:
                        # Người đầy tớ tận tụy (Devoted Servant) role swap
                        servant = next((p for p in room["players"] if p["alive"] and p["id"] in room.get("servant_ready", set()) and p["id"] != victim["id"]), None)
                        if servant:
                            old_v_role = victim["role"]
                            servant["role"] = old_v_role
                            servant["secrets"].append(f"Người đầy tớ tận tụy đã tráo đổi và tiếp nhận vai trò: {old_v_role}!")
                            self._add_log(room, "system", f"Làng đã treo cổ {victim['name']} với {max_votes} phiếu! (Có kẻ bí ẩn vừa tráo đổi vai trò...)")
                        else:
                            self._add_log(room, "system", f"Làng đã treo cổ {victim['name']} với {max_votes} phiếu!")
                        self._kill_player(room, victim["id"], cause="vote", next_phase="night")

        if self._check_winner(room):
            return

        if room["hunter_queue"]:
            self._start_hunter_phase(room)
        elif room.get("avenger_queue"):
            self._start_avenger_phase(room)
        elif room.get("judge_double_vote"):
            room["judge_double_vote"] = False
            self._enter_day_vote(room)
        else:
            self._advance_to_next_night(room)

    def _advance_to_next_night(self, room: Dict[str, Any]) -> None:
        # After Day 1, surviving Thiên sứ becomes Dân làng
        if room["day_number"] == 1:
            for p in room["players"]:
                if p["alive"] and p["role"] == "Thiên sứ":
                    p["role"] = "Dân làng"
                    p["secrets"].append("Bạn đã sống qua vòng 1 và trở thành Dân làng bình thường.")
        room["day_number"] += 1
        self._add_log(room, "system", f"Đêm thứ {room['day_number']} buông xuống...")
        self._enter_night(room)

    def _advance_current_phase(self, room: Dict[str, Any]) -> None:
        phase = room["phase"]
        if phase == "night":
            self._resolve_night(room)
        elif phase == "day_discuss":
            self._enter_day_vote(room)
        elif phase == "day_vote":
            self._resolve_votes(room)
        elif phase == "hunter_shot" and room["hunter_queue"]:
            self._execute_hunter_shot(room, None)
        elif phase == "avenger_shot" and room.get("avenger_queue"):
            self._execute_avenger_shot(room, None)

    def _check_winner(self, room: Dict[str, Any]) -> bool:
        if room["winner"]:
            room["phase"] = "ended"
            self._add_log(room, "system", f"TRÒ CHƠI KẾT THÚC! {room['winner']['reason']}")
            return True

        alive = [p for p in room["players"] if p["alive"]]
        alive_ids = {p["id"] for p in alive}

        # 1. Sói trắng sole survivor
        if len(alive) == 1 and alive[0]["role"] == "Sói trắng":
            room["winner"] = {
                "team": "Sói trắng",
                "reason": f"{alive[0]['name']} (Sói trắng) là người sống sót duy nhất và giành chiến thắng!",
            }
        # 2. Lovers (different factions)
        elif len(alive) == 2 and len(room["lovers"]) == 2 and set(room["lovers"]) == alive_ids:
            room["winner"] = {
                "team": "Cặp đôi",
                "reason": f"Cặp đôi {alive[0]['name']} & {alive[1]['name']} là 2 người sống sót cuối cùng và giành chiến thắng!",
            }
        # 3. Piper win
        else:
            pipers = [p for p in alive if p["role"] == "Người thổi sáo"]
            if pipers:
                others = [p["id"] for p in alive if p["id"] != pipers[0]["id"]]
                if others and all(oid in room["enchanted"] for oid in others):
                    room["winner"] = {
                        "team": "Người thổi sáo",
                        "reason": f"{pipers[0]['name']} (Người thổi sáo) đã thôi miên toàn bộ người còn sống!",
                    }

        # 4. Cult Member (Thành viên giáo phái) win
        if not room["winner"]:
            cultists = [p for p in alive if p["role"] == "Thành viên giáo phái"]
            if cultists and room.get("cult_groups"):
                for c in cultists:
                    my_grp = room["cult_groups"].get(c["id"])
                    opp_alive = [p for p in alive if room["cult_groups"].get(p["id"]) != my_grp]
                    if not opp_alive:
                        room["winner"] = {
                            "team": "Thành viên giáo phái",
                            "reason": f"{c['name']} (Thành viên giáo phái - Nhóm {my_grp}) đã loại sạch nhóm đối địch và chiến thắng!",
                        }
                        break

        if not room["winner"]:
            all_wolves = [p for p in alive if is_wolf_role(p["role"] or "")]
            pack_wolves = [p for p in alive if is_wolf_pack_faction(p["role"] or "")]
            non_wolves = [p for p in alive if not is_wolf_role(p["role"] or "")]
            if len(all_wolves) == 0:
                room["winner"] = {
                    "team": "Phe dân làng",
                    "reason": "Tất cả Ma sói đã bị tiêu diệt! Phe dân làng chiến thắng!",
                }
            elif len(pack_wolves) > 0 and len(all_wolves) >= len(non_wolves):
                room["winner"] = {
                    "team": "Phe sói",
                    "reason": "Số lượng Ma sói đã áp đảo dân làng! Phe sói chiến thắng!",
                }

        if room["winner"]:
            room["phase"] = "ended"
            self._add_log(room, "system", f"TRÒ CHƠI KẾT THÚC! {room['winner']['reason']}")
            return True
        return False

    def _serialize_for_player(self, room: Dict[str, Any], player_id: str) -> Dict[str, Any]:
        me = self._get_player(room, player_id)
        my_role = me["role"] if me else None
        is_spectator = bool(me and me.get("is_spectator"))
        reveal_all = (room["phase"] == "ended") or is_spectator
        i_am_wolf = is_wolf_role(my_role or "")

        players_view = []
        for p in room["players"]:
            show_role = reveal_all or (p["id"] == player_id) or p["revealed_idiot"] or (i_am_wolf and is_wolf_role(p["role"] or ""))
            players_view.append({
                "id": p["id"],
                "name": p["name"],
                "is_bot": p["is_bot"],
                "is_spectator": p.get("is_spectator", False),
                "alive": p["alive"],
                "death_cause": p.get("death_cause"),
                "revealed_idiot": p["revealed_idiot"],
                "role": p["role"] if show_role else None,
                "is_enchanted": (p["id"] in room["enchanted"]) if (reveal_all or my_role == "Người thổi sáo" or p["id"] == player_id) else False,
            })

        # Determine Witch's victim preview
        witch_victim_name = None
        if my_role == "Phù thủy" and room["phase"] == "night" and me and me["alive"]:
            wolf_votes = room["night_actions"].get("wolf_votes", {})
            if wolf_votes:
                counts: Dict[str, int] = {}
                for _, tid in wolf_votes.items():
                    counts[tid] = counts.get(tid, 0) + 1
                w_tid = max(counts.items(), key=lambda x: x[1])[0]
                v = self._get_player(room, w_tid)
                if v:
                    witch_victim_name = v["name"]

        seconds_left = max(0, int(room["phase_deadline"] - time.time())) if room["phase_deadline"] else 0
        is_infinite_timer = bool(
            room["phase"] in ("night", "day_discuss", "day_vote") and not room["phase_deadline"]
        )

        vote_counts: Dict[str, int] = {}
        if room["phase"] == "day_vote":
            for _, tid in room["votes"].items():
                vote_counts[tid] = vote_counts.get(tid, 0) + 1
            if room["cursed_player"]:
                vote_counts[room["cursed_player"]] = vote_counts.get(room["cursed_player"], 0) + 2

        return {
            "room_id": room["room_id"],
            "game_uid": room.get("game_uid", ""),
            "host_id": room["host_id"],
            "phase": room["phase"],
            "day_number": room["day_number"],
            "seconds_left": seconds_left,
            "is_infinite_timer": is_infinite_timer,
            "phase_timers": room.get("phase_timers", {
                "night": NIGHT_DURATION,
                "day_discuss": DISCUSS_DURATION,
                "day_vote": VOTE_DURATION,
            }),
            "version": room["version"],
            "role_counts": room["role_counts"],
            "players": players_view,
            "logs": room["logs"],
            "wolf_chat": room["wolf_chat"] if (i_am_wolf or reveal_all) else [],
            "winner": room["winner"],
            "vote_counts": vote_counts,
            "my_vote": room["votes"].get(player_id),
            "hunter_turn": room["hunter_queue"][0]["player_id"] if room["hunter_queue"] else None,
            "avenger_turn": room["avenger_queue"][0]["player_id"] if room.get("avenger_queue") else None,
            "sheriff_id": room.get("sheriff_id"),
            "deputy_id": room.get("deputy_id"),
            "me": {
                "id": me["id"] if me else None,
                "name": me["name"] if me else None,
                "is_spectator": is_spectator,
                "role": my_role,
                "role_info": ROLES_CATALOG.get(my_role) if my_role else None,
                "alive": me["alive"] if me else False,
                "revealed_idiot": me["revealed_idiot"] if me else False,
                "secrets": me["secrets"] if me else [],
                "night_submitted": player_id in room["night_actions"].get("submitted", set()),
                "witch_potions": room["witch_potions"].get(player_id),
                "witch_night_choice": room["night_actions"].get("witch", {}).get(player_id, {}),
                "witch_victim_name": witch_victim_name,
                "apothecary_potions": room.get("apothecary_potions", {}).get(player_id),
                "apothecary_night_choice": room["night_actions"].get("apothecary", {}).get(player_id, {}),
                "thief_choices": room.get("thief_choices", {}).get(player_id, []) if my_role == "Ăn trộm" else [],
                "actor_roles": room.get("actor_roles", {}).get(player_id, []) if my_role == "Diễn viên" else [],
                "actor_active": room.get("actor_active", {}).get(player_id) if my_role == "Diễn viên" else None,
                "last_protected": room["last_protected"] if my_role == "Bảo vệ" else None,
                "hypnotist_last": room.get("hypnotist_last", {}).get(player_id) if my_role == "Thầy thôi miên" else None,
                "infect_used": player_id in room["infect_used"],
                "wolf_infect_armed": room["night_actions"].get("infect_by") == player_id,
                "wolf_extra_chosen": bool(room["night_actions"].get("big_bad_wolf")),
                "dead_wolves_count": room.get("dead_wolves_count", 0),
                "fire_wolf_uses": room.get("fire_wolf_uses", {}).get(player_id, 0),
                "fox_disabled": player_id in room["fox_disabled"],
                "villager_powers_lost": room["villager_powers_lost"],
                "ability_silenced": player_id in room.get("silenced_abilities", set()),
                "silenced_today": player_id in room.get("silenced_today", set()),
                "any_wolf_dead": self._any_wolf_dead(room),
                "first_dead_name": (self._get_player(room, room.get("first_dead_id")) or {}).get("name"),
                "medium_uses": room.get("medium_uses", {}).get(player_id, 0),
                "puppeteer_used": player_id in room.get("puppeteer_used", set()),
                "arsonist_used": player_id in room.get("arsonist_used", set()),
                "knight_used": player_id in room.get("knight_used", set()),
                "judge_used": player_id in room.get("judge_used", set()),
                "servant_armed": player_id in room.get("servant_ready", set()),
                "assassin_ready": (
                    room.get("vote_history_counts", {}).get(player_id, 0) >= 4
                    and (room["day_number"] - room.get("assassin_last_night", {}).get(player_id, -10)) >= 2
                ) if my_role == "Sát thủ" else False,
            },
        }
