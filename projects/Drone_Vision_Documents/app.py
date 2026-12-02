from src.gui import run_app
from src.utils.config import load_config
from src.utils.paths import resource_path


if __name__ == "__main__":
    raise SystemExit(run_app(load_config(resource_path("config.yaml"))))
