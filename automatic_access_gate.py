try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO

from automatic_access_gate_error import AutomaticAccessGateError
import math


class AutomaticAccessGate:
    PIR_OUT = 13
    SERVO_A_PIN = 12
    BUTTON_PIN = 16

    def __init__(self):
        GPIO.setmode(GPIO.BOARD)

        GPIO.setup(self.PIR_OUT, GPIO.IN)

        GPIO.setup(self.SERVO_A_PIN, GPIO.OUT)
        self.pwm = GPIO.PWM(self.SERVO_A_PIN, 50)
        self.pwm.start(5.0)

        GPIO.setup(
            self.BUTTON_PIN,
            GPIO.IN,
            pull_up_down=GPIO.PUD_DOWN
        )

        self.gate_angle = 0.0
        self.gate_open = False

    def is_person_detected(self) -> bool:
        value = GPIO.input(self.PIR_OUT)

        if value not in (GPIO.HIGH, GPIO.LOW):
            raise AutomaticAccessGateError(
                "Invalid PIR sensor reading"
            )

        return value == GPIO.HIGH

    def set_gate_angle(self, angle: float) -> None:
        if (
            isinstance(angle, bool)
            or not isinstance(angle, (int, float))
            or not math.isfinite(angle)
            or angle < 0.0
            or angle > 180.0
        ):
            raise AutomaticAccessGateError(
                "Invalid gate angle"
            )

        duty_cycle = 5.0 + (float(angle) / 180.0) * 5.0

        self.pwm.ChangeDutyCycle(duty_cycle)

        self.gate_angle = float(angle)
        self.gate_open = angle > 0.0

    def update_gate(self) -> None:
        if self.is_person_detected():
            self.set_gate_angle(90.0)
        else:
            self.set_gate_angle(0.0)


    def close_gate_override(self):
        value = GPIO.input(self.BUTTON_PIN)
        print("BUTTON =", value)

        if value == GPIO.HIGH:
            print("BUTTON PRESSED")
            self.set_gate_angle(0.0)

    def cleanup(self) -> None:
        self.pwm.stop()
        GPIO.cleanup()