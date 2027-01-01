"""wk.py <url> <width> <height> <out.png> [seconds]: one picture with Safari's engine (WebKitGTK), and the page's own errors."""
import base64, json, subprocess, sys, time, urllib.request
url, w, h, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
from urllib.parse import quote
narrow = w < 450
if narrow: url = f"http://127.0.0.1:8811/frame.html?w={w}&h={h}&u={quote(url, safe='')}"
wait = float(sys.argv[5]) if len(sys.argv) > 5 else 12
import socket
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
drv = subprocess.Popen(["xvfb-run", "-a", "-s", "-screen 0 1600x1200x24", "WebKitWebDriver", f"--port={port}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def call(m, p, b=None):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{p}", method=m, data=None if b is None else json.dumps(b).encode(),
                               headers={"Content-Type": "application/json"})
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return json.load(op.open(r, timeout=90))["value"]
sid = None
try:
    for _ in range(40):
        try: call("GET", "/status"); break
        except Exception: time.sleep(.25)
    o = {"binary": "/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser", "args": ["--automation"]}
    sid = call("POST", "/session", {"capabilities": {"alwaysMatch": {"webkitgtk:browserOptions": o}}})["sessionId"]
    call("POST", f"/session/{sid}/window/rect", {"width": w, "height": h, "x": 0, "y": 0})
    call("POST", f"/session/{sid}/url", {"url": url}); time.sleep(wait)
    size = call("POST", f"/session/{sid}/execute/sync", {"script": "return [innerWidth,innerHeight,document.documentElement.scrollWidth,navigator.userAgent]", "args": []})
    print(size); open(out, "wb").write(base64.b64decode(call("GET", f"/session/{sid}/screenshot")))
finally:
    if sid:
        try: call("DELETE", f"/session/{sid}")
        except Exception: pass
    drv.terminate()
