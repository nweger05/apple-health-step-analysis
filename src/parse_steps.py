"""Step 1: stream-parse an Apple Health export.xml and write every step sample to CSV.

Usage: python src/parse_steps.py <export.xml> <step_samples.csv>

The export can be very large, so it is read one record at a time instead of
being loaded into memory.

Privacy: only the device *model* is kept (e.g. "iPhone16,1"). The full device
string, which can carry identifiers, is dropped.
"""
import csv
import re
import sys

from lxml import etree

STEP_TYPE = "HKQuantityTypeIdentifierStepCount"
MODEL_RE = re.compile(r"hardware:([^,>]+)")
SW_RE = re.compile(r"software:([^,>]+)")


def main(src, out):
    n = 0
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source", "model", "os", "start", "end", "creation", "steps"])
        for _, el in etree.iterparse(src, events=("end",), tag="Record",
                                     load_dtd=False, resolve_entities=False,
                                     huge_tree=True):
            if el.get("type") == STEP_TYPE:
                dev = el.get("device") or ""
                m = MODEL_RE.search(dev)
                s = SW_RE.search(dev)
                w.writerow([
                    el.get("sourceName"),
                    m.group(1).strip() if m else "",
                    s.group(1).strip() if s else "",
                    el.get("startDate"),
                    el.get("endDate"),
                    el.get("creationDate"),
                    el.get("value"),
                ])
                n += 1
            # Free each record once it has been read.
            el.clear()
            while el.getprevious() is not None:
                del el.getparent()[0]
    print(f"wrote {n:,} step samples to {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
