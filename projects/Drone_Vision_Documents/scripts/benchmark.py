"""Benchmark the perception pipeline without GUI rendering."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pipeline import VisionPipeline
from src.utils.config import load_config


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark YOLO + BoT-SORT on a video")
    parser.add_argument("input")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--frames", type=int, default=0, help="0 means all frames")
    args = parser.parse_args()
    pipeline = VisionPipeline(load_config(args.config))
    started = time.perf_counter()
    try:
        pipeline.open(args.input)
        while args.frames == 0 or pipeline.performance.snapshot.frames < args.frames:
            if pipeline.process_next() is None:
                break
        stats = pipeline.performance.snapshot
        elapsed = time.perf_counter() - started
        print("Drone Vision benchmark")
        print(f"  Device: {pipeline.device}")
        print(f"  Frames: {stats.frames}")
        print(f"  Throughput: {stats.frames / elapsed if elapsed else 0:.2f} FPS")
        print(f"  YOLO inference: {stats.inference_ms:.2f} ms/frame")
        print(f"  BoT-SORT + processing: {stats.tracking_ms:.2f} ms/frame")
        print(f"  Total frame latency: {stats.frame_ms:.2f} ms/frame")
    finally:
        pipeline.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
