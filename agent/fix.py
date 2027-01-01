import subprocess
from pathlib import Path
from collect import collect, kubectl
from diagnose import diagnose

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
print(answer)
action = answer.strip().splitlines()[-1].strip(" *`")

if action not in ("ACTION: restart_pod", "ACTION: raise_memory", "ACTION: rollback_image"):
    print("No action taken.")
elif input(f"Approve {action}? (y/n): ").lower() != "y":
    print("Nothing changed.")
elif action == "ACTION: restart_pod":
    print(kubectl("delete", "pod", "-l", "app=healing-app"))
elif action == "ACTION: rollback_image":
    rollback_image()
else:
    raise_memory()