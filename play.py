#!/usr/bin/env python3
"""Orchestrate one beat: walking first, camera framing after settlement.

Examples:
    python3 play.py --check
    python3 play.py 甲 9 12
    python3 play.py A 9 12 --json
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Any, NamedTuple

from camera import CameraFrame, frame_room
from walking import WalkResult, normalize_room, walk


class CanonicalBeat(NamedTuple):
    room: str
    position: int
    step: int
    expected_room: str
    expected_position: int
    expected_left: int
    expected_right: int


# Every beat is restarted from the explicitly written room and position.
CANONICAL_BEATS: tuple[CanonicalBeat, ...] = (
    CanonicalBeat("甲", 0, 3, "甲", 3, 0, 8),
    CanonicalBeat("甲", 8, 3, "乙", 3, 0, 8),
    CanonicalBeat("甲", 7, 3, "乙", 2, 0, 8),
    CanonicalBeat("甲", 9, 12, "甲", 6, 2, 10),
    CanonicalBeat("乙", 6, 3, "甲", 2, 0, 8),
)


@dataclass(frozen=True, slots=True)
class BeatOutcome:
    start_room: str
    start_position: int
    step: int
    movement: WalkResult
    camera: CameraFrame

    @property
    def final_room(self) -> str:
        return self.movement.room

    @property
    def final_position(self) -> int:
        return self.movement.position


def play_beat(room: object, position: int, step: int) -> BeatOutcome:
    """Run the required order: complete walking, then frame the settled room."""

    start_room = normalize_room(room)
    movement = walk(start_room, position, step)
    camera_frame = frame_room(movement.room, movement.position)
    return BeatOutcome(
        start_room=start_room,
        start_position=position,
        step=step,
        movement=movement,
        camera=camera_frame,
    )


def outcome_to_dict(outcome: BeatOutcome) -> dict[str, Any]:
    return {
        "start": {
            "room": outcome.start_room,
            "position": outcome.start_position,
            "step": outcome.step,
        },
        "person": {
            "room": outcome.final_room,
            "position": outcome.final_position,
        },
        "camera": {
            "room": outcome.camera.room,
            "left": outcome.camera.left,
            "right": outcome.camera.right,
            "exit_position": outcome.camera.exit_position,
        },
        "crossings": [
            {
                "source_room": crossing.source_room,
                "exit_position": crossing.exit_position,
                "destination_room": crossing.destination_room,
                "landing_position": crossing.landing_position,
                "distance_to_exit": crossing.distance_to_exit,
                "carried_distance": crossing.carried_distance,
            }
            for crossing in outcome.movement.crossings
        ],
    }


def print_crossing_trace(outcome: BeatOutcome, indent: str = "  ") -> None:
    for index, crossing in enumerate(outcome.movement.crossings, start=1):
        print(
            f"{indent}过门 {index}：在{crossing.source_room}房走 "
            f"{crossing.distance_to_exit} 步到出口 {crossing.exit_position}；"
            f"进入{crossing.destination_room}房落点 {crossing.landing_position}，"
            f"还需从落点继续走 {crossing.carried_distance}"
        )


def print_outcome(outcome: BeatOutcome, *, verbose: bool = False) -> None:
    print(
        f"起点：{outcome.start_room}房 {outcome.start_position}，"
        f"本拍步长 {outcome.step}"
    )
    if verbose:
        print_crossing_trace(outcome)
    print(f"人落定：{outcome.final_room}房 {outcome.final_position}")
    print(
        f"镜头：{outcome.camera.room}房，"
        f"左缘 {outcome.camera.left}，右缘 {outcome.camera.right}"
    )


def check_canonical(*, verbose: bool = False, as_json: bool = False) -> int:
    outcomes: list[BeatOutcome] = []
    failures: list[str] = []

    for number, case in enumerate(CANONICAL_BEATS, start=1):
        outcome = play_beat(case.room, case.position, case.step)
        outcomes.append(outcome)
        actual = (
            outcome.final_room,
            outcome.final_position,
            outcome.camera.left,
            outcome.camera.right,
        )
        expected = (
            case.expected_room,
            case.expected_position,
            case.expected_left,
            case.expected_right,
        )

        if as_json:
            continue

        print(
            f"拍 {number}：从{case.room}房 {case.position} 走 {case.step}"
        )
        if verbose or number == 4:
            print_crossing_trace(outcome)
        print(
            f"  人停在 {outcome.final_room}房 {outcome.final_position}；"
            f"镜头左缘 {outcome.camera.left}、右缘 {outcome.camera.right}"
        )

        if actual != expected:
            failures.append(
                f"拍 {number} 失败：实际 {actual}，期望 {expected}"
            )
            print(f"  ❌ 期望 {expected}")
        else:
            print("  ✓ 符合指定结果")

    if as_json:
        print(
            json.dumps(
                [outcome_to_dict(outcome) for outcome in outcomes],
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if failures:
        print("\n".join(failures))
        return 1

    print("\n5 个指定拍点全部通过。")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="先走完一拍，再按落定房间取景"
    )
    parser.add_argument("room", nargs="?", help="起步房间：甲/乙（或 A/B）")
    parser.add_argument("position", nargs="?", type=int, help="起步坐标")
    parser.add_argument("step", nargs="?", type=int, help="本拍步长")
    parser.add_argument("--check", action="store_true", help="校验题中全部指定拍点")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="输出每次过门的接力过程"
    )
    args = parser.parse_args(argv)

    if args.check or args.room is None:
        return check_canonical(verbose=args.verbose, as_json=args.json)

    if args.position is None or args.step is None:
        parser.error("自定义拍需要同时提供 room、position 和 step，例如：play.py 甲 9 12")

    outcome = play_beat(args.room, args.position, args.step)
    if args.json:
        print(json.dumps(outcome_to_dict(outcome), ensure_ascii=False, indent=2))
    else:
        print_outcome(outcome, verbose=args.verbose)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
