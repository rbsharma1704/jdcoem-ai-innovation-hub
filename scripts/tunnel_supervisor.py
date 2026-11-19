"""
Tunnel Supervisor & URL Tracker
Keeps the localhost.run tunnel running persistently, detects rotation,
and writes the active public URL to ACTIVE_PUBLIC_URL.txt and the terminal.
"""
import subprocess
import re
import time
import os

URL_FILE = "ACTIVE_PUBLIC_URL.txt"

def run_supervisor():
    print("[Supervisor] Starting persistent tunnel daemon...")
    while True:
        try:
            cmd = ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ServerAliveInterval=20", "-R", "80:localhost:8000", "nokey@localhost.run"]
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)

            current_url = None
            for line in proc.stdout:
                # Look for e.g. "https://xxxx.app.lhr.life"
                match = re.search(r"https://[a-zA-Z0-9-]+\.app\.lhr\.life", line)
                if match:
                    found_url = match.group(0)
                    if found_url != current_url:
                        current_url = found_url
                        print(f"\n[Tunnel Active] New Public URL: {current_url}\n", flush=True)
                        with open(URL_FILE, "w") as f:
                            f.write(current_url + "\n")

            proc.wait()
            print("[Supervisor] Tunnel connection closed. Reconnecting in 3 seconds...", flush=True)
            time.sleep(3)
        except Exception as e:
            print(f"[Supervisor Error] {e}. Retrying in 5 seconds...", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    run_supervisor()
