"""Compare the invented metrics before and after AI adoption in July."""

import csv
from pathlib import Path
from statistics import mean

DATA = Path(__file__).with_name("fictional_metrics.csv")


def summarise(rows):
    opened = sum(int(r["issues_opened"]) for r in rows)
    closed = sum(int(r["issues_closed"]) for r in rows)
    contributor_months = sum(int(r["active_contributors"]) for r in rows)
    return {
        "Downloads": f"{sum(int(r['downloads']) for r in rows):,}",
        "Issues closed / opened": f"{closed}/{opened} ({closed / opened:.0%})",
        "Mean of monthly median days to close":
            f"{mean(float(r['median_days_to_close']) for r in rows):.1f}",
        "Mean active contributors": f"{contributor_months / len(rows):.1f}",
        "Issues closed per contributor per month":
            f"{closed / contributor_months:.1f}",
    }


def main():
    with DATA.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    before = summarise([r for r in rows if r["month"] < "2026-07"])
    after = summarise([r for r in rows if r["month"] >= "2026-07"])
    print("FICTIONAL DATA: invented for a data analysis exercise\n")
    print(f"{'Metric':<42}{'Jan-Jun':>16}{'Jul-Dec':>16}")
    for name in before:
        print(f"{name:<42}{before[name]:>16}{after[name]:>16}")


if __name__ == "__main__":
    main()
