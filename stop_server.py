"""Run inside Unreal: stops the AI Director server (the program listening on port 8765)."""
import subprocess
out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True, creationflags=0x08000000).stdout
for line in out.splitlines():
    if ":8765 " in line and "LISTENING" in line:
        subprocess.run(["taskkill", "/F", "/PID", line.split()[-1]], capture_output=True, creationflags=0x08000000)
