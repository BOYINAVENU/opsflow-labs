"""Compare effective prices in two local CSV exports, keyed by variant ID."""

import argparse
import csv
import json
import re
import sys
from decimal import Decimal
from pathlib import Path


def load_prices(path):
    """Read exactly one current price per variant, rejecting ambiguous input."""
    prices = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = [name.strip().lower() for name in next(reader, [])]
        if len(header) != len(set(header)) or not {"id", "price"} <= set(header):
            raise ValueError(f"{path}: use unique headers including id and price")
        for row in reader:
            if not row:
                continue
            location = f"{path} line {reader.line_num}"
            if len(row) != len(header):
                raise ValueError(f"{location}: wrong number of columns")
            fields = dict(zip(header, (value.strip() for value in row)))
            key = fields["id"]
            if not key or key in prices:
                raise ValueError(f"{location}: empty or duplicate id")
            parts = fields["price"].split()
            if len(parts) not in (1, 2) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", parts[0]):
                raise ValueError(f"{location}: invalid price, expected e.g. 19.95 USD")
            code = fields.get("currency", "")
            if len(parts) == 2:
                if code and code.lower() != parts[1].lower():
                    raise ValueError(f"{location}: conflicting currencies")
                code = parts[1]
            if not re.fullmatch("[a-zA-Z]{3}", code):
                raise ValueError(f"{location}: expected a three-letter currency")
            prices[key] = (Decimal(parts[0]), code.upper())
    if not prices:
        raise ValueError(f"{path}: no product rows")
    return prices


def display(price):
    if price is None:
        return None
    amount, currency = price
    return f"{amount:f} {currency}"


def compare(feed, store):
    issues = []
    keys = feed.keys() | store.keys()
    for key in sorted(keys):
        left, right = feed.get(key), store.get(key)
        if left is None:
            kind = "missing_from_feed"
        elif right is None:
            kind = "missing_from_store"
        elif left[1] != right[1]:
            kind = "currency_mismatch"
        elif left[0] != right[0]:
            kind = "price_mismatch"
        else:
            continue
        issues.append({"id": key, "issue": kind, "feed": display(left), "store": display(right)})
    return {"checked": len(keys), "matched": len(keys) - len(issues), "issues": issues}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed", type=Path)
    parser.add_argument("store", type=Path)
    parser.add_argument("--json", action="store_true", help="emit a machine-readable report")
    args = parser.parse_args(argv)
    try:
        result = compare(load_prices(args.feed), load_prices(args.store))
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['matched']} of {result['checked']} variants match")
        for item in result["issues"]:
            print(json.dumps(item["id"]), item["issue"], item["feed"] or "-", "->", item["store"] or "-")
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
