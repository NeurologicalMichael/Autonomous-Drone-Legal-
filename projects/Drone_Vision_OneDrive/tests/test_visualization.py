from collections import deque

import numpy as np

from src.utils.config import load_config
from src.visualization import annotate_frame


def test_trajectory_rendering_can_be_toggled_without_clearing_history() -> None:
    config = load_config()
    trails = {7: deque([(10, 30), (40, 30)], maxlen=40)}

    config["visualization"]["show_trajectory"] = False
    without_trail = annotate_frame(np.zeros((60, 60, 3), dtype=np.uint8), [], None, trails, config)
    assert without_trail[30, 25].tolist() == [0, 0, 0]
    assert list(trails[7]) == [(10, 30), (40, 30)]

    config["visualization"]["show_trajectory"] = True
    with_trail = annotate_frame(np.zeros((60, 60, 3), dtype=np.uint8), [], None, trails, config)
    assert with_trail[30, 25].tolist() == [0, 0, 255]
