"""Validate Papyrus fixed-point fee rounding against the exact cost schedule."""

import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def papyrus_fee(whole, ranks):
    fraction = 0
    for _ in range(ranks):
        scaled_whole = whole * 105
        remainder = (scaled_whole % 100) * 1_000_000 + fraction * 105
        whole = scaled_whole // 100 + remainder // 100_000_000
        fraction = (remainder // 100) % 1_000_000
    return whole + (fraction + 500_000) // 1_000_000


def write_verified_table():
    path = PROJECT / "docs" / "Post-100-prices.csv"
    total_learning, total_crafting = 0, 0
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow([
            "Target skill rank", "Multiplier on Master quote",
            "Learning fee (910 base)", "Crafting fee (350 base)",
            "Learning cumulative since 100", "Crafting cumulative since 100",
        ])
        for ranks in range(1, 101):
            factor = Decimal("1.05") ** ranks
            learning, crafting = [
                int((base * factor).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
                for base in (910, 350)
            ]
            assert papyrus_fee(910, ranks) == learning
            assert papyrus_fee(350, ranks) == crafting
            total_learning += learning
            total_crafting += crafting
            writer.writerow([100 + ranks, f"{factor:.10f}", learning, crafting, total_learning, total_crafting])
    print("Verified both fixed-point fee schedules at all 100 ranks")


if __name__ == "__main__":
    write_verified_table()
