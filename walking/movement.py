"""Resolve one rightward beat, including repeated door relays."""

from __future__ import annotations

from .result import Crossing, WalkResult
from .rooms import ROOMS, normalize_room


def _validate_non_negative_int(value: object, field_name: str) -> int:
    # ``bool`` is a subclass of ``int``, but True/False are not valid lengths.
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field_name} 必须是整数")
    if value < 0:
        raise ValueError(f"{field_name} 不能为负数")
    return value


def walk(room: object, position: int, step_length: int) -> WalkResult:
    """Walk one complete beat from an explicitly restarted room/position.

    The movement rules are:

    * If the remaining length is shorter than the distance to the exit, the
      person stops inside the current room.
    * If it equals that distance, the person steps on the exit and appears at
      the destination landing with no extra distance.
    * If it is longer, the distance to the exit is consumed first; the leftover
      distance continues rightward from the destination landing in the same
      beat. Another exit may trigger another relay.

    The camera is intentionally not consulted here.
    """

    start_room = normalize_room(room)
    start_position = _validate_non_negative_int(position, "position")
    step = _validate_non_negative_int(step_length, "step_length")

    current_room = start_room
    current_position = start_position
    remaining = step
    crossings: list[Crossing] = []

    while True:
        current_room_spec = ROOMS[current_room]
        exit_position = current_room_spec.exit_position

        if current_position >= exit_position:
            raise ValueError(
                f"{current_room}房的起步位置 {current_position} "
                f"必须位于出口 {exit_position} 左侧"
            )

        distance_to_exit = exit_position - current_position

        if remaining < distance_to_exit:
            return WalkResult(
                room=current_room,
                position=current_position + remaining,
                requested_step=step,
                crossings=tuple(crossings),
            )

        # Reaching the exit consumes exactly ``distance_to_exit``. Any excess
        # is walked from the landing in the destination room.
        carried_distance = remaining - distance_to_exit
        crossings.append(
            Crossing(
                source_room=current_room,
                exit_position=exit_position,
                destination_room=current_room_spec.destination_room,
                landing_position=current_room_spec.landing_position,
                distance_to_exit=distance_to_exit,
                carried_distance=carried_distance,
            )
        )

        current_room = current_room_spec.destination_room
        current_position = current_room_spec.landing_position
        remaining = carried_distance

        # Exact contact with an exit means the beat ends at the landing.
        if remaining == 0:
            return WalkResult(
                room=current_room,
                position=current_position,
                requested_step=step,
                crossings=tuple(crossings),
            )


# A name matching the task's "one beat's step length is given on the spot".
def take_beat(room: object, position: int, step_length: int) -> WalkResult:
    """Alias for :func:`walk`."""

    return walk(room, position, step_length)
