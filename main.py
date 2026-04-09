import time
import network
from web import app

# Read the .env file
def _read_dotenv(path: str = ".env") -> dict:
    env = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip()
                if (len(v) >= 2) and ((v[0] == v[-1]) and (v[0] in ("'", '"'))):
                    v = v[1:-1]
                env[k] = v
    except OSError:
        # No .env present (or can't read). Caller decides what to do.
        return {}
    return env


# Get the Wi-Fi credentials from the .env file
_ENV = _read_dotenv()
WIFI_SSID = _ENV.get("WIFI_SSID", "")
WIFI_PASSWORD = _ENV.get("WIFI_PASSWORD", "")


# Connect to the Wi-Fi network
def connect_wifi(ssid: str, password: str, timeout_s: int = 20) -> str:
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        wlan.connect(ssid, password)
        start = time.time()
        while not wlan.isconnected():
            if time.time() - start > timeout_s:
                raise RuntimeError("Wi-Fi connect timeout")
            time.sleep(0.25)

    ip = wlan.ifconfig()[0]
    return ip


# Main function
def main() -> None:
    if not WIFI_SSID or not WIFI_PASSWORD:
        raise RuntimeError("Missing WIFI_SSID/WIFI_PASSWORD in .env")
    ip = connect_wifi(WIFI_SSID, WIFI_PASSWORD)
    print("Wi-Fi connected, IP:", ip)
    print("Open http://%s/ in a browser" % ip)

    # Start the Microdot server
    app.run(port=80, debug=False)

# Run the main function
main()
