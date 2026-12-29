import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gui.render_loop import FramePacer


class FramePacerTests(unittest.TestCase):
    def test_idle_redraws_are_limited_and_activity_restores_response(self):
        pacer = FramePacer(0)
        self.assertAlmostEqual(pacer.delay(1.0, 1.005), 0.095)
        pacer.activity(1.005)
        self.assertAlmostEqual(pacer.delay(1.01, 1.015), 1/60 - 0.005)
        self.assertAlmostEqual(pacer.delay(2.0, 2.005), 0.095)

    def test_slow_frames_do_not_add_another_frame_of_sleep(self):
        pacer = FramePacer(0)
        self.assertEqual(pacer.delay(0, 0.05), 0)
        self.assertEqual(pacer.delay(1, 1.2), 0)


if __name__ == '__main__':
    unittest.main()
