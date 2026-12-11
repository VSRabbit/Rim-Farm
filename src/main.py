import threading
import time
import json
from pathlib import Path
from motor_control import MotorController
from camera_module import CameraModule
from email_module import EmailNotifier
from logger_utils import setup_logger

logger = setup_logger("main", "main")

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
    while True:
        try:
            now = time.strftime("%H:%M")
            motor.check_and_control(now)
        except Exception:
            logger.exception("Motor controller iteration failed")
        time.sleep(30)

def run_camera_module(camera):
    while True:
        try:
            now = time.strftime("%H:%M")
            camera.check_and_capture(now)
        except Exception:
            logger.exception("Camera module iteration failed")
        time.sleep(30)

def run_email_module(email):
    while True:
        try:
            email.check_emails()
        except Exception:
            logger.exception("Email module iteration failed")
        time.sleep(60)

def main():
    try:
        config = load_config()
        logger.info("Configuration loaded successfully")
        
        # initialize modules
        motor = MotorController(config['motor'])
        camera = CameraModule(config['camera'])
        email = EmailNotifier(config['email'])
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
            motor.cleanup()
            email.close()
            logger.info("Application stopped")
            
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        raise

if __name__ == "__main__":
    main()
