import subprocess
import time
from datetime import datetime

TARGET = "10.0.0.2"  # h2

for attempt in range(1, 6):
    result = subprocess.run(
        ["ping", "-n", "-c", "1", "-W", "1", TARGET],
        stdout=subprocess.DEVNULL,
    )

    if result.returncode == 0:
        status = "REPLY"
    elif result.returncode == 1:
        status = "NO REPLY"
    else:
        status = "PING ERROR"

    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {attempt}/5  h1 -> {TARGET}  {status}", flush=True)

    if attempt < 5:
        time.sleep(1)
