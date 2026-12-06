"""Command-line entry for camera framing.

Example: ``python -m camera 甲 6`` prints ``left=2 right=10``.
"""

from __future__ import annotations

import argparse

from .framing import frame_room


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calculate the settled camera frame")
    parser.add_argument("room", help="房间：甲/乙（或 A/B）")
    parser.add_argument("position", type=int, help="落定坐标")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)

    frame = frame_room(args.room, args.position)
    if args.json:
        import json

        print(
            json.dumps(
                {
                    "room": frame.room,
                    "position": frame.position,
                    "left": frame.left,
                    "right": frame.right,
                    "exit_position": frame.exit_position,
                },
                ensure_ascii=False,
            )
        )
    else:
        print(f"{frame.room}房 {frame.position}: 左缘={frame.left} 右缘={frame.right}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
