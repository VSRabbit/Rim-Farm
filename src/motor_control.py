import RPi.GPIO as GPIO
from datetime import datetime
from logger_utils import setup_logger

WATER_PIN = 20
AIR_PIN = 21

class MotorController:
    
    def __init__(self, config):
        self.logger = setup_logger("motor", "motor")
        GPIO.setmode(GPIO.BCM)
        self.working_hours = self._parse_working_hours(config.get('working_hours', []))
        GPIO.setup(WATER_PIN, GPIO.OUT) # Water pump
        GPIO.setup(AIR_PIN, GPIO.OUT)   # Air pump
        self.current_state = False
        
    def _parse_working_hours(self, periods):
        """Parse working periods once, skipping and logging invalid entries."""
        valid = []
        for period in periods:
            try:
                start = datetime.strptime(period["start"], "%H:%M").time()
                end = datetime.strptime(period["end"], "%H:%M").time()
            except (KeyError, TypeError, ValueError) as e:
                self.logger.error(f"Skipping invalid working period {period!r}: {e}")
                continue
            valid.append((start, end))
        return valid
    
    def is_working_time(self, time_str):
        now = datetime.strptime(time_str, "%H:%M").time()
        for start, end in self.working_hours:
            if start <= end:
                if start <= now <= end:
                    return True
            else:
                # Period crosses midnight, e.g. 23:30 - 00:40
                if now >= start or now <= end:
                    return True
        return False
    
    def control_motor(self, activate):
        GPIO.output(WATER_PIN, GPIO.HIGH if activate else GPIO.LOW)
        GPIO.output(AIR_PIN, GPIO.HIGH if activate else GPIO.LOW)
        self.current_state = activate
        self.logger.info(f"Motor {'activated' if activate else 'deactivated'}")
    
    def check_and_control(self, time_str):
        should_activate = self.is_working_time(time_str)
        if should_activate != self.current_state:
            self.control_motor(should_activate)
    
    def cleanup(self):
        GPIO.cleanup()
        self.logger.info("GPIO cleaned up")