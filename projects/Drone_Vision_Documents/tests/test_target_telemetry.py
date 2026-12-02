from src.telemetry import TargetManager, TargetState
from src.tracking import Track


def track(track_id: int, box=(10.0, 20.0, 30.0, 40.0)) -> Track:
    return Track(track_id, 2, "car", 0.9, box)


def test_error_and_velocity() -> None:
    manager = TargetManager()
    manager.select_at(20, 30, [track(7)])
    first = manager.update([track(7)], (100, 100, 3), timestamp=10.0)
    assert (first.error_x, first.error_y) == (-30.0, -20.0)
    assert (first.frame_center_x, first.frame_center_y) == (50.0, 50.0)
    second = manager.update([track(7, (20, 30, 40, 50))], (100, 100, 3), timestamp=12.0)
    assert (second.velocity_x, second.velocity_y) == (5.0, 5.0)
    assert second.state == TargetState.TARGET_VISIBLE.value


def test_lost_target_transitions() -> None:
    manager = TargetManager(lost_frame_limit=2)
    manager.select_at(20, 30, [track(7)])
    assert manager.update([], (100, 100, 3), timestamp=1).state == TargetState.TARGET_TEMPORARILY_LOST.value
    assert manager.update([], (100, 100, 3), timestamp=2).state == TargetState.TARGET_TEMPORARILY_LOST.value
    assert manager.update([], (100, 100, 3), timestamp=3).state == TargetState.NO_TARGET.value
