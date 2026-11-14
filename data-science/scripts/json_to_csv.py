#!/usr/bin/env python3
"""
Convert PSI Catalog JSON to CSV format compatible with PostgreSQL COPY/import.
"""

from pathlib import Path
import csv
import json
import sys


def json_to_csv(json_path: Path, csv_path: Path) -> None:
    if not json_path.exists():
        raise FileNotFoundError(f"Source JSON file not found: {json_path}")

    with open(json_path, mode="r", encoding="utf-8") as jf:
        data = json.load(jf)

    if not isinstance(data, list) or len(data) == 0:
        raise ValueError("JSON file must contain a non-empty array of records.")

    # Determine field names dynamically while preserving order
    fieldnames = list(data[0].keys())

    # Ensure output parent directory exists
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    with open(csv_path, mode="w", encoding="utf-8", newline="") as cf:
        writer = csv.DictWriter(
            cf,
            fieldnames=fieldnames,
            quoting=csv.QUOTE_MINIMAL,
        )
        writer.writeheader()

        for row in data:
            row_copy = dict(row)
            # Convert list of related investigations to comma-separated string
            if isinstance(row_copy.get("related_investigations"), list):
                row_copy["related_investigations"] = ", ".join(
                    str(inv) for inv in row_copy["related_investigations"]
                )
            writer.writerow(row_copy)

    print(f"Successfully converted {len(data)} records:")
    print(f" - Source: {json_path}")
    print(f" - Target: {csv_path}")


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    default_json = base_dir / "data" / "processed" / "psi_24_catalog.json"
    default_csv = base_dir / "data" / "processed" / "psi_24_catalog.csv"

    json_file = Path(sys.argv[1]) if len(sys.argv) > 1 else default_json
    csv_file = Path(sys.argv[2]) if len(sys.argv) > 2 else default_csv

    json_to_csv(json_file, csv_file)


if __name__ == "__main__":
    main()
