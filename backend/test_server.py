import sys, os, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

import uvicorn
from main import app

def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="error")

t = threading.Thread(target=run_server, daemon=True)
t.start()
time.sleep(3)

import urllib.request, json

# Test health
try:
    req = urllib.request.Request("http://127.0.0.1:8001/api/health")
    resp = urllib.request.urlopen(req)
    print(f"Health: {resp.read().decode()}")
except Exception as e:
    print(f"Health error: {e}")

# Test chat
try:
    data = json.dumps({"message": "hi"}).encode()
    req = urllib.request.Request("http://127.0.0.1:8001/api/chat", data=data, headers={"Content-Type": "application/json"})
    resp = urllib.request.urlopen(req)
    print(f"Chat: {resp.read().decode()}")
except urllib.error.HTTPError as e:
    body = e.read().decode()
    print(f"Chat HTTP {e.code}: {body}")
except Exception as e:
    print(f"Chat error: {e}")

time.sleep(1)
print("Done")
