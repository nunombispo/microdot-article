# microdot-article

Small **MicroPython + Microdot** web dashboard that exposes INA219 power metrics over HTTP.

## What it does

- Serves a simple HTML dashboard at `/`
- Exposes JSON metrics at `/api/metrics`:
  - `voltage_v`
  - `current_ma`
  - `power_mw`
  - `ts_ms` (added by the web layer)

## Hardware / firmware assumptions

- Target board: **ESP32-C3** running **MicroPython**
- Sensor: **INA219** I2C current/voltage monitor (commonly at address `0x40`)

## Wiring / pins

Update the I2C pins in `sensor.py` to match your board wiring:

- `scl=Pin(9)`
- `sda=Pin(8)`

If your INA219 uses a different address, update the `address` passed to `INA219(...)` in `sensor.py`.

## Configure Wi‑Fi

Edit `main.py` and set:

- `WIFI_SSID`
- `WIFI_PASSWORD`

## Install Microdot on the device

This project expects Microdot to be importable as `microdot` on the device.

One common approach is installing it with `mip` (if your firmware includes it), or copying the Microdot module files onto the board.

## Run

Copy the files to your board (example using `mpremote`):

```bash
mpremote connect auto fs cp main.py :main.py
mpremote connect auto fs cp web.py :web.py
mpremote connect auto fs cp sensor.py :sensor.py
mpremote connect auto fs cp ina219.py :ina219.py
```

Then reset / run:

```bash
mpremote connect auto reset
```

On boot, `main.py` connects to Wi‑Fi and starts the server on port **80**. It prints the device IP; open:

- `http://<device-ip>/`

## Files

- `main.py`: connects Wi‑Fi and starts the Microdot server
- `web.py`: routes for `/` and `/api/metrics`
- `sensor.py`: INA219 initialization + `read_metrics()`
- `ina219.py`: minimal INA219 driver

