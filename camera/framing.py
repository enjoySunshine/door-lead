"""Camera framing after walking has settled the person in a room."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


# The camera only needs each settled room's right-hand boundary. These values
# are the same room layout used by the walking module's door relays.
CAMERA_ROOM_EXITS: Final[dict[str, int]] = {
    "甲": 10,
    "乙": 8,
    "A": 10,
    "B": 8,
    "a": 10,
    "b": 8,
}

DEFAULT_LEFT_MARGIN: Final[int] = 4
DEFAULT_VIEW_WIDTH: Final[int] = 8


@dataclass(frozen=True, slots=True)
class CameraFrame:
    """The inclusive coordinate interval visible after settling."""

    room: str
    position: int
    left: int
    right: int
    exit_position: int


def _validate_positive_int(value: object, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field_name} 必须是整数")
    if value <= 0:
        raise ValueError(f"{field_name} 必须为正数")
    return value


def frame_position(
    position: int,
    *,
    exit_position: int,
    left_margin: int = DEFAULT_LEFT_MARGIN,
    view_width: int = DEFAULT_VIEW_WIDTH,
) -> CameraFrame:
    """Compute framing for a settled coordinate and its room exit.

    The left edge is ``position - left_margin``, clamped at coordinate 0.
    The right edge is ``left + view_width``, then clamped by the room exit.
    """

    if isinstance(position, bool) or not isinstance(position, int):
        raise TypeError("position 必须是整数")
    if position < 0:
        raise ValueError("position 不能为负数")

    exit_edge = _validate_positive_int(exit_position, "exit_position")
    margin = _validate_positive_int(left_margin, "left_margin")
    width = _validate_positive_int(view_width, "view_width")

    if position > exit_edge:
        raise ValueError(
            f"落点 {position} 已越过房间出口 {exit_edge}；"
            "镜头只应在走路模块落定后取景"
        )

    left = max(0, position - margin)
    right = min(left + width, exit_edge)

    return CameraFrame(
        room="",
        position=position,
        left=left,
        right=right,
        exit_position=exit_edge,
    )


def normalize_camera_room(room: object) -> str:
    if not isinstance(room, str):
        raise TypeError("房间必须是 '甲' 或 '乙' 字符串")
    key = room.strip()
    if key in ("甲", "A", "a"):
        return "甲"
    if key in ("乙", "B", "b"):
        return "乙"
    raise ValueError(f"未知房间 {room!r}；只支持 '甲'/'乙'（别名 A/B）")


def frame_room(room: object, position: int) -> CameraFrame:
    """Frame the settled room named by ``room``."""

    room_id = normalize_camera_room(room)
    frame = frame_position(position, exit_position=CAMERA_ROOM_EXITS[room_id])
    return CameraFrame(
        room=room_id,
        position=frame.position,
        left=frame.left,
        right=frame.right,
        exit_position=frame.exit_position,
    )


class Camera:
    """Small stateful camera façade for sequential play."""

    def __init__(
        self,
        *,
        left_margin: int = DEFAULT_LEFT_MARGIN,
        view_width: int = DEFAULT_VIEW_WIDTH,
    ) -> None:
        self.left_margin = left_margin
        self.view_width = view_width
        self.current_frame: CameraFrame | None = None

    def capture(self, room: object, position: int) -> CameraFrame:
        """Recompute both edges only from the final settled room/position."""

        room_id = normalize_camera_room(room)
        self.current_frame = frame_position(
            position,
            exit_position=CAMERA_ROOM_EXITS[room_id],
            left_margin=self.left_margin,
            view_width=self.view_width,
        )
        # Restore the normalized room name on the stored frame.
        self.current_frame = CameraFrame(
            room=room_id,
            position=self.current_frame.position,
            left=self.current_frame.left,
            right=self.current_frame.right,
            exit_position=self.current_frame.exit_position,
        )
        return self.current_frame

    # More domain-readable alias.
    look_at = capture
