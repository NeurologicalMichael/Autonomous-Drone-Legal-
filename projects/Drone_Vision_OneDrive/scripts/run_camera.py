"""Run the GUI-independent pipeline against a webcam index."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pipeline import VisionPipeline
from src.utils.config import load_config


def main() -> int:
    parser = argparse.ArgumentParser(description="Track objects from a camera; Ctrl+C stops it")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--output", help="Optional annotated MP4 output")
    args = parser.parse_args()
    pipeline = VisionPipeline(load_config(args.config))
    try:
        pipeline.open(args.camera)
        if args.output:
            pipeline.set_export_path(args.output)
        print(f"Device: {pipeline.device}; camera {args.camera}; press Ctrl+C to stop")
        while pipeline.process_next() is not None:
            pass
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        pipeline.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
