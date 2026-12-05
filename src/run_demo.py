"""
Runnable End-to-End Demo for Autonomous Enterprise Triage Service
-----------------------------------------------------------------
Processes sample unstructured tickets through the FastAPI triage pipeline
and prints structured JSON outputs, routing decisions, and latency metrics.

Run command:
  python src/run_demo.py
"""

import json
from pathlib import Path

from fastapi.testclient import TestClient
from src.main import app


def main():
    data_path = Path(__file__).parent.parent / "data" / "sample_tickets.json"
    with open(data_path, "r", encoding="utf-8") as f:
        tickets = json.load(f)

    client = TestClient(app)

    print("\n" + "=" * 76)
    print("AUTONOMOUS ENTERPRISE TRIAGE & WORKFLOW AUTOMATION SERVICE (DAY 2)")
    print("=" * 76)

    for ticket in tickets:
        response = client.post("/api/v1/triage", json=ticket)
        result = response.json()

        payload = result.get("payload") or {}
        dept = payload.get("department", "N/A")
        conf = payload.get("confidence_score", 0.0)
        codes = payload.get("extracted_codes", [])

        print(f"\n[{result['ticket_id']}] {ticket['subject']}")
        print(f"  Routing Decision : {result['routing_status']} (Confidence: {conf:.2f})")
        print(f"  Target Dept      : {dept} | Extracted IDs: {codes}")
        print(f"  Latency          : {result['latency_ms']} ms")
        print(f"  Audit Note       : {result['audit_note']}")

    metrics = client.get("/api/v1/metrics").json()
    print("\n" + "-" * 76)
    print(
        f"SERVICE SUMMARY: Processed {metrics['total_processed']} tickets | "
        f"Auto-Resolved: {metrics['auto_executed_count']} ({metrics['automation_rate_percent']}%) | "
        f"HITL Queue: {metrics['human_review_count']}"
    )
    print("-" * 76)


if __name__ == "__main__":
    main()
