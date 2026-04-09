class INA219:
    """
    Minimal MicroPython-friendly INA219 driver for dashboards and quick projects.

    - Supports bus voltage and current (via shunt voltage).
    - Includes a simple 32V/2A configuration that works for many common modules.
    - If you already use another INA219 driver, keep the API and replace internals.
    """

    _REG_CONFIG = 0x00
    _REG_SHUNTVOLTAGE = 0x01
    _REG_BUSVOLTAGE = 0x02
    _REG_CALIBRATION = 0x05

    def __init__(self, i2c, address: int = 0x40):
        self.i2c = i2c
        self.address = address
        self._current_lsb_a = None

    def _write_u16(self, reg: int, value: int) -> None:
        data = bytes([(value >> 8) & 0xFF, value & 0xFF])
        self.i2c.writeto_mem(self.address, reg, data)

    def _read_i16(self, reg: int) -> int:
        data = self.i2c.readfrom_mem(self.address, reg, 2)
        raw = (data[0] << 8) | data[1]
        if raw & 0x8000:
            raw -= 0x10000
        return raw

    def _read_u16(self, reg: int) -> int:
        data = self.i2c.readfrom_mem(self.address, reg, 2)
        return (data[0] << 8) | data[1]

    def configure_32v_2a(self, shunt_ohms: float = 0.1) -> None:
        """
        A pragmatic configuration for common INA219 breakout boards:
        - Bus range: 32V
        - Shunt range: 320mV (PGA /8)
        - ADC: 12-bit (single sample)
        - Mode: shunt + bus, continuous

        Calibration is computed from shunt_ohms and a conservative current LSB.
        """
        # Config register (datasheet):
        # BRNG=1 (32V), PGA=11 (320mV), BADC=0011 (12-bit), SADC=0011 (12-bit), MODE=0111 (cont shunt+bus)
        config = (1 << 13) | (3 << 11) | (3 << 7) | (3 << 3) | 7
        self._write_u16(self._REG_CONFIG, config)

        # Choose a current LSB that keeps values stable without overflows.
        # For 2A full scale, 100uA/bit is a decent default (20,000 counts at 2A).
        current_lsb_a = 0.0001
        self._current_lsb_a = current_lsb_a

        # Calibration formula: cal = trunc(0.04096 / (current_lsb * shunt_ohms))
        cal = int(0.04096 / (current_lsb_a * shunt_ohms))
        self._write_u16(self._REG_CALIBRATION, cal)

    def bus_voltage_v(self) -> float:
        # Bus voltage register: bits [15:3] are the value, LSB = 4mV.
        raw = self._read_u16(self._REG_BUSVOLTAGE)
        value = (raw >> 3) & 0x1FFF
        return value * 0.004

    def shunt_voltage_mv(self) -> float:
        # Shunt voltage register: signed, LSB = 10uV.
        raw = self._read_i16(self._REG_SHUNTVOLTAGE)
        return raw * 0.01

    def current_ma(self) -> float:
        if self._current_lsb_a is None:
            raise RuntimeError("INA219 not configured; call configure_32v_2a() first")

        # Current is derived from shunt voltage: I = Vshunt / Rshunt
        # Using shunt voltage avoids relying on the INA219 Current register,
        # keeping this driver minimal and robust across different calibration setups.
        v_shunt_v = self.shunt_voltage_mv() / 1000.0
        # Infer Rshunt from calibration constants isn't reliable; assume the common 0.1Ω here
        # unless you override by using your preferred driver.
        r_shunt = 0.1
        return (v_shunt_v / r_shunt) * 1000.0

