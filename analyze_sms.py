#!/usr/bin/env python3
"""Generate simple SMS delivery KPIs from a CSV file using only Python's standard library."""

import argparse
import csv
from datetime import datetime
from collections import Counter, defaultdict
from pathlib import Path


def parse_time(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def analyze(path):
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    if not rows:
        raise ValueError("The input CSV contains no message rows.")

    counts = Counter(row["status"].upper() for row in rows)
    total = len(rows)
    delivered = counts["DELIVERED"]
    success_rate = (delivered / total * 100) if total else 0.0

    latencies = []
    by_route = defaultdict(lambda: {"total": 0, "delivered": 0})
    for row in rows:
        status = row["status"].upper()
        route = f'{row["network_name"]} / {row["route_name"]}'
        by_route[route]["total"] += 1
        if status == "DELIVERED":
            by_route[route]["delivered"] += 1
            submitted = parse_time(row["submitted_at"])
            delivered_at = parse_time(row.get("delivered_at", ""))
            if submitted and delivered_at:
                latencies.append((delivered_at - submitted).total_seconds())

    avg_latency = sum(latencies) / len(latencies) if latencies else None

    print("SMS DELIVERY ANALYSIS")
    print("=====================")
    print(f"Total messages       : {total}")
    print(f"Delivered            : {delivered}")
    print(f"Failed               : {counts['FAILED']}")
    print(f"Pending              : {counts['PENDING']}")
    print(f"Expired              : {counts['EXPIRED']}")
    print(f"Success rate         : {success_rate:.2f}%")
    print("Average delivery time: " +
          (f"{avg_latency:.2f} seconds" if avg_latency is not None else "N/A"))

    print("\nPER NETWORK / ROUTE")
    print("-------------------")
    for route, values in sorted(by_route.items()):
        rate = values["delivered"] / values["total"] * 100
        print(f"{route}: {values['delivered']}/{values['total']} delivered ({rate:.2f}%)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/sample_sms_events.csv",
                        help="Path to SMS events CSV")
    args = parser.parse_args()
    analyze(args.input)


if __name__ == "__main__":
    main()
