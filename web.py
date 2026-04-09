import time

from microdot import Microdot, Response

from sensor import read_metrics

app = Microdot()
Response.default_content_type = "text/html; charset=utf-8"


def _mono_ms() -> int:
    # MicroPython provides time.ticks_ms(); CPython doesn't.
    ticks_ms = getattr(time, "ticks_ms", None)
    if ticks_ms:
        return int(ticks_ms())
    return int(time.time() * 1000)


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
      body { font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 20px; }
      .grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; max-width: 520px; }
      .card { border: 1px solid rgba(127,127,127,.35); border-radius: 10px; padding: 12px; }
      .k { opacity: .75; font-size: 12px; letter-spacing: .02em; }
      .v { font-size: 28px; font-weight: 650; margin-top: 6px; }
      .status { margin: 12px 0 0; opacity: .8; font-size: 13px; }
      .bad { color: #b00020; }
    </style>
  </head>
  <body>
    <h1 style="margin:0 0 10px;">Charge dashboard</h1>
    <div class="grid">
      <div class="card"><div class="k">Voltage</div><div class="v" id="voltage">—</div></div>
      <div class="card"><div class="k">Current</div><div class="v" id="current">—</div></div>
      <div class="card"><div class="k">Power</div><div class="v" id="power">—</div></div>
      <div class="card"><div class="k">Updated</div><div class="v" id="updated">—</div></div>
    </div>
    <div class="status" id="status">Connecting…</div>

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


@app.route("/api/metrics")
def api_metrics(_request):
    try:
        metrics = read_metrics()
        metrics["ts_ms"] = _mono_ms()
        return metrics
    except Exception:
        return {"error": "sensor_unavailable"}, 503

