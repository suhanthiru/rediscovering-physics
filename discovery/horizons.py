"""One-time, serialized NASA/JPL Horizons export. No network on import or audit."""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://ssd.jpl.nasa.gov/api/horizons.api"
AGENT = "RediscoveringPhysics/0.1 (+https://github.com/suhanthiru/rediscovering-physics/issues)"
TARGETS = {"earth": 399, "emb": 3}
START, END = date(2015, 1, 1), date(2025, 1, 1)
COUNT = (END - START).days + 1
OUT = Path("results/ephemeris")
FIELDS = ("tdb", "x", "y", "z", "vx", "vy", "vz")


def address(target):
    settings = {
        "COMMAND": TARGETS[target],
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": "VECTORS",
        "CENTER": "500@10",
        "START_TIME": START,
        "STOP_TIME": END,
        "STEP_SIZE": "1 d",
        "REF_PLANE": "ECLIPTIC",
        "REF_SYSTEM": "ICRF",
        "TIME_TYPE": "TDB",
        "OUT_UNITS": "AU-D",
        "VEC_TABLE": 2,
        "VEC_CORR": "NONE",
        "CSV_FORMAT": "YES",
    }
    return (
        BASE
        + "?"
        + urlencode({"format": "json", **{k: f"'{v}'" for k, v in settings.items()}})
    )


def download():
    # See https://ssd-api.jpl.nasa.gov/doc/ . Reuse successful responses.
    # Stop on error or rate limit. No automatic retries or concurrent calls.
    cache = Path(".local/horizons")
    cache.mkdir(exist_ok=True, parents=True)
    for target in TARGETS:
        path = cache / (target + ".json")
        if not path.exists():
            request = Request(address(target), headers={"User-Agent": AGENT})
            with urlopen(request, timeout=120) as reply:
                response = json.load(reply)
            if "error" in response:
                raise ValueError(response["error"])
            path.write_text(json.dumps(response), encoding="utf8")
        response = json.loads(path.read_text(encoding="utf8"))
        # 1.3 documents TIME_TYPE. Require TDB in the returned table itself.
        if response["signature"]["version"] not in ("1.2", "1.3"):
            raise ValueError(
                f"Check the current API schema. Got {response['signature']}"
            )
        yield target, response


def extract(response, target):
    raw = response["result"]
    header, after = raw.split("$$SOE")
    table, _ = after.split("$$EOE")
    labels = [line for line in header.splitlines() if line.startswith("Target body")]
    checks = [
        "Center body name: Sun (10)",
        "Center-site name: BODY CENTER",
        "GEOMETRIC cartesian states",
        "Ecliptic of J2000.0",
        "JDTDB,",
        "AU-D",
        "Calendar Date (TDB)",
        "Step-size       : 1440 minutes",
        "VX,",
    ]
    if (
        len(labels) != 1
        or f"({TARGETS[target]})" not in labels[0]
        or not all(k in header for k in checks)
    ):
        raise ValueError("unexpected vector frame, object or table format")
    data = io.StringIO()
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(FIELDS)
    rows = list(csv.reader(table.strip().splitlines(), skipinitialspace=True))
    if len(rows) != COUNT:
        raise ValueError("missing or extra epochs")
    for i, row in enumerate(rows):
        jd, stamp, *numbers, blank = row
        day = START + timedelta(days=i)
        # 0001-01-01 at midnight has JD 1721425.5 on this calendar.
        if (
            Fraction(jd) != day.toordinal() + Fraction(3442849, 2)
            or "00:00:00.0000" not in stamp
        ):
            raise ValueError("unexpected TDB epoch")
        if len(numbers) != 6 or blank:
            raise ValueError("unexpected vector")
        for value in numbers:
            Fraction(value)  # Reject malformed or nonfinite values before export.
        writer.writerow([day, *numbers])
    return data.getvalue().encode("ascii"), {
        "signature": response["signature"],
        "url": address(target),
        "target": labels[0].strip(),
        "center": next(
            line for line in header.splitlines() if line.startswith("Center body")
        ),
        "epochs": len(rows),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--download",
        action="store_true",
        required=True,
        help="fetch missing responses into .local and export both tables",
    )
    p.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    metadata = {}
    for target, response in download():
        table, metadata[target] = extract(response, target)
        with gzip.GzipFile(
            filename=str(OUT / f"{target}.csv.gz"), mode="wb", mtime=0
        ) as file:
            file.write(table)
        print(target, COUNT)
    (OUT / "source.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
