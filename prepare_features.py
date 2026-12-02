"""Copy UMD's original event type into the curated event sample."""

import csv

from analyze import DATA, ORIGINAL_EXPORT, original_records

OLD_COLUMNS = (
    "operational_disruption_disclosed",
    "ransomware_disclosed",
    "data_exposure_disclosed",
)


def update_event_types(path, fieldnames, events):
    if "event_type" not in fieldnames:
        insert_at = fieldnames.index(OLD_COLUMNS[0]) if OLD_COLUMNS[0] in fieldnames else fieldnames.index("t0") + 1
        fieldnames.insert(insert_at, "event_type")
    fieldnames = [key for key in fieldnames if key not in OLD_COLUMNS]
    originals = original_records(ORIGINAL_EXPORT)
    for row in events:
        row["event_type"] = originals[row["source_slug"]].event_type

    staged = path.with_suffix(".csv.tmp")
    with staged.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(events)
    staged.replace(path)


def main():
    path = DATA / "events.csv"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if not reader.fieldnames or "source_slug" not in reader.fieldnames:
            raise ValueError("The curated sample must have a source_slug column")
        fieldnames = reader.fieldnames
        events = list(reader)
    if any(None in row or None in row.values() for row in events):
        raise ValueError("The curated sample has malformed CSV rows")
    update_event_types(path, fieldnames, events)


if __name__ == "__main__":
    main()
