from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

SCRIPT_URL = "https://script.google.com/macros/s/AKfycbwH9lOJCegSvsXq3veOJmDJ-jsGmtE_BupizWGxjyd3ggYAeeyS1PWLFd7OyaSCKSYU/exec"

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>FIFA WC 2026 — Predictions Agent</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
           background: #0f1923; color: #e8eaed; padding: 16px; min-height: 100vh; }
    .header { text-align: center; padding: 24px 0 20px; }
    .badge { display: inline-block; background: #1e6b3c; color: #4ade80;
             font-size: 11px; font-weight: 600; padding: 4px 12px;
             border-radius: 20px; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 12px; }
    h1 { font-size: 22px; font-weight: 700; color: #fff; }
    .sub { font-size: 13px; color: #8a9ab5; margin-top: 6px; }
    .card { background: #1a2535; border: 1px solid #2a3a50;
            border-radius: 14px; padding: 16px; margin-bottom: 14px; }
    .card-title { font-size: 11px; font-weight: 600; color: #5b7fa6;
                  text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 12px; }
    .field { margin-bottom: 12px; }
    .field:last-child { margin-bottom: 0; }
    .field label { display: block; font-size: 12px; color: #8a9ab5; margin-bottom: 5px; }
    .field input { width: 100%; background: #0f1923; border: 1px solid #2a3a50;
                   border-radius: 8px; padding: 10px 12px; font-size: 14px;
                   color: #e8eaed; outline: none; }
    .field input:focus { border-color: #3b82f6; }
    .run-btn { width: 100%; padding: 14px; background: linear-gradient(135deg, #1d4ed8, #2563eb);
               color: #fff; font-size: 15px; font-weight: 600; border: none;
               border-radius: 10px; cursor: pointer; margin-top: 4px; }
    .run-btn:disabled { opacity: 0.5; }
    .spinner { display: inline-block; width: 14px; height: 14px;
               border: 2px solid rgba(255,255,255,0.3); border-top-color: #fff;
               border-radius: 50%; animation: spin 0.7s linear infinite; vertical-align: -3px; margin-right: 6px; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .result-card { background: #0d2818; border: 1px solid #1e6b3c;
                   border-radius: 14px; padding: 16px; margin-bottom: 14px; display: none; }
    .result-card.visible { display: block; }
    .result-title { font-size: 11px; font-weight: 600; color: #4ade80;
                    text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 10px; }
    .result-row { display: flex; align-items: flex-start; gap: 8px; margin-bottom: 8px; }
    .result-label { font-size: 11px; background: #1a3a28; color: #4ade80;
                    padding: 3px 8px; border-radius: 6px; white-space: nowrap; margin-top: 1px; }
    .result-link { font-size: 13px; color: #60a5fa; word-break: break-all; line-height: 1.4; }
    .wa-btn { display: flex; align-items: center; justify-content: center; gap: 8px;
              width: 100%; padding: 12px; background: linear-gradient(135deg, #1a6b35, #25a244);
              color: #fff; font-size: 14px; font-weight: 600; border: none;
              border-radius: 10px; cursor: pointer; margin-top: 10px; text-decoration: none; }
    .log-box { background: #0a1520; border: 1px solid #1e2d40; border-radius: 8px;
               padding: 10px 12px; font-family: monospace; font-size: 11px;
               min-height: 70px; max-height: 160px; overflow-y: auto; }
    .log-line { margin: 3px 0; line-height: 1.6; }
    .success { color: #4ade80; } .error { color: #f87171; }
    .info { color: #60a5fa; } .muted { color: #3d5a78; }
  </style>
</head>
<body>
  <div class="header">
    <div class="badge">⚽ FIFA WC 2026</div>
    <h1>Predictions Agent</h1>
    <p class="sub">Trigger sheet creation from your phone</p>
  </div>

  <div class="card">
    <div class="card-title">Configuration</div>
    <div class="field">
      <label>Match No.</label>
      <input type="number" id="matchNumber" value="1" min="1" max="100"/>
    </div>
    <button class="run-btn" id="runBtn" onclick="triggerScript()">▶ Run Predictions</button>
  </div>

  <div class="result-card" id="resultCard">
    <div class="result-title">✅ Sheet Ready</div>

    <div class="result-row">
        <span class="result-label">Sheet</span>
        <a class="result-link" id="sheetLink" href="#" target="_blank">—</a>
    </div>

    <div class="result-row">
        <span class="result-label">PDF</span>
        <a class="result-link" id="pdfLink" href="#" target="_blank">—</a>
    </div>

    <a class="wa-btn" id="pdfBtn" href="#" target="_blank">
        📄 Open PDF
    </a>

    <a class="wa-btn" id="waBtn" href="#" target="_blank">
        💬 Share on WhatsApp
    </a>
  </div>

  <div class="card">
    <div class="card-title">Log</div>
    <div class="log-box" id="logBox">
      <div class="log-line muted">Ready. Enter match number and tap Run.</div>
    </div>
  </div>

  <script>
    function log(msg, type) {
      var box = document.getElementById('logBox');
      var line = document.createElement('div');
      line.className = 'log-line ' + (type || '');
      line.textContent = '[' + new Date().toLocaleTimeString() + '] ' + msg;
      box.appendChild(line);
      box.scrollTop = box.scrollHeight;
    }

    async function triggerScript() {
      var btn      = document.getElementById('runBtn');
      var matchNum = parseInt(document.getElementById('matchNumber').value);

      if (!matchNum) { log('Match number is required.', 'error'); return; }

      document.getElementById('logBox').innerHTML = '';
      btn.disabled = true;
      btn.innerHTML = '<span class="spinner"></span> Running...';
      log('Triggering Match ' + matchNum + '...', 'info');

      try {
        var res = await fetch('/trigger', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ matchNumber: matchNum })
        });

        var result = await res.json();

        if (result.status === 'success') {
          log('Sheet ready!', 'success');
          log(result.sheetUrl, 'success');

          var card = document.getElementById('resultCard');
          card.classList.add('visible');

          var link = document.getElementById('sheetLink');
          link.href = result.sheetUrl;
          link.textContent = result.sheetUrl;

          var pdfLink = document.getElementById('pdfLink');
          pdfLink.href = result.pdfUrl;
          pdfLink.textContent = result.pdfUrl;

          document.getElementById('pdfBtn').href = result.pdfUrl;

          var waMsg = encodeURIComponent(`
⚽ FIFA WC 2026 — Match ${matchNum} Predictions

📊 Google Sheet:
${result.sheetUrl}

📄 PDF:
${result.pdfUrl}

🏆 Good luck!
`);
          document.getElementById('waBtn').href = 'https://wa.me/?text=' + waMsg;

        } else {
          log('Error: ' + result.message, 'error');
        }

      } catch(err) {
        log('Request failed: ' + err.message, 'error');
      }

      btn.disabled = false;
      btn.innerHTML = '▶ Run Predictions';
    }
  </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/trigger', methods=['POST'])
def trigger():
    data = request.json

    try:
        response = requests.post(
            SCRIPT_URL,
            json={"matchNumber": data.get("matchNumber")},
            allow_redirects=True,
            timeout=300
        )

        result = response.json()
        return jsonify(result)

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })

if __name__ == '__main__':
    import socket
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    print("─────────────────────────────────────────")
    print("  ⚽ FIFA Predictions Agent is running!")
    print(f"  📱 Open on your phone: http://{local_ip}:5000")
    print("  💻 Open on this PC   : http://localhost:5000")
    print("─────────────────────────────────────────")
    app.run(host='0.0.0.0', port=5000, debug=False)