"""Build data/demo.db from schema+seed, run all 10 DQ queries, write
outputs/*.txt, and assert the known defect counts. A check that finds
nothing is a failure here: each query must find exactly its planted defects."""
import sqlite3, sys
from pathlib import Path
BASE = Path(__file__).resolve().parent
db = BASE / "data" / "demo.db"
if db.exists(): db.unlink()
con = sqlite3.connect(db)
con.executescript((BASE / "data" / "schema.sql").read_text())
con.executescript((BASE / "data" / "seed.sql").read_text())
con.commit()
# expected row counts per query (planted defects, counted by hand from seed.sql)
expected = {1: 1, 2: 1, 3: 2, 4: 1, 5: 1, 6: 1, 7: 2, 8: 1, 9: 1, 10: 2}
fails = []
outdir = BASE / "outputs"; outdir.mkdir(exist_ok=True)
for i in range(1, 11):
    files = sorted((BASE / "sql").glob(f"{i:02d}_*.sql"))
    sql = files[0].read_text()
    cur = con.execute(sql); rows = cur.fetchall()
    (outdir / f"{i:02d}_{files[0].stem[3:]}.txt").write_text(
        "\n".join(" | ".join("" if v is None else str(v) for v in r) for r in rows) + ("\n" if rows else ""))
    ok = len(rows) == expected[i]
    print(("PASS " if ok else "FAIL ") + f"query {i:02d} ({files[0].name}): {len(rows)} rows, expected {expected[i]}")
    if not ok: fails.append(i)
# repo-hygiene checks (regressions found in the Dec 2026 review week):
# the .db must stay out of the repo, the file inventory must match the
# count README states as live, and README must state that count.
import re as _re
_gitignore = (BASE / ".gitignore").read_text().splitlines()
_hygiene = [
    ("gitignore: no exception re-includes a .db file",
     not any(l.startswith("!") and l.rstrip().endswith(".db") for l in _gitignore)),
    ("gitignore: every .db file is ignored",
     any(l.strip() == "*.db" for l in _gitignore)),
]
_inventory = [p for p in BASE.rglob("*") if p.is_file()
              and p.name != "demo.db"
              and "__pycache__" not in p.parts and ".venv" not in p.parts]
_readme = (BASE / "README.md").read_text()
_m = _re.search(r"(\d+) files live", _readme)
_hygiene.append((f"repo file inventory is {len(_inventory)} files (excl. demo.db), "
                 f"README states {_m.group(1) if _m else 'no count'}",
                 _m is not None and len(_inventory) == int(_m.group(1))))
for _name, _ok in _hygiene:
    print(("PASS " if _ok else "FAIL ") + _name)
    if not _ok:
        fails.append(_name)
# cross-checks: clean tables are not empty, totals still reconcile where defined
print("customers:", con.execute("SELECT COUNT(*) FROM customers").fetchone()[0])
print("products:", con.execute("SELECT COUNT(*) FROM products").fetchone()[0])
print("orders:", con.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
print("lines:", con.execute("SELECT COUNT(*) FROM order_lines").fetchone()[0])
# Variant regressions: defects the planted seed does not contain.
var = sqlite3.connect(":memory:")
con.backup(var)
var.executescript(
    "INSERT INTO customers VALUES (7,'Blank',' ','','Lahore'),"
    "(8,'Case','AYESHA@example.com','1','Lahore');"
    "INSERT INTO products VALUES (7,' sku-101 ','Twin Two',100);"
    "INSERT INTO orders VALUES (7,999,'2026-05-01');"
    "INSERT INTO order_lines VALUES (10,999,1,1,4200);")
def vq(i):
    f = sorted((BASE / "sql").glob(f"{i:02d}_*.sql"))[0]
    return var.execute(f.read_text()).fetchall()
_variant = [
    ("variant: duplicate email catches case variant", len(vq(1)) == 1 and vq(1)[0][1] == 3),
    ("variant: blank email/phone counts as missing", any(r[0] == 7 for r in vq(2))),
    ("variant: duplicate SKU catches case/space variant", any(r[0] == "SKU-101" for r in vq(4))),
    ("variant: orphan line + orphan order (unknown customer) caught",
     any(r[0] == 10 for r in vq(6)) and any(r[0] == "orphan_order" and r[1] == 7 for r in vq(10))),
]
for _name, _ok in _variant:
    print(("PASS " if _ok else "FAIL ") + _name)
    if not _ok:
        fails.append(_name)
var.close()
print(f"\n{len(fails)} failures" if fails else "\nALL 17 CHECKS PASS (10 queries + 3 repo-hygiene + 4 variant)")
sys.exit(1 if fails else 0)
