from collect import collect, kubectl
from diagnose import diagnose

answer = diagnose(collect())
print(answer)

action = answer.strip().splitlines()[-1].strip(" *`")

if action != "ACTION: restart_pod":
    print("No action taken.")
elif input("Restart the pod? (y/n): ").lower() == "y":
    print(kubectl("delete", "pod", "-l", "app=healing-app"))
else:
    print("Nothing changed.")