import os
import re
import csv
from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data-p2-1"
TARGET_FREQ = 10000.0
TOL = 1e-3

print("Reading folder:", DATA_FOLDER)

def to_float(x):
    try:
        return float(x.replace(",", "."))
    except:
        return None


def parse_line(line):
    # split on whitespace or tabs
    parts = re.split(r"\s+", line.strip())
    nums = [to_float(p) for p in parts]
    nums = [n for n in nums if n is not None]
    return nums


def extract_file(path):
    temp_last = None

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            nums = parse_line(line)

            # need at least 4 numeric columns
            if len(nums) < 4:
                continue

            temp, freq, cp, d = nums[:4]

            temp_last = temp

            if abs(freq - TARGET_FREQ) < TOL and cp > 0 and d > 0:
                print(f"FOUND 10kHz in {path.name}: T={temp}, Cp={cp}, D={d}")
                return temp, cp, d

    print(f"NO MATCH in {path.name}")
    return None


rows = []

for file in DATA_FOLDER.iterdir():
    if file.is_file():
        r = extract_file(file)
        if r:
            rows.append(r)

rows.sort()

with open("P2_Cp_D_at_10kHz.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Temperature_C", "Cp_F", "D"])
    w.writerows(rows)

print("\nRows written:", len(rows))


