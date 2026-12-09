"""One-time helper: makes brfss_2025_small.parquet from the full LLCP2025.XPT.

Put this file next to LLCP2025.XPT and app.py, then run:
    python3 make_small_data.py
Commit the new brfss_2025_small.parquet file to GitHub (not the XPT).
"""
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pyreadstat

# Every column the app uses.
COLUMNS = [
    "GENHLTH", "MENTHLTH", "_LLCPWT", "_STSTR", "_PSU",
    "SLEPTIM1", "_TOTINDA", "EXERANY2", "_FRUTSU1", "_VEGESU1",
    "_SMOKER3", "_RFSMOK3", "SMOKE100", "SMOKDAY2",
    "HOWSAFE1", "INCOME3", "_INCOMG1", "SDHFOOD1", "SDHBILLS", "SDHTRNSP",
    "EDUCA", "MEDCOST1", "PRIMINS2", "_HLTHPL2", "EMPLOY1",
]

folder = Path(__file__).resolve().parent
xpt = folder / "LLCP2025.XPT"
print("Reading", xpt, "(this can take a minute)...")
_, meta = pyreadstat.read_xport(str(xpt), metadataonly=True)
keep = [c for c in COLUMNS if c in meta.column_names]
frame, meta = pyreadstat.read_xport(str(xpt), usecols=keep)

table = pa.Table.from_pandas(frame, preserve_index=False)
labels = {c: (meta.column_names_to_labels or {}).get(c) for c in keep}
table = table.replace_schema_metadata({**(table.schema.metadata or {}),
                                       b"question_labels": json.dumps(labels).encode()})
out = folder / "brfss_2025_small.parquet"
pq.write_table(table, out, compression="zstd")
print(f"Done: {out.name}, {len(frame):,} rows, {len(keep)} columns, "
      f"{out.stat().st_size / 1e6:.1f} MB")
missing = sorted(set(COLUMNS) - set(keep))
if missing:
    print("Not in this XPT (fine, the app skips them):", ", ".join(missing))
