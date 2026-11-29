import subprocess, os
k = os.path.expanduser("~/.ssh/id_ed25519")
r = subprocess.run(["ssh-keygen", "-p", "-f", k, "-P", '""', "-N", ""],
                   capture_output=True, text=True, input="")
print("rc", r.returncode)
print("out", r.stdout.strip())
print("err", r.stderr.strip())
