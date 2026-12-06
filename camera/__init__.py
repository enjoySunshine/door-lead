"""Camera directory: framing is calculated only after walking settles."""

from .framing import (
    CAMERA_ROOM_EXITS,
    DEFAULT_LEFT_MARGIN,
    DEFAULT_VIEW_WIDTH,
    Camera,
    CameraFrame,
    frame_position,
    frame_room,
    normalize_camera_room,
)

__all__ = [
    "CAMERA_ROOM_EXITS",
    "DEFAULT_LEFT_MARGIN",
    "DEFAULT_VIEW_WIDTH",
    "Camera",
    "CameraFrame",
    "frame_position",
    "frame_room",
    "normalize_camera_room",
]
