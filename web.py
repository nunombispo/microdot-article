import time
from microdot import Microdot, Response
from sensor import read_metrics

#
# Create the Microdot app
app = Microdot()
# Set the default content type for responses
Response.default_content_type = "text/html; charset=utf-8"


# Get the current time in milliseconds
def _mono_ms() -> int:
    # MicroPython provides time.ticks_ms(); CPython doesn't.
    ticks_ms = getattr(time, "ticks_ms", None)
    if ticks_ms:
        return int(ticks_ms())
    return int(time.time() * 1000)


# Route for the root endpoint
@app.route("/")
def index(_request):
    return """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Charge Dashboard</title>
    <style>
      :root { color-scheme: light dark; }

      * { box-sizing: border-box; }
      html, body { height: 100%; }
      body {
        margin: 0;
        font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
        line-height: 1.35;
        display: grid;
        place-items: center;
        padding: 22px;
        background:
          radial-gradient(1200px 600px at 20% 0%, rgba(99, 102, 241, .20), transparent 60%),
          radial-gradient(900px 600px at 90% 20%, rgba(16, 185, 129, .18), transparent 55%),
          radial-gradient(900px 600px at 30% 100%, rgba(244, 63, 94, .10), transparent 55%),
          linear-gradient(180deg, rgba(127,127,127,.06), rgba(127,127,127,.02));
      }

      .shell {
        width: min(720px, 100%);
        border: 1px solid rgba(127,127,127,.22);
        border-radius: 18px;
        padding: 18px;
        background: rgba(255,255,255,.65);
        backdrop-filter: blur(10px);
        box-shadow: 0 18px 50px rgba(0,0,0,.12);
      }

      @media (prefers-color-scheme: dark) {
        .shell {
          background: rgba(20,20,20,.55);
          box-shadow: 0 18px 50px rgba(0,0,0,.35);
        }
      }

      .title { margin: 0; font-size: 20px; font-weight: 750; letter-spacing: .01em; }
      .sub { margin: 6px 0 0; opacity: .75; font-size: 13px; }

      .grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
        margin-top: 14px;
      }

      .card {
        border: 1px solid rgba(127,127,127,.22);
        border-radius: 14px;
        padding: 14px 14px 12px;
        background: rgba(127,127,127,.06);
      }

      .k { opacity: .75; font-size: 12px; letter-spacing: .04em; text-transform: uppercase; }
      .v { font-size: 30px; font-weight: 800; margin-top: 8px; letter-spacing: -.02em; }
      .status { margin: 14px 0 0; opacity: .85; font-size: 13px; }
      .bad { color: #b00020; }
    </style>
  </head>
  <body>
    <main class="shell" role="main">
      <h1 class="title">Charge dashboard</h1>
      <div class="sub">Live readings from the INA219 sensor</div>

      <div class="grid">
        <div class="card"><div class="k">Voltage</div><div class="v" id="voltage">—</div></div>
        <div class="card"><div class="k">Current</div><div class="v" id="current">—</div></div>
        <div class="card"><div class="k">Power</div><div class="v" id="power">—</div></div>
        <div class="card"><div class="k">Updated</div><div class="v" id="updated">—</div></div>
      </div>
      <div class="status" id="status">Connecting…</div>
    </main>

    <script>
      const elV = document.getElementById('voltage');
      const elC = document.getElementById('current');
      const elP = document.getElementById('power');
      const elU = document.getElementById('updated');
      const elS = document.getElementById('status');

      let lastOk = 0;
      function fmt(n, unit) { return (Number.isFinite(n) ? n.toFixed(2) : '—') + ' ' + unit; }

      async function tick() {
        try {
          const r = await fetch('/api/metrics', { cache: 'no-store' });
          if (!r.ok) throw new Error('HTTP ' + r.status);
          const m = await r.json();

          elV.textContent = fmt(m.voltage_v, 'V');
          elC.textContent = fmt(m.current_ma, 'mA');
          elP.textContent = fmt(m.power_mw, 'mW');

          const now = Date.now();
          lastOk = now;
          elU.textContent = new Date(now).toLocaleTimeString();
          elS.textContent = 'Connected';
          elS.classList.remove('bad');
        } catch (e) {
          const now = Date.now();
          if (now - lastOk > 5000) {
            elS.textContent = 'Disconnected (stale data)';
            elS.classList.add('bad');
          } else {
            elS.textContent = 'Connecting…';
            elS.classList.remove('bad');
          }
        }
      }

      tick();
      setInterval(tick, 1000);
    </script>
  </body>
</html>
"""


# Route for the metrics endpoint
@app.route("/api/metrics")
def api_metrics(_request):
    try:
        metrics = read_metrics()
        metrics["ts_ms"] = _mono_ms()
        return metrics
    except Exception:
        return {"error": "sensor_unavailable"}, 503

