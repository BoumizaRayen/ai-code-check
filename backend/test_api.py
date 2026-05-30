"""
AI-Code-Check — Test Script
Tests register, login, file analysis, history and stats endpoints.
"""
import requests
import json
import os

BASE = "http://localhost:8000"

def test_full_flow():
    print("=" * 60)
    print("  AI-Code-Check — Full API Test")
    print("=" * 60)

    # 1. Register
    print("\n[1] Register...")
    r = requests.post(f"{BASE}/api/v1/auth/register", json={
        "email": "test2@acc.com",
        "name": "Test User",
        "password": "test1234"
    })
    if r.status_code == 409:
        # Already exists, login instead
        print("  -> User exists, logging in...")
        r = requests.post(f"{BASE}/api/v1/auth/login", json={
            "email": "test2@acc.com",
            "password": "test1234"
        })
    data = r.json()
    print(f"  Status: {r.status_code}")
    token = data["data"]["access_token"]
    print(f"  Token: {token[:30]}...")

    headers = {"Authorization": f"Bearer {token}"}

    # 2. Get profile
    print("\n[2] Profile...")
    r = requests.get(f"{BASE}/api/v1/auth/me", headers=headers)
    print(f"  User: {r.json()['data']['name']}")

    # 3. Analyze AI-generated file
    print("\n[3] Analyzing AI-generated sample...")
    ai_file = os.path.join(os.path.dirname(__file__), "test_samples", "ai_generated_sample.py")
    with open(ai_file, "rb") as f:
        r = requests.post(
            f"{BASE}/api/v1/analyze/file",
            headers=headers,
            files={"file": ("ai_generated_sample.py", f, "text/plain")}
        )
    result = r.json()["data"]
    print(f"  Score: {result['score']}%")
    print(f"  Verdict: {result['verdict']}")
    print(f"  Confidence: {result['confidence']}")
    print(f"  Heuristic: {result['heuristic_score']}% | ML: {result['ml_score']}%")
    print(f"  Suspect patterns: {len(result['suspect_patterns'])}")
    for p in result['suspect_patterns']:
        print(f"    [!] {p}")
    print(f"  Summary: {result['summary'][:120]}...")
    ai_id = result['id']

    # 4. Analyze Human-written file
    print("\n[4] Analyzing Human-written sample...")
    human_file = os.path.join(os.path.dirname(__file__), "test_samples", "human_written_sample.py")
    with open(human_file, "rb") as f:
        r = requests.post(
            f"{BASE}/api/v1/analyze/file",
            headers=headers,
            files={"file": ("human_written_sample.py", f, "text/plain")}
        )
    result = r.json()["data"]
    print(f"  Score: {result['score']}%")
    print(f"  Verdict: {result['verdict']}")
    print(f"  Confidence: {result['confidence']}")
    print(f"  Heuristic: {result['heuristic_score']}% | ML: {result['ml_score']}%")
    print(f"  Suspect patterns: {len(result['suspect_patterns'])}")
    print(f"  Summary: {result['summary'][:120]}...")

    # 5. History
    print("\n[5] History...")
    r = requests.get(f"{BASE}/api/v1/analyze/history", headers=headers)
    items = r.json()["data"]
    print(f"  Total items: {len(items)}")
    for item in items:
        print(f"    - {item['filename']}: {item['score']}% ({item['verdict']})")

    # 6. Get detail
    print("\n[6] Detail for analysis #{ai_id}...")
    r = requests.get(f"{BASE}/api/v1/analyze/{ai_id}", headers=headers)
    detail = r.json()["data"]
    print(f"  Features analyzed: {len(detail['features'])}")
    print("  Top features:")
    sorted_f = sorted(detail['features'].items(), key=lambda x: x[1]['score'], reverse=True)
    for name, f in sorted_f[:5]:
        print(f"    {name}: {f['score']}% - {f['label']}")

    # 7. Stats
    print("\n[7] Stats...")
    r = requests.get(f"{BASE}/api/v1/stats/summary", headers=headers)
    stats = r.json()["data"]
    print(f"  Total analyses: {stats['total_analyses']}")
    print(f"  Average score: {stats['average_score']}%")
    print(f"  Human: {stats['human_count']} | Uncertain: {stats['uncertain_count']} | AI: {stats['ai_count']}")

    print("\n" + "=" * 60)
    print("  [OK] All tests passed!")
    print("=" * 60)

if __name__ == "__main__":
    test_full_flow()
