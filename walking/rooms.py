"""Walking domain: room layout and one-beat movement with door relay."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


JIA: Final[str] = "甲"
YI: Final[str] = "乙"

ROOM_ALIASES: Final[dict[str, str]] = {
    JIA: JIA,
    "jia": JIA,
    "Jia": JIA,
    "JIA": JIA,
    "a": JIA,
    "A": JIA,
    YI: YI,
    "yi": YI,
    "Yi": YI,
    "YI": YI,
    "b": YI,
    "B": YI,
}


@dataclass(frozen=True, slots=True)
class RoomSpec:
    """A room's right-hand exit and the landing room beyond that exit."""

    room_id: str
    exit_position: int
    destination_room: str
    landing_position: int


ROOMS: Final[dict[str, RoomSpec]] = {
    JIA: RoomSpec(
        room_id=JIA,
        exit_position=10,
        destination_room=YI,
        landing_position=2,
    ),
    YI: RoomSpec(
        room_id=YI,
        exit_position=8,
        destination_room=JIA,
        landing_position=1,
    ),
}


def normalize_room(room: object) -> str:
    """Normalize Chinese room names and common A/B aliases."""

    if not isinstance(room, str):
        raise TypeError("房间必须是 '甲' 或 '乙' 字符串")

    key = room.strip()
    normalized = ROOM_ALIASES.get(key)
    if normalized is None:
        raise ValueError(f"未知房间 {room!r}；只支持 '甲'/'乙'（别名 A/B）")
    return normalized
