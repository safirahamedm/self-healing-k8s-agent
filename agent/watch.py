import json, subprocess, sys, time, urllib.request

URL = "http://localhost:9093/api/v2/alerts"
NAMES = {"PodRestarting", "PodOutOfMemory", "ImagePullFailed"}
seen = set()

while True:
    try:
        with urllib.request.urlopen(URL, timeout=10) as response:
            alerts = json.load(response)
        active = {a["fingerprint"] for a in alerts
                  if a["labels"].get("alertname") in NAMES
                  and a["status"]["state"] == "active"}
        if active - seen:
            print("Alert received. Starting agent...")
            subprocess.run([sys.executable, "agent/fix.py"])
        seen = active
    except OSError as error:
        print("Cannot reach Alertmanager:", error)
    time.sleep(30)