import cv2
import numpy as np

from src.video.writer import AnnotatedVideoWriter


def test_writer_publishes_complete_video_only_on_release(tmp_path) -> None:
    destination = tmp_path / "annotated.mp4"
    writer = AnnotatedVideoWriter(str(destination), (32, 24), 10)
    writer.write(np.zeros((24, 32, 3), dtype=np.uint8))
    assert not destination.exists()
    saved_path = writer.release()
    assert saved_path == destination
    assert destination.exists() and destination.stat().st_size > 0
    capture = cv2.VideoCapture(str(destination))
    assert capture.isOpened()
    ok, _ = capture.read()
    capture.release()
    assert ok
