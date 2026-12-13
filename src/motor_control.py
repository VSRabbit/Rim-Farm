import RPi.GPIO as GPIO
from datetime import datetime
from logger_utils import setup_logger

WATER_PIN = 20
AIR_PIN = 21


def pull_pins_low():
    """Best-effort safety: drive both pump pins LOW.

    Called at the very start of main (before config/logger/module setup
    can fail) so that a startup crash loop can never leave the pumps
    powered on from a previous run — warm restarts keep the previous
    GPIO output levels.
    """
    try:
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(WATER_PIN, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(AIR_PIN, GPIO.OUT, initial=GPIO.LOW)
        return True
    except Exception:
        return False


class MotorController:
    
    def __init__(self, config):
        self.logger = setup_logger("motor", "motor")
        GPIO.setmode(GPIO.BCM)
        self.working_hours = self._parse_working_hours(config.get('working_hours', []))
        # Drive the pins LOW at setup so a previous abnormal exit cannot
        # leave a pump stuck ON after restart.
        GPIO.setup(WATER_PIN, GPIO.OUT, initial=GPIO.LOW) # Water pump
        GPIO.setup(AIR_PIN, GPIO.OUT, initial=GPIO.LOW)   # Air pump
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
            if start > end:
                # Cross-midnight periods are supported, but a start after
                # the end is often a typo (e.g. 12:00-08:00 would run the
                # pump ~20h/day), so make the interpretation explicit.
                self.logger.warning(
                    f"Working period {period!r} has start after end; "
                    "interpreting it as crossing midnight"
                )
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
    
    def _write_levels(self, activate):
        """Write the expected level to both pump pins (idempotent)."""
        GPIO.output(WATER_PIN, GPIO.HIGH if activate else GPIO.LOW)
        GPIO.output(AIR_PIN, GPIO.HIGH if activate else GPIO.LOW)

    def control_motor(self, activate):
        self._write_levels(activate)
        self.current_state = activate
        self.logger.info(f"Motor {'activated' if activate else 'deactivated'}")

    def force_off(self):
        """Drive both pump pins LOW unconditionally, without state
        logging (used while the system clock is not yet plausible)."""
        try:
            self._write_levels(False)
        except Exception:
            self.logger.exception("force_off failed")

    def check_and_control(self, time_str):
        should_activate = self.is_working_time(time_str)
        try:
            # Write the expected level unconditionally on every cycle.
            # GPIO writes are idempotent, so this also re-syncs the pins
            # if they ever drift from the desired state (e.g. a partial
            # write failure or an unexpected pin reset), instead of
            # leaving the pump stuck until the next state change.
            self._write_levels(should_activate)
        except Exception:
            self.logger.exception("Failed to write GPIO levels; will retry next cycle")
            return
        if should_activate != self.current_state:
            self.current_state = should_activate
            self.logger.info(f"Motor {'activated' if should_activate else 'deactivated'}")
    
    def cleanup(self):
        GPIO.cleanup()
        self.logger.info("GPIO cleaned up")