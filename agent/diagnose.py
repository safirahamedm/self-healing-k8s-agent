import json, os, urllib.request, urllib.error
from collect import collect

MODEL = "gemini-3.5-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

def diagnose(evidence):
    prompt = ("You are a Kubernetes troubleshooter. In simple English, give: "
              "1) the problem, 2) the proof from the report, 3) one suggested fix. "
              "If unsure, say so. End with exactly one line: "
              "ACTION: restart_pod, ACTION: raise_memory, ACTION: rollback_image or ACTION: none. "
              "Choose raise_memory only for OOMKilled.\n\nREPORT:\n" + evidence)
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    request = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json",
        "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(request, timeout=60) as response:
        reply = json.load(response)
    parts = reply["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts)

if __name__ == "__main__":
    try:
        print(diagnose(collect()))
    except urllib.error.HTTPError as error:
        print(error.code, error.read().decode())