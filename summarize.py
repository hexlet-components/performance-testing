"""Показатели четырёхминутного учебного профиля по времени старта запросов."""

import argparse
import csv
import math
import sys
from pathlib import Path


def write_interval(writer, start, end, samples):
    durations = sorted(duration for duration, _ in samples)
    count = len(samples)
    p95 = durations[math.ceil(count * 0.95) - 1] if count else ""
    errors = sum(success != "true" for _, success in samples)
    writer.writerow([f"{start}-{end}", count, f"{count / (end-start):.2f}", p95, errors])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jtl", type=Path)
    parser.add_argument("--start-ms", type=int, help="Время начала теста в миллисекундах Unix")
    args = parser.parse_args()
    with args.jtl.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    if not rows:
        parser.error("В файле нет запросов")
    start = args.start_ms
    if start is None:
        start = min(int(row["timeStamp"]) for row in rows)
        print("Начало отсчёта — первый запрос. Для точной привязки укажите --start-ms.", file=sys.stderr)
    minutes = [[], [], [], []]
    for row in rows:
        minute = (int(row["timeStamp"]) - start) // 60000
        if 0 <= minute < len(minutes):
            minutes[minute].append((int(row["elapsed"]), row["success"]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["interval_s", "requests", "requests_per_s", "p95_ms", "errors"])
    for minute, samples in enumerate(minutes):
        write_interval(writer, minute * 60, (minute + 1) * 60, samples)
    measured = [sample for minute in minutes[1:] for sample in minute]
    write_interval(writer, 60, 240, measured)


if __name__ == "__main__":
    main()
