# Drone Vision

Windows-first desktop object detection and target-tracking application with a GUI-independent Python perception pipeline:

```text
MP4 / webcam -> YOLO (PyTorch/CUDA) -> Ultralytics BoT-SORT -> OpenCV -> tracks + telemetry
```

It has deliberately **no flight control, motor, or autonomous-pursuit logic**. The output stops at perception, visualization, and a transport-agnostic target telemetry object.

## Install

Use Python 3.10–3.12 in a virtual environment. For NVIDIA CUDA, install the PyTorch build matching your CUDA driver first, following the [official PyTorch selector](https://pytorch.org/get-started/locally/). Then install the application packages:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

For CPU-only testing, the requirements install will work without CUDA; the app automatically selects `cpu`. YOLO weights download on first launch, so that first launch needs internet access.

## Desktop application

```powershell
python app.py
```

1. Choose **Open Video** and select an MP4, or choose **Use Webcam** and set the camera index.
2. Click **Start Tracking**. The device label reports `CUDA:0` or `CPU`.
3. Click a displayed object to select its persistent track ID as the target. Its box becomes yellow; other tracked objects use red boxes.
4. Use **Pause/Resume** or **Stop** as needed.
5. Choose **Export Annotated Video…** before or during tracking to write annotated frames to the chosen MP4. It defaults to your local **Videos** folder rather than OneDrive. Recording starts at the first/next frame; press **Stop** (or let the video end) before opening it. The app writes to a local temporary file and only publishes the playable MP4 after finalization.

The side panel displays target ID/class/confidence, target and frame-relative position via `error_x`/`error_y`, velocity in pixels/second, visibility, timestamp, state, FPS, YOLO inference latency, BoT-SORT/processing latency, and total frame latency.

## Headless commands

Process an MP4:

```powershell
python scripts/run_video.py input.mp4
python scripts/run_video.py input.mp4 --output output/annotated.mp4 --confidence 0.45 --classes person car truck
```

Process a webcam:

```powershell
python scripts/run_camera.py --camera 0
python scripts/run_camera.py --camera 0 --output output/webcam.mp4
```

Benchmark an MP4:

```powershell
python scripts/benchmark.py input.mp4
python scripts/benchmark.py input.mp4 --frames 300
```

Run the core tests:

```powershell
python -m pytest -q
```

## Configuration

[`config.yaml`](config.yaml) holds model weights, confidence/IoU thresholds, default class names, input size, trail length, lost-target grace frames, display style, recording defaults, and telemetry settings. CLI options override corresponding YAML values. The initial model is `yolo11n.pt` for responsive local testing; change `model.weights` to another supported Ultralytics model when accuracy matters more than latency.

## Project design

- `src/pipeline.py` is the reusable, headless perception orchestration layer.
- `src/detection/` exposes `Detector`; `UltralyticsYOLODetector` is the current PyTorch/CUDA implementation. A TensorRT adapter can replace it without affecting GUI, drawing, telemetry, or video input/output code.
- `src/tracking/` converts Ultralytics BoT-SORT results into compact `Track` values used everywhere else.
- `src/telemetry/` owns the target state machine and serializable `TargetTelemetry`. Add UART, CAN, MAVLink, or UDP consumers around this object without changing the vision pipeline.
- `src/gui/` only renders frames and sends user intents to the pipeline worker.
- `src/video/` supports OpenCV file and webcam sources today; RTSP URLs and Jetson GStreamer CSI pipeline strings can be passed to `VideoSource` later.

Target states are `NO_TARGET`, `TARGET_VISIBLE`, and `TARGET_TEMPORARILY_LOST`. A target remains temporarily lost for `tracking.target_lost_frames`; after that it is cleared.

## Current limitations

- The current BoT-SORT implementation uses Ultralytics' mature integrated tracker. Its measured tracker timing includes Ultralytics preprocessing/postprocessing around BoT-SORT; it is still kept separately from the reported YOLO inference timing.
- Clicking maps to the stretched in-window video preview; if the GUI layout changes substantially, preserve-aspect coordinate mapping should be added.
- MP4 export uses OpenCV's `mp4v` encoder, whose output compatibility depends on installed Windows codecs.
- A live camera's throughput depends on camera driver, model size, and GPU; there is intentionally no frame-dropping queue yet.
- No TensorRT engine, CSI camera pipeline tuning, MAVLink, UART/CAN/UDP transport, or flight control is implemented.

## Recommended next step

First run a representative drone video and record the benchmark at your intended resolution. Once tracking quality and throughput are acceptable, add a Jetson GStreamer CSI/RTSP source and a TensorRT-backed `Detector` implementation, then validate it as the same headless pipeline before adding any telemetry transport.

## Windows app build

Build a double-clickable Windows executable:

```powershell
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File scripts/build_windows.ps1
```

The application is created at `dist\Drone Vision\Drone Vision.exe` with the crimson-circle icon. Double-click it to run it without PowerShell, then right-click it (or its running taskbar icon) and choose **Pin to taskbar**.
