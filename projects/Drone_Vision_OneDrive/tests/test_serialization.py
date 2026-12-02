import json

from src.telemetry import TargetTelemetry


def test_telemetry_is_json_serializable() -> None:
    payload = TargetTelemetry(track_id=3, class_name="car", visible=True, timestamp=1.0).to_dict()
    assert json.loads(json.dumps(payload))["track_id"] == 3
    assert payload["target_id"] == 3
    assert payload["class"] == "car"
