import subprocess
import signal
import sys
import time
import os

processes = []

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def start_servers():
    print("\n🚀 Starting Django + FastAPI...\n")

    # ---------------- Django ----------------
    django_process = subprocess.Popen(
        [sys.executable, "manage.py", "runserver", "8000"],
        cwd=BASE_DIR
    )
    processes.append(django_process)

    # ---------------- FastAPI ----------------
    fastapi_process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "recommender_service.main:app",  # ✅ YOUR REAL MODULE PATH
            "--reload",
            "--port",
            "8001"
        ],
        cwd=BASE_DIR,
        env={**os.environ, "PYTHONPATH": BASE_DIR}
    )
    processes.append(fastapi_process)

    print("Servers Started Successfully:")
    print("Django  : http://127.0.0.1:8000")
    print("FastAPI : http://127.0.0.1:8001")
    print("Docs    : http://127.0.0.1:8001/docs\n")

    try:
        while True:
            time.sleep(1)

            for p in processes:
                if p.poll() is not None:
                    print("\n❌ A server crashed. Stopping all...")
                    shutdown_servers(None, None)

    except KeyboardInterrupt:
        shutdown_servers(None, None)


def shutdown_servers(signum, frame):
    print("\n🛑 Stopping servers...")

    for p in processes:
        try:
            p.terminate()
        except:
            pass

    # force kill if needed
    time.sleep(2)

    for p in processes:
        try:
            if p.poll() is None:
                p.kill()
        except:
            pass

    print("✅ All servers stopped cleanly.")
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown_servers)
signal.signal(signal.SIGTERM, shutdown_servers)


if __name__ == "__main__":
    start_servers()