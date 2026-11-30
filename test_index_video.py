from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from index_video import index_video
from make_demo import write_demo


class SceneTests(unittest.TestCase):
    def test_expected_cut_frames_and_exact_cfr_times(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            example = folder / "sample.avi"
            write_demo(example)
            report = index_video(example, thumbnails=folder / "thumbs")
            self.assertEqual(report["decoded_frames"], 72)
            self.assertEqual([r["frame"] for r in report["scene_starts"]], [0, 24, 48])
            self.assertEqual([r["seconds"] for r in report["scene_starts"]], [0, 2, 4])
            self.assertTrue(all((folder / "thumbs" / r["thumbnail"]).stat().st_size
                                for r in report["scene_starts"]))

    def test_minimum_duration_suppresses_early_cut(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.avi"
            write_demo(path)
            self.assertEqual([r["frame"] for r in index_video(path, minimum=30)["scene_starts"]], [0, 48])

    def test_bad_threshold_rejected(self):
        with self.assertRaisesRegex(ValueError, "Threshold"):
            index_video(Path("unused"), threshold=float("nan"))
