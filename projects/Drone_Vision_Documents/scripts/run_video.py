"""Run the GUI-independent pipeline against an MP4 file."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pipeline import VisionPipeline
from src.utils.config import load_config


def main() -> int:
    parser = argparse.ArgumentParser(description="Track objects in a video file")
    parser.add_argument("input", help="Path to an MP4/AVI/MOV/MKV file")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--model", help="Override model weights")
    parser.add_argument("--confidence", type=float, help="Override confidence threshold")
    parser.add_argument("--classes", nargs="+", help="Class names to detect")
    parser.add_argument("--output", help="Write annotated MP4 to this path")
    args = parser.parse_args()
    overrides = {"model": {}}
    if args.model:
        overrides["model"]["weights"] = args.model
    if args.confidence is not None:
        overrides["model"]["confidence_threshold"] = args.confidence
    if args.classes:
        overrides["model"]["classes"] = args.classes
    pipeline = VisionPipeline(load_config(args.config, overrides))
    try:
        pipeline.open(args.input)
        if args.output:
            pipeline.set_export_path(args.output)
        print(f"Device: {pipeline.device}; processing {args.input}")
        while pipeline.process_next() is not None:
            pass
        stats = pipeline.performance.snapshot
        print(f"Completed {stats.frames} frames | {stats.fps:.1f} FPS | YOLO {stats.inference_ms:.1f} ms | tracking {stats.tracking_ms:.1f} ms")
    finally:
        pipeline.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
