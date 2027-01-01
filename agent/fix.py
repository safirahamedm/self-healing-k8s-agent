import subprocess
from pathlib import Path
from collect import collect, kubectl
from diagnose import diagnose
from datetime import datetime

def git(*args):
    subprocess.run(["git", *args], check=True)

def raise_memory():
    git("pull", "--ff-only")
    file = Path("k8s/deployment.yaml")
    text = file.read_text()
    if 'memory: "256Mi"' not in text:
        print("Limit is not 256Mi. Nothing changed.")
        return
    file.write_text(text.replace('memory: "256Mi"', 'memory: "512Mi"'))
    git("commit", "-m", "Agent: raise memory to 512Mi", str(file))
    git("push")
    
def rollback_image():
    git("pull", "--ff-only")
    last = subprocess.run(["git", "log", "-1", "--format=%h %s", "--", "k8s/deployment.yaml"],
                          capture_output=True, text=True, check=True).stdout.strip()
    if input(f"Revert commit '{last}'? (y/n): ").lower() == "y":
        git("revert", "--no-edit", last.split()[0])
        git("push")

answer = diagnose(collect())
def log(text):
    with open("agent/agent.log", "a", encoding="utf-8") as file:
        file.write(f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}]\n{text}\n")

evidence = collect()
log("SAW:\n" + evidence)
answer = diagnose(evidence)
log("SUGGESTED:\n" + answer)
print(answer)
action = answer.strip().splitlines()[-1].strip(" *`")

allowed = ("ACTION: restart_pod", "ACTION: raise_memory", "ACTION: rollback_image")

if action not in allowed:
    log("RESULT: no action")
    print("No action taken.")
elif input(f"Approve {action}? (y/n): ").lower() != "y":
    log("RESULT: rejected by user")
    print("Nothing changed.")
else:
    log("APPROVED: " + action)
    if action == "ACTION: restart_pod":
        print(kubectl("delete", "pod", "-l", "app=healing-app"))
    elif action == "ACTION: raise_memory":
        raise_memory()
    else:
        rollback_image()
    log("RESULT: action step finished")