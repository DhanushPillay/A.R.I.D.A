import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

print("Testing /api/health...")
r = client.get("/api/health")
print(f"  Status: {r.status_code}, Body: {r.json()}")

print("\nTesting /api/chat with 'hi'...")
r = client.post("/api/chat", json={"message": "hi"})
print(f"  Status: {r.status_code}")
if r.status_code == 200:
    print(f"  Body: {r.json()}")
else:
    print(f"  Error: {r.text}")
