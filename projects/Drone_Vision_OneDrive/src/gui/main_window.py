from __future__ import annotations

from pathlib import Path
import traceback

import cv2
from PySide6.QtCore import QStandardPaths, QThread, Qt, Signal
from PySide6.QtGui import QIcon, QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QGridLayout, QGroupBox, QHBoxLayout,
    QLabel, QMainWindow, QMessageBox, QProgressBar, QPushButton, QSpinBox, QVBoxLayout, QWidget,
)

from src.pipeline import VisionPipeline
from src.utils.paths import resource_path


class VideoLabel(QLabel):
    clicked = Signal(float, float)

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        self.clicked.emit(event.position().x(), event.position().y())
        super().mousePressEvent(event)


class PipelineWorker(QThread):
    frame_ready = Signal(QImage, object, object)
    status = Signal(str)
    progress = Signal(int, str)
    failed = Signal(str)
    stream_finished = Signal()

    def __init__(self, config: dict, source: str | int) -> None:
        super().__init__()
        self.config, self.source_value = config, source
        self.pipeline: VisionPipeline | None = None
        self.paused = False
        self.stopping = False
        self.class_names = list(config["model"]["classes"])
        self.export_path: str | None = None

    def set_paused(self, paused: bool) -> None:
        self.paused = paused

    def stop(self) -> None:
        self.stopping = True

    def set_classes(self, names: list[str]) -> None:
        self.class_names = names
        if self.pipeline:
            self.pipeline.set_classes(names)

    def set_export_path(self, path: str) -> None:
        self.export_path = path
        if self.pipeline:
            self.pipeline.set_export_path(path)
            self.status.emit(f"Exporting annotated video to {path}")

    def select_target(self, x: float, y: float, displayed_size: tuple[int, int]) -> None:
        if not self.pipeline or not self.pipeline.source:
            return
        source_width, source_height = self.pipeline.source.frame_size
        display_width, display_height = displayed_size
        if display_width and display_height:
            track_id = self.pipeline.select_target_at(x * source_width / display_width, y * source_height / display_height)
            if track_id is not None:
                self.status.emit(f"Selected target #{track_id}")

    def run(self) -> None:
        try:
            self.progress.emit(5, "Checking device and loading YOLO model…")
            self.pipeline = VisionPipeline(self.config)
            self.progress.emit(60, "YOLO model loaded — opening video source…")
            self.pipeline.open(self.source_value)
            self.progress.emit(75, "Preparing tracker and visualization…")
            self.pipeline.set_classes(self.class_names)
            if self.export_path:
                self.pipeline.set_export_path(self.export_path)
            self.progress.emit(90, "Warming up first inference…")
            self.status.emit(f"Running on {self.pipeline.device.upper()}")
            first_frame = True
            while not self.stopping:
                if self.paused:
                    self.msleep(25)
                    continue
                processed = self.pipeline.process_next()
                if processed is None:
                    self.stream_finished.emit()
                    break
                if first_frame:
                    self.progress.emit(100, "Tracking ready")
                    first_frame = False
                rgb = cv2.cvtColor(processed.frame, cv2.COLOR_BGR2RGB)
                image = QImage(rgb.data, rgb.shape[1], rgb.shape[0], rgb.strides[0], QImage.Format.Format_RGB888).copy()
                self.frame_ready.emit(image, processed.telemetry.to_dict(), processed.performance)
        except Exception:
            self.progress.emit(0, "Startup failed")
            self.failed.emit(traceback.format_exc())
        finally:
            if self.pipeline:
                for finished_path in self.pipeline.close():
                    self.status.emit(f"Export saved: {finished_path}")


class MainWindow(QMainWindow):
    def __init__(self, config: dict) -> None:
        super().__init__()
        self.config = config
        self.video_path: str | None = None
        self.export_path: str | None = None
        self.worker: PipelineWorker | None = None
        self.setWindowTitle("Drone Vision")
        self.setWindowIcon(QIcon(str(resource_path("assets/drone_vision.ico"))))
        self.resize(1260, 780)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QWidget()
        outer_layout = QVBoxLayout(root)
        layout = QHBoxLayout()
        self.video = VideoLabel("Open an MP4 or start the webcam")
        self.video.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video.setMinimumSize(800, 480)
        self.video.setStyleSheet("background: #161616; color: #ddd; border: 1px solid #444;")
        self.video.clicked.connect(self._select_target)
        layout.addWidget(self.video, 3)

        side = QVBoxLayout()
        open_button = QPushButton("Open Video")
        open_button.clicked.connect(self._open_video)
        webcam_button = QPushButton("Use Webcam")
        webcam_button.clicked.connect(self._use_webcam)
        self.start_button = QPushButton("Start Tracking")
        self.start_button.clicked.connect(self._start)
        self.pause_button = QPushButton("Pause")
        self.pause_button.clicked.connect(self._toggle_pause)
        stop_button = QPushButton("Stop")
        stop_button.clicked.connect(self._stop)
        export_button = QPushButton("Export Annotated Video…")
        export_button.clicked.connect(self._export)
        for button in (open_button, webcam_button, self.start_button, self.pause_button, stop_button, export_button):
            side.addWidget(button)

        classes_box = QGroupBox("Detect classes")
        classes_layout = QVBoxLayout(classes_box)
        self.class_checks: dict[str, QCheckBox] = {}
        for name in ("person", "car", "truck", "bicycle", "motorcycle"):
            check = QCheckBox(name.title())
            check.setChecked(name in self.config["model"]["classes"])
            check.stateChanged.connect(self._classes_changed)
            self.class_checks[name] = check
            classes_layout.addWidget(check)
        self.show_trajectory = QCheckBox("Show trajectory trails")
        self.show_trajectory.setChecked(bool(self.config["visualization"].get("show_trajectory", False)))
        self.show_trajectory.stateChanged.connect(self._trajectory_changed)
        classes_layout.addWidget(self.show_trajectory)
        side.addWidget(classes_box)

        camera_row = QHBoxLayout()
        camera_row.addWidget(QLabel("Camera index"))
        self.camera_index = QSpinBox()
        self.camera_index.setMinimum(0)
        self.camera_index.setValue(int(self.config["video"]["webcam_index"]))
        camera_row.addWidget(self.camera_index)
        side.addLayout(camera_row)
        self.device_label = QLabel("Device: pending")
        self.status_label = QLabel("Ready")
        self.telemetry_label = QLabel("No target selected")
        self.telemetry_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.performance_label = QLabel("FPS: —\nInference: —\nTracking: —\nFrame: —")
        info_box = QGroupBox("Target telemetry")
        info_layout = QVBoxLayout(info_box)
        info_layout.addWidget(self.telemetry_label)
        side.addWidget(self.device_label)
        side.addWidget(self.status_label)
        side.addWidget(info_box)
        side.addWidget(self.performance_label)
        side.addStretch()
        layout.addLayout(side, 1)
        outer_layout.addLayout(layout)
        self.loading_bar = QProgressBar()
        self.loading_bar.setRange(0, 100)
        self.loading_bar.setValue(0)
        self.loading_bar.setFormat("Ready")
        self.loading_bar.setTextVisible(True)
        self.loading_bar.setMinimumHeight(24)
        outer_layout.addWidget(self.loading_bar)
        self.setCentralWidget(root)

    def _open_video(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open video", "", "Video files (*.mp4 *.avi *.mov *.mkv)")
        if path:
            self.video_path = path
            self.status_label.setText(f"Selected: {Path(path).name}")

    def _use_webcam(self) -> None:
        self.video_path = None
        self.status_label.setText(f"Webcam {self.camera_index.value()} selected")

    def _start(self) -> None:
        if self.worker and self.worker.isRunning():
            return
        source: str | int = self.video_path if self.video_path else self.camera_index.value()
        self.worker = PipelineWorker(self.config, source)
        self.worker.frame_ready.connect(self._render)
        self.worker.status.connect(self._status)
        self.worker.progress.connect(self._progress)
        self.worker.failed.connect(self._failed)
        self.worker.stream_finished.connect(lambda: self.status_label.setText("Stream finished"))
        if self.export_path:
            self.worker.set_export_path(self.export_path)
        self.loading_bar.setRange(0, 100)
        self.loading_bar.setValue(0)
        self.loading_bar.setFormat("Starting…")
        self.worker.start()
        self.pause_button.setText("Pause")

    def _toggle_pause(self) -> None:
        if self.worker and self.worker.isRunning():
            self.worker.set_paused(not self.worker.paused)
            self.pause_button.setText("Resume" if self.worker.paused else "Pause")
            self.status_label.setText("Paused" if self.worker.paused else "Tracking")

    def _stop(self) -> None:
        if self.worker and self.worker.isRunning():
            if self.export_path:
                self.status_label.setText("Stopping and finalizing export…")
            self.worker.stop()
            if not self.worker.wait(15000):
                self.status_label.setText("Still finalizing export…")
                return
        if not self.export_path:
            self.status_label.setText("Stopped")

    def _export(self) -> None:
        videos_directory = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.MoviesLocation)
        if not videos_directory:
            videos_directory = str(Path.home() / "Videos")
        suggested_path = str(Path(videos_directory) / "Drone Vision - annotated.mp4")
        path, _ = QFileDialog.getSaveFileName(self, "Export annotated video", suggested_path, "MP4 video (*.mp4)")
        if path:
            if not Path(path).suffix:
                path = f"{path}.mp4"
            self.export_path = path
            if self.worker and self.worker.isRunning():
                self.worker.set_export_path(path)
            else:
                self.status_label.setText(f"Will export to {Path(path).name} when tracking starts.")

    def _classes_changed(self) -> None:
        names = [name for name, check in self.class_checks.items() if check.isChecked()]
        if self.worker:
            self.worker.set_classes(names)

    def _trajectory_changed(self) -> None:
        # This is deliberately a display-only switch. Track history remains
        # intact for selection and velocity calculations; only drawing changes.
        enabled = self.show_trajectory.isChecked()
        self.config["visualization"]["show_trajectory"] = enabled
        if self.worker and self.worker.pipeline:
            self.worker.pipeline.config["visualization"]["show_trajectory"] = enabled

    def _select_target(self, x: float, y: float) -> None:
        if self.worker and self.worker.isRunning():
            self.worker.select_target(x, y, (self.video.width(), self.video.height()))

    def _render(self, image: QImage, telemetry: dict, performance: object) -> None:
        self.video.setPixmap(QPixmap.fromImage(image).scaled(self.video.size(), Qt.AspectRatioMode.IgnoreAspectRatio,
                                                             Qt.TransformationMode.FastTransformation))
        self.telemetry_label.setText("\n".join((
            f"state: {telemetry['state']}", f"target_id: {telemetry['track_id']}",
            f"class: {telemetry['class_name']}", f"confidence: {telemetry['confidence']}",
            f"target_center_x/y: {telemetry['center_x']}, {telemetry['center_y']}",
            f"frame_center_x/y: {telemetry['frame_center_x']}, {telemetry['frame_center_y']}",
            f"error_x/y: {telemetry['error_x']}, {telemetry['error_y']}",
            f"velocity_x/y: {telemetry['velocity_x']:.1f}, {telemetry['velocity_y']:.1f}",
            f"visible: {telemetry['visible']}", f"timestamp: {telemetry['timestamp']}",
        )))
        self.performance_label.setText(
            f"FPS: {performance.fps:.1f}\nYOLO inference: {performance.inference_ms:.1f} ms\n"
            f"BoT-SORT + processing: {performance.tracking_ms:.2f} ms\nTotal frame: {performance.frame_ms:.1f} ms"
        )

    def _status(self, message: str) -> None:
        self.status_label.setText(message)
        if "Running on" in message:
            self.device_label.setText(f"Device: {message.removeprefix('Running on ')}")

    def _progress(self, value: int, message: str) -> None:
        self.loading_bar.setRange(0, 100)
        self.loading_bar.setValue(value)
        self.loading_bar.setFormat(message)

    def _failed(self, details: str) -> None:
        self.status_label.setText("Failed")
        QMessageBox.critical(self, "Tracking error", details)

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self._stop()
        event.accept()


def run_app(config: dict) -> int:
    application = QApplication.instance() or QApplication([])
    application.setApplicationName("Drone Vision")
    application.setWindowIcon(QIcon(str(resource_path("assets/drone_vision.ico"))))
    window = MainWindow(config)
    window.show()
    return application.exec()
