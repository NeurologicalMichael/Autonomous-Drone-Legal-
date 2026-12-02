from src.utils.config import load_config


def test_config_merges_defaults_and_overrides(tmp_path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text("model:\n  confidence_threshold: 0.6\ntracking:\n  trajectory_length: 10\n", encoding="utf-8")
    config = load_config(path, {"model": {"weights": "custom.pt"}})
    assert config["model"]["confidence_threshold"] == 0.6
    assert config["model"]["weights"] == "custom.pt"
    assert config["tracking"]["target_lost_frames"] == 20
