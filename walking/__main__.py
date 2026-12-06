"""Command-line entry for the walking module.

Example: ``python -m walking 甲 9 12`` prints the settled room and position.
"""

from __future__ import annotations

import argparse

from .movement import walk
from .rooms import normalize_room


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resolve one rightward beat")
    parser.add_argument("room", help="起步房间：甲/乙（或 A/B）")
    parser.add_argument("position", type=int, help="起步坐标")
    parser.add_argument("step", type=int, help="本拍步长")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    result = walk(args.room, args.position, args.step)
    start_room = normalize_room(args.room)

    if args.json:
        import json

        print(
            json.dumps(
                {
                    "start": {
                        "room": start_room,
                        "position": args.position,
                        "step": args.step,
                    },
                    "person": {"room": result.room, "position": result.position},
                    "crossings": [
                        {
                            "source_room": crossing.source_room,
                            "exit_position": crossing.exit_position,
                            "destination_room": crossing.destination_room,
                            "landing_position": crossing.landing_position,
                            "distance_to_exit": crossing.distance_to_exit,
                            "carried_distance": crossing.carried_distance,
                        }
                        for crossing in result.crossings
                    ],
                },
                ensure_ascii=False,
            )
        )
    else:
        print(f"{result.room}房 {result.position}（过门 {result.crossing_count} 次）")
        for index, crossing in enumerate(result.crossings, start=1):
            print(
                f"  {index}. {crossing.source_room}房出口 {crossing.exit_position} "
                f"→ {crossing.destination_room}房落点 {crossing.landing_position}；"
                f"到出口用 {crossing.distance_to_exit}，"
                f"从落点继续走 {crossing.carried_distance}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
