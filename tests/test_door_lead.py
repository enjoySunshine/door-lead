import io
import json
import unittest
from contextlib import redirect_stdout

from camera import Camera, frame_room
from play import CANONICAL_BEATS, main as play_main, play_beat
from walking import walk


class CanonicalSpecTests(unittest.TestCase):
    def test_every_written_beat_matches_spec(self) -> None:
        for case in CANONICAL_BEATS:
            with self.subTest(case=case):
                outcome = play_beat(case.room, case.position, case.step)
                self.assertEqual(outcome.final_room, case.expected_room)
                self.assertEqual(outcome.final_position, case.expected_position)
                self.assertEqual(outcome.camera.left, case.expected_left)
                self.assertEqual(outcome.camera.right, case.expected_right)

    def test_main_trial_chain_trace_and_camera(self) -> None:
        result = walk("甲", 9, 12)

        self.assertEqual((result.room, result.position), ("甲", 6))
        self.assertEqual(
            [
                (
                    crossing.source_room,
                    crossing.exit_position,
                    crossing.destination_room,
                    crossing.landing_position,
                    crossing.distance_to_exit,
                    crossing.carried_distance,
                )
                for crossing in result.crossings
            ],
            [
                ("甲", 10, "乙", 2, 1, 11),
                ("乙", 8, "甲", 1, 6, 5),
            ],
        )

        frame = frame_room(result.room, result.position)
        self.assertEqual((frame.left, frame.right), (2, 10))

    def test_exact_exit_contact_appears_at_landing_with_zero_excess(self) -> None:
        result = walk("甲", 7, 3)
        self.assertEqual((result.room, result.position), ("乙", 2))
        self.assertEqual(result.crossing_count, 1)
        self.assertEqual(result.crossings[0].carried_distance, 0)

        frame = frame_room(result.room, result.position)
        self.assertEqual((frame.left, frame.right), (0, 8))

    def test_short_beat_never_crosses(self) -> None:
        result = walk("甲", 0, 3)
        self.assertEqual((result.room, result.position), ("甲", 3))
        self.assertEqual(result.crossings, ())

        frame = frame_room(result.room, result.position)
        self.assertEqual((frame.left, frame.right), (0, 8))

    def test_one_extra_unit_after_a_crossing_continues_from_landing(self) -> None:
        first = walk("甲", 8, 3)
        self.assertEqual((first.room, first.position), ("乙", 3))
        self.assertEqual(first.crossings[0].carried_distance, 1)

        second = walk("乙", 6, 3)
        self.assertEqual((second.room, second.position), ("甲", 2))
        self.assertEqual(second.crossings[0].carried_distance, 1)


class CameraFramingTests(unittest.TestCase):
    def test_edge_clamping_rules(self) -> None:
        self.assertEqual(
            (frame_room("甲", 0).left, frame_room("甲", 0).right), (0, 8)
        )
        self.assertEqual(
            (frame_room("甲", 3).left, frame_room("甲", 3).right), (0, 8)
        )
        self.assertEqual(
            (frame_room("甲", 6).left, frame_room("甲", 6).right), (2, 10)
        )
        # Raw right edge would be 13, but the Jia exit at 10 blocks it.
        self.assertEqual(
            (frame_room("甲", 9).left, frame_room("甲", 9).right), (5, 10)
        )
        self.assertEqual(
            (frame_room("乙", 3).left, frame_room("乙", 3).right), (0, 8)
        )
        # Raw left edge would be -1, so coordinate 0 blocks it first.
        self.assertEqual(
            (frame_room("乙", 1).left, frame_room("乙", 1).right), (0, 8)
        )

    def test_camera_only_keeps_latest_settled_room(self) -> None:
        camera = Camera()
        first = camera.capture("甲", 0)
        second = camera.capture("甲", 6)

        self.assertEqual((first.left, first.right), (0, 8))
        self.assertEqual((second.left, second.right), (2, 10))
        self.assertIs(camera.current_frame, second)


class MovementEdgeTests(unittest.TestCase):
    def test_zero_step_is_stationary(self) -> None:
        result = walk("乙", 6, 0)
        self.assertEqual((result.room, result.position), ("乙", 6))
        self.assertEqual(result.crossings, ())

    def test_three_door_relays_in_one_beat(self) -> None:
        # 甲0 +26:
        # 甲->甲10 uses 10, carry 16 from 乙2;
        # 乙->乙8 uses 6, carry 10 from 甲1;
        # 甲->甲10 uses 9, carry 1 from 乙2;
        # final 乙3.
        result = walk("甲", 0, 26)
        self.assertEqual((result.room, result.position), ("乙", 3))
        self.assertEqual(result.crossing_count, 3)
        self.assertEqual(
            [crossing.carried_distance for crossing in result.crossings],
            [16, 10, 1],
        )

    def test_room_aliases_are_accepted(self) -> None:
        self.assertEqual(walk("A", 9, 12).room, "甲")
        self.assertEqual(walk("B", 6, 3).room, "甲")

    def test_invalid_inputs_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            walk("丙", 0, 1)
        with self.assertRaises(ValueError):
            walk("甲", -1, 1)
        with self.assertRaises(ValueError):
            walk("甲", 0, -1)
        with self.assertRaises(TypeError):
            walk("甲", 1.0, 1)
        with self.assertRaises(TypeError):
            walk("甲", 0, True)


class CliTests(unittest.TestCase):
    def test_check_command_passes(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = play_main(["--check"])
        self.assertEqual(exit_code, 0)
        self.assertIn("5 个指定拍点全部通过", output.getvalue())

    def test_custom_json_command(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = play_main(["甲", "9", "12", "--json"])
        self.assertEqual(exit_code, 0)
        payload = json.loads(output.getvalue())
        self.assertEqual(payload["person"], {"room": "甲", "position": 6})
        self.assertEqual(payload["camera"], {
            "room": "甲",
            "left": 2,
            "right": 10,
            "exit_position": 10,
        })
        self.assertEqual(len(payload["crossings"]), 2)


if __name__ == "__main__":
    unittest.main()
