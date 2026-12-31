import subprocess

def kubectl(*args):
    result = subprocess.run(["kubectl", *args], capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    return result.stdout or result.stderr

def collect():
    app = ["-l", "app=healing-app"]
    return "\n".join([
        "=== PODS ===", kubectl("get", "pods", *app),
        "=== DESCRIBE ===", kubectl("describe", "pods", *app),
        "=== LOGS BEFORE LAST RESTART ===",
        kubectl("logs", *app, "--previous", "--tail=30"),
    ])

if __name__ == "__main__":
    print(collect())