try:
    from machine import I2C, Pin
except ImportError:
    I2C = None
    Pin = None

from ina219 import INA219


_ina = None


def _get_ina219() -> INA219:
    global _ina
    if _ina is not None:
        return _ina

    if I2C is None:
        raise RuntimeError("This module is intended for MicroPython on ESP32-C3")

    # NOTE: Update pins to match your ESP32-C3 board wiring.
    i2c = I2C(0, scl=Pin(9), sda=Pin(8), freq=400_000)

    # INA219 default I2C address is usually 0x40.
    _ina = INA219(i2c=i2c, address=0x40)
    _ina.configure_32v_2a()
    return _ina


def read_metrics() -> dict:
    ina = _get_ina219()

    voltage_v = ina.bus_voltage_v()
    current_ma = ina.current_ma()
    power_mw = voltage_v * current_ma

    return {
        "voltage_v": voltage_v,
        "current_ma": current_ma,
        "power_mw": power_mw,
    }

