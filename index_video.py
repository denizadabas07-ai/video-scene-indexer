"""Index abrupt scene cuts and write thumbnails for a local video."""

import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np


def features(frame):
    small = cv2.resize(frame, (96, 54), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [12, 4, 4], [0, 180, 0, 256, 0, 256])
    return small.astype(np.float32), cv2.normalize(hist, None, alpha=1, norm_type=cv2.NORM_L1)


def score(first, second):
    left, h_left = first
    right, h_right = second
    histogram = cv2.compareHist(h_left, h_right, cv2.HISTCMP_BHATTACHARYYA)
    pixel_change = float(np.abs(left - right).mean()) / 255
    return min(1.0, .65 * histogram + .35 * pixel_change)


def index_video(path, threshold=.48, minimum=12, thumbnails=None):
    if not math.isfinite(threshold) or not 0 < threshold <= 1 or minimum < 1:
        raise ValueError("Threshold must be in (0,1] and minimum length must be positive.")
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise ValueError("Cannot open video.")
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps <= 0:
            raise ValueError("Video has no usable frame rate.")
        if thumbnails:
            thumbnails.mkdir(parents=True, exist_ok=True)
        scenes, previous = [], None
        frame_num = 0
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            current = features(frame)
            change = score(previous, current) if previous is not None else None
            new = not scenes or (change >= threshold and frame_num - scenes[-1]["frame"] >= minimum)
            if new:
                item = {"frame": frame_num, "seconds": round(frame_num / fps, 4),
                        "cut_score": round(change, 4) if change is not None else None}
                if thumbnails:
                    name = f"frame-{frame_num:06}.png"
                    if (thumbnails / name).resolve() == path.resolve():
                        raise ValueError("Thumbnail output would overwrite the video.")
                    preview = cv2.resize(frame, (320, max(1, round(320 * frame.shape[0] / frame.shape[1]))),
                                         interpolation=cv2.INTER_AREA)
                    saved, data = cv2.imencode(".png", preview)
                    if not saved:
                        raise OSError("Thumbnail encoding failed.")
                    (thumbnails / name).write_bytes(data.tobytes())
                    item["thumbnail"] = name
                scenes.append(item)
            previous = current
            frame_num += 1
        if not scenes:
            raise ValueError("No frames decoded.")
        return {"fps": fps, "decoded_frames": frame_num, "scene_starts": scenes}
    finally:
        capture.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--threshold", type=float, default=.48)
    parser.add_argument("--min-frames", type=int, default=12)
    parser.add_argument("--thumbnails", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(index_video(args.video, args.threshold, args.min_frames, args.thumbnails), indent=2))
    except (OSError, ValueError, cv2.error) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
