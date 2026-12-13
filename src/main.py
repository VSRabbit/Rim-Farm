import threading
import time
import json
from pathlib import Path
from datetime import datetime
from motor_control import MotorController, pull_pins_low
from camera_module import CameraModule
from email_module import EmailNotifier
from logger_utils import setup_logger

# Safety first: drive the pump pins LOW before anything that can fail
# (logger setup, config loading, module init). If startup crashes in a
# loop, the pumps must never be left powered on from a previous run.
pull_pins_low()

logger = setup_logger("main", "main")

# Set when the application is stopping; worker threads check it so they
# can finish their current iteration before shared resources (GPIO, mail
# connections) are torn down.
stop_event = threading.Event()

# The Raspberry Pi has no RTC: right after boot the system clock can be
# far off (factory default, e.g. year 1970) until NTP syncs. Don't let
# the schedule act on an implausible clock — pumps stay off and no
# capture happens until the year reaches MIN_PLAUSIBLE_YEAR.
MIN_PLAUSIBLE_YEAR = 2025


def clock_is_plausible():
    try:
        return datetime.now().year >= MIN_PLAUSIBLE_YEAR
    except Exception:
        return False

# Resolve the config file relative to the project root so the program
# can be started from any working directory.
CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "config.json"

def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Config file not found: {CONFIG_PATH}. "
            "Copy config/config_example.json to config/config.json first."
        )
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)

def run_motor_controller(motor):
    clock_warned = False
    while not stop_event.is_set():
        try:
            if not clock_is_plausible():
                # Keep the pumps safely off until the clock is sane.
                motor.force_off()
                if not clock_warned:
                    logger.warning("System clock is not plausible yet; pump control paused")
                    clock_warned = True
            else:
                clock_warned = False
                now = time.strftime("%H:%M")
                motor.check_and_control(now)
        except Exception:
            logger.exception("Motor controller iteration failed")
        stop_event.wait(30)

def run_camera_module(camera):
    clock_warned = False
    while not stop_event.is_set():
        try:
            if not clock_is_plausible():
                if not clock_warned:
                    logger.warning("System clock is not plausible yet; capture paused")
                    clock_warned = True
            else:
                clock_warned = False
                now = time.strftime("%H:%M")
                camera.check_and_capture(now)
        except Exception:
            logger.exception("Camera module iteration failed")
        stop_event.wait(30)

def run_email_module(email):
    while not stop_event.is_set():
        try:
            email.check_emails()
        except Exception:
            logger.exception("Email module iteration failed")
        stop_event.wait(60)

def main():
    try:
        config = load_config()
        logger.info("Configuration loaded successfully")
        
        # initialize modules
        motor = MotorController(config['motor'])
        camera = CameraModule(config['camera'])
        # Pass the camera save_path so the email module reads photos from
        # the same directory the camera writes to.
        cam_save_path = config.get('camera', {}).get('save_path', 'cam')
        email = EmailNotifier(config['email'], cam_path=cam_save_path)
        logger.info("All modules initialized")
        
        # launch threads
        motor_thread = threading.Thread(target=run_motor_controller, args=(motor,), daemon=True)
        camera_thread = threading.Thread(target=run_camera_module, args=(camera,), daemon=True)
        email_thread = threading.Thread(target=run_email_module, args=(email,), daemon=True)
        
        motor_thread.start()
        camera_thread.start()
        email_thread.start()
        logger.info("All threads started")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Stopping application...")

        # Signal the worker threads to stop and give them a moment to
        # finish their current iteration before tearing down shared
        # resources (GPIO, mail connections).
        stop_event.set()
        for t in (motor_thread, camera_thread, email_thread):
            t.join(timeout=10)

        motor.cleanup()
        email.close()
        logger.info("Application stopped")
            
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        raise

if __name__ == "__main__":
    main()
