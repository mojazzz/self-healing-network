import subprocess
import time
from datetime import datetime

TARGET = "10.0.0.2"  # h2
FAILURE_THRESHOLD = 3

misses = 0
state = "UNKNOWN"

while True:
    result = subprocess.run(
        ["ping", "-n", "-c", "1", "-W", "1", TARGET],
        stdout=subprocess.DEVNULL,
    )
    now = datetime.now().strftime("%H:%M:%S")

    if result.returncode == 0:
        misses = 0
        if state != "UP":
            event = "RECOVERED" if state == "DOWN" else "UP"
            print(f"[{now}] {event}: h1 -> h2", flush=True)
        state = "UP"

    elif result.returncode == 1:
        misses += 1
        if misses <= FAILURE_THRESHOLD:
            print(f"[{now}] Missed reply {misses}/{FAILURE_THRESHOLD}", flush=True)
        if misses == FAILURE_THRESHOLD:
            state = "DOWN"
            print(f"[{now}] DOWN: h1 -> h2", flush=True)

    else:
        print(f"[{now}] PING ERROR: check the error above", flush=True)
        break

    time.sleep(1)
