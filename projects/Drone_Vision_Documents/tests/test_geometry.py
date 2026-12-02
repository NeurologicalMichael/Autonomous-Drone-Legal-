from src.utils.geometry import box_center, frame_center


def test_box_center() -> None:
    assert box_center((10, 20, 30, 60)) == (20.0, 40.0)


def test_frame_center() -> None:
    assert frame_center((1080, 1920, 3)) == (960.0, 540.0)
