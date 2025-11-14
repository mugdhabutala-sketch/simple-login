# tests/conftest.py
import subprocess
import sys
import time
import requests
import pytest
import os

BASE_URL = "http://127.0.0.1:5000"

def wait_for_server(url, timeout=8):
    """Wait for Flask server to start"""
    start = time.time()
    while time.time() - start < timeout:
        try:
            requests.get(url, timeout=1)
            return True
        except Exception:
            time.sleep(0.3)
    return False


@pytest.fixture(scope="session", autouse=True)
def flask_server():
    """Start Flask app once for all tests"""
    cmd = [sys.executable, "app.py"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=os.environ.copy())

    if not wait_for_server(BASE_URL):
        proc.terminate()
        raise RuntimeError("❌ Flask server did not start. Check app.py logs.")

    print("✅ Flask app started for tests.")
    yield  # <-- runs the tests here
    proc.terminate()
    try:
        proc.wait(timeout=3)
    except Exception:
        proc.kill()
    print("🛑 Flask app stopped after tests.")
