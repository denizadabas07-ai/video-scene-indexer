"""Generate 72 constant-rate frames with two known hard cuts."""

import argparse
from pathlib import Path
import cv2
import numpy as np


def write_demo(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 12, (240, 144))
    if not writer.isOpened():
        raise OSError("MJPEG video writer unavailable.")
    try:
        for scene, background in enumerate(((65, 86, 195), (170, 105, 38), (77, 148, 81))):
            for index in range(24):
                frame = np.full((144, 240, 3), background, np.uint8)
                cv2.rectangle(frame, (20 + index * 2, 75), (61 + index * 2, 112), (220, 235, 236), -1)
                cv2.putText(frame, str(scene + 1), (168, 71), cv2.FONT_HERSHEY_SIMPLEX, 1.65, (240, 240, 240), 2)
                writer.write(frame)
    finally:
        writer.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    write_demo(parser.parse_args().out)
