"""Fill COST.md from actual benchmark JSON, not manually invented values."""
import argparse
import json
import math
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--device", choices=["CPU", "GPU"], required=True)
    a = ap.parse_args()
    reports = Path("reports")
    laptop = json.loads((reports / "benchmark_laptop.json").read_text())
    cloud = json.loads((reports / "benchmark_cloud.json").read_text())
    cold = float((reports / "cloud_cold_start_seconds.txt").read_text())
    if not math.isfinite(cold) or cold < 0:
        raise ValueError("Cold start must be a real non-negative duration")
    if cloud["model"] != "qwen2.5:3b" or not math.isclose(cloud["cost_per_hour"], 0.216):
        raise ValueError("Expected the specified Option B model and rate")
    lines = [
        "**Measured results** (Option B; local cloud-size simulation).", "",
        "| Where / model | Concurrency | TTFT median (s) | TTFT worst (s) | "
        "Aggregate generated tokens/s | USD per 1M generated tokens |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, report in [(f"Laptop {a.device}", laptop), ("Cloud-size CPU", cloud)]:
        if sorted(row["concurrency"] for row in report["rows"]) != [1, 4]:
            raise ValueError("Both concurrency 1 and 4 results are required")
        for row in report["rows"]:
            speed = row["tokens_per_s"]
            if not math.isfinite(speed) or speed <= 0:
                raise ValueError("Missing token counts: rerun the benchmark")
            cost = f"${60 / speed:.2f}" if report is cloud else "electricity not measured"
            lines.append(
                f"| {name} / {report['model']} | {row['concurrency']} | "
                f"{row['ttft_median']:.2f} | {row['ttft_worst']:.2f} | {speed:.2f} | {cost} |"
            )
    lines.extend(["", f"Cold start (container launch to first completed answer): {cold:.1f} seconds."])
    path = Path("COST.md")
    text = path.read_text()
    begin, end = "<!-- LAB6_MEASUREMENTS_START -->", "<!-- LAB6_MEASUREMENTS_END -->"
    prefix, remainder = text.split(begin, 1)
    _, suffix = remainder.split(end, 1)
    path.write_text(prefix + begin + "\n" + "\n".join(lines) + "\n" + end + suffix)
    print("COST.md updated with measured results.")


if __name__ == "__main__":
    main()
