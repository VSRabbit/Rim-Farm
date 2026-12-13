import os
import time
from datetime import datetime
import subprocess
from pathlib import Path
import json
import logging
from logger_utils import setup_logger

class CameraModule:
    # Photos (and leftover .part files) older than this are deleted so
    # long-running deployments don't fill the SD card. Mirrors the log
    # retention policy.
    PHOTO_RETENTION_DAYS = 30

    def __init__(self, config):
        self.logger = setup_logger("camera", "camera")
        
        try:
            # Load configuration
            self.capture_times = self._normalize_capture_times(
                config.get("capture_times", ["12:00", "18:00"])
            )
            self.save_path = Path(config.get("save_path", "cam"))
            self.rotation = config.get("rotation", 0)
            self.quality = config.get("quality", 90)
            self.resolution = config.get("resolution", "640x480")
            self.width, self.height = map(int, self.resolution.split('x'))
            #advanced settings
            self.awb = config.get("awb", "auto")
            self.metering = config.get("metering","centre")
            self.exposure = config.get("exposure", "normal")
            self.denoise = config.get("denoise", "auto")
            # De-duplication state: capture each configured minute at most
            # once per day and never run two captures at the same time.
            self._captured_today = set()
            self._capture_date = None
            self._capturing = False
            # Ensure save path exists and has write permissions
            self.save_path.mkdir(parents=True, exist_ok=True)
            # Remove old photos so the SD card doesn't fill up over time.
            self._cleanup_old_photos()

            # Verify if libcamera-jpeg is available
            self._check_camera()
            
        except Exception as e:
            self.logger.error(f"Failed to initialize camera module: {str(e)}")
            raise

    def _normalize_capture_times(self, raw_times):
        """Normalize capture times to zero-padded "HH:MM" so that they
        match time.strftime("%H:%M") exactly (e.g. "8:00" -> "08:00").
        Invalid entries are logged and skipped."""
        if not isinstance(raw_times, list):
            raise ValueError("capture_times must be a list of HH:MM strings")
        normalized = set()
        for t in raw_times:
            try:
                normalized.add(datetime.strptime(str(t), "%H:%M").strftime("%H:%M"))
            except (TypeError, ValueError) as e:
                self.logger.error(f"Skipping invalid capture time {t!r}: {e}")
        if not normalized:
            raise ValueError("No valid capture_times configured")
        return sorted(normalized)

    def _cleanup_old_photos(self, retention_days=None):
        """Delete photos (and leftover .part files) older than
        retention_days. Best-effort: never raises."""
        if retention_days is None:
            retention_days = self.PHOTO_RETENTION_DAYS
        try:
            cutoff = time.time() - retention_days * 86400
            stale = list(self.save_path.glob("*.jpg")) + list(self.save_path.glob("*.part"))
            for f in stale:
                try:
                    if f.stat().st_mtime < cutoff:
                        f.unlink()
                        self.logger.info(f"Removed old photo: {f.name}")
                except OSError:
                    pass
        except Exception:
            self.logger.warning("Old photo cleanup failed", exc_info=True)

    def _check_camera(self):
        """Check if camera is available"""
        try:
            result = subprocess.run(
                ["libcamera-jpeg", "--help"],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise RuntimeError("libcamera-jpeg is not available")
        except Exception as e:
            self.logger.error(f"Camera check failed: {str(e)}")
            raise RuntimeError("Camera system is not available") from e

    def take_photo(self):
        timestamp = datetime.now().strftime("%Y-%m-%d-%H%M")
        filename = f"{timestamp}.jpg"
        filepath = self.save_path / filename
        # Capture into a temporary file first, then rename atomically, so
        # readers (e.g. the email module) never observe a half-written JPG.
        tmp_filepath = self.save_path / (filename + ".part")

        self.logger.info(f"Starting photo capture, saving to: {filepath}")

        command = [
            "libcamera-jpeg",
            "-o", str(tmp_filepath),
            "--quality", str(self.quality),
            "--rotation", str(self.rotation),
            "--width", str(self.width),
            "--height", str(self.height),
            "--nopreview",
            "--awb", str(self.awb),
            "--metering", str(self.metering),
            "--exposure", str(self.exposure),
            "--denoise", str(self.denoise)
        ]

        self.logger.info(f"Photo capture command: {' '.join(command)}")  # Add this line

        try:
            result = subprocess.run(
                command, 
                check=True, 
                capture_output=True,
                timeout=30  # Add timeout
            )
            # Atomic publish: readers only ever see the complete file.
            os.replace(tmp_filepath, filepath)
            self.logger.info("Photo captured successfully")
            return True
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Photo capture failed: {e.stderr.decode('utf-8')}")
            self._remove_tmp(tmp_filepath)
            return False
        except subprocess.TimeoutExpired:
            self.logger.error("Photo capture timed out")
            self._remove_tmp(tmp_filepath)
            return False
        except Exception as e:
            self.logger.error(f"Unknown error during photo capture: {str(e)}")
            self._remove_tmp(tmp_filepath)
            return False

    def _remove_tmp(self, tmp_filepath):
        """Remove a leftover temporary capture file, ignoring errors."""
        try:
            if tmp_filepath.exists():
                tmp_filepath.unlink()
        except OSError as e:
            self.logger.warning(f"Could not remove temp file {tmp_filepath}: {e}")

    def should_capture(self, current_time):
        try:
            return current_time in self.capture_times
        except Exception as e:
            self.logger.error(f"Error checking capture time: {str(e)}")
            return False

    def check_and_capture(self, current_time_str):
        try:
            if not self.should_capture(current_time_str):
                return

            today = datetime.now().date()
            if self._capture_date != today:
                self._capture_date = today
                self._captured_today.clear()
                # Daily housekeeping: drop photos past the retention age.
                self._cleanup_old_photos()

            if current_time_str in self._captured_today:
                return  # this minute was already captured
            if self._capturing:
                return  # a capture is still running

            self._capturing = True
            try:
                self.logger.info(f"[{current_time_str}] Starting capture")
                if self.take_photo():
                    self._captured_today.add(current_time_str)
                    self.logger.info(f"[{current_time_str}] Capture successful")
                else:
                    self.logger.error(f"[{current_time_str}] Capture failed")
            finally:
                self._capturing = False

        except Exception as e:
            self.logger.error(f"Error during capture process: {str(e)}")

if __name__ == "__main__":
    from time import sleep
    from datetime import datetime

    test_config = {
        "capture_times": [datetime.now().strftime("%H:%M")],  # use current time for testing
        "save_path": "test_cam",
        "rotation": 0,
        "quality": 100,
        "resolution": "2592x1944",
        # advanced settings
        "awb":"auto",
        "metering": "average",
        "exposure": "normal",
        "denoise": "auto"

    }
    
    camera = CameraModule(test_config)
    current_time = datetime.now().strftime("%H:%M")
    camera.check_and_capture(current_time)
