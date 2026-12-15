# Mini #4 — SQL Data Quality Checks Pack: Full Documentation

I am Muhammad Hashir. This document explains my Mini #4 project in
full: what it does, what data it uses, how every check works, what
the verified results are, and where its limits are. Every number
below comes from the code and data in this repo. I re-ran the pack
and inspected every planted defect before writing this document.

**SAMPLE / DEMO data only.** The shop, the people, and the orders
are fictional. The defects in the data are planted on purpose.
Nothing here is real client or real business data.

## 1. Overview

This is a small SQL pack of ten data-quality checks. Each check is
one SQL file. Each file finds exactly one defect class: duplicate
emails, missing contact info, impossible prices, duplicate SKUs,
orders with no lines, orphan lines, impossible quantities, line
totals that do not match quantity times price, future-dated
orders, and orphan orders with duplicate lines.

The demo data is dirty on purpose. It contains 13 planted defects.
Every check must find its defects. A data-quality check that finds
nothing on dirty data is worse than no check at all, because it
gives false confidence. So the runner asserts the exact defect
count per query. If a query stops finding its defect, the run
fails.

The pack runs on SQLite. It needs Python 3 and the standard library
only. There is nothing to install. One command builds the database,
runs all ten checks, writes the output files, and verifies the
counts: `python3 run_queries.py`.

I built this pack for two readers. The first is a shop owner or
client who wants to know whether a dataset can be trusted before
any report is built on it. The second is a hiring manager who wants
to see that I check data before I analyse it. The checks detect
defects. They do not fix them. Fixing is a separate, deliberate
step that needs the data owner's decision.

One honest warning belongs at the top. The runner contains a
repo-hygiene check that counts the files in this repo and compares
the count with the number stated in the README (27 files). This
DOCUMENTATION.md file makes the count 28. Until the README count
is updated, that one hygiene check fails and the runner exits 1,
even though all ten data-quality queries and the other checks
still pass. Section 9 explains this in full. I recorded it instead
of hiding it.

## 2. Business problem

Reports are only as good as the data under them. Small defects
cause large, quiet errors:

- Two customer records share one email. Mail goes to one person
  twice, or the wrong person's orders get merged.
- A customer has no email and no phone. That customer cannot be
  reached at all, and no report shows the gap.
- A product is priced at zero or below zero. It sells for nothing,
  or it subtracts from revenue.
- Two products share one SKU. Stock counts double-count, and
  nobody knows which product a sale belongs to.
- An order has no lines. It looks like a sale in an order count
  and adds nothing to revenue.
- An order line points at a product that does not exist. Every
  join that trusts the line either drops it silently or breaks.
- A quantity is zero or negative. Nothing shipped, or a return was
  typed in as a sale.
- A stored line total does not equal quantity times price. Revenue
  reports that sum the stored total are wrong by the difference.
- An order is dated after the dataset ends. A typing error puts
  revenue in the wrong year.
- An order has no customer, or the same product appears twice on
  one order. Customer reports lose the sale, or line counts
  inflate.

The business question is simple: can this dataset be trusted, and
if not, exactly which rows are broken? This pack answers that
question row by row. Each check returns the broken rows, not just
a count, so the owner can see and fix the actual records.

## 3. What it delivers

The pack delivers ten check files in `sql/`, ten verified output
files in `outputs/`, a rebuildable SQLite database that stays
dirty on purpose, and a runner that asserts every defect count.
The verified results on the SAMPLE data are:

| # | Check | Verified output |
|---|---|---|
| 01 | Duplicate emails | 1 group: ayesha@example.com, customer ids 1 and 3 |
| 02 | Missing contact info | 1 row: Hira Shah (id 4), no email, no phone |
| 03 | Invalid prices | 2 rows: Broken Kettle PKR -500, Free Notebook PKR 0 |
| 04 | Duplicate SKUs | 1 group: SKU-102, product ids 2 and 3 |
| 05 | Orders with no lines | 1 row: order 6 |
| 06 | Orphan lines | 1 row: line 5, product 99 does not exist |
| 07 | Invalid quantities | 2 rows: line 6 quantity 0, line 7 quantity -1 |
| 08 | Line total mismatches | 1 row: line 8, stored PKR 9,999 vs expected PKR 4,200 |
| 09 | Future-dated orders | 1 row: order 5, dated 2027-01-15 |
| 10 | Orphan orders + duplicate lines | 2 rows: orphan order 4; duplicate pair order 2 + product 1 (lines 8 and 9) |

The row counts per query are 1, 1, 2, 1, 1, 1, 2, 1, 1, 2. They
sum to 13, the number of planted defects. Line 8 appears in two
checks because it carries two different defects: a wrong total
(check 08) and a duplicate order-plus-product pair (check 10).
That is two defects on one row, not one defect counted twice.
Hira Shah's row in check 02 is one row with two missing fields,
counted as one defect.

## 4. Data

All data is SAMPLE data. I wrote it by hand in `data/seed.sql`.
Every planted defect is marked `DEFECT` in that file, with its
reason, so a reader can tell a planted defect from a mistake. The
schema is in `data/schema.sql`. The data dictionary is in
`data/README.md`. The built database is `data/demo.db`. It is not
committed to the repo; the runner rebuilds it on every run, dirty
on purpose.

The dataset is tiny on purpose. A reader can check every defect by
hand:

| Table | Rows | What one row means |
|---|---|---|
| `customers` | 6 | One fictional customer |
| `products` | 6 | One catalogue product |
| `orders` | 6 | One order |
| `order_lines` | 9 | One product line inside one order |

Period: order dates run from 2026-01-05 to 2026-05-20, plus one
deliberately future-dated order on 2027-01-15. The dataset's last
valid month is June 2026, which is why check 09 uses the cutoff
2026-06-30.

The 13 planted defects, by table:

- **Customers:** ids 1 and 3 share `ayesha@example.com`. Id 4,
  Hira Shah, has NULL email and NULL phone.
- **Products:** ids 2 and 3 share SKU-102. Id 4, Broken Kettle, is
  priced PKR -500. Id 5, Free Notebook, is priced PKR 0.
- **Orders:** order 4 has a NULL customer. Order 5 is dated
  2027-01-15. Order 6 has no lines.
- **Order lines:** line 5 points at product 99, which does not
  exist. Line 6 has quantity 0. Line 7 has quantity -1. Line 8
  stores PKR 9,999 where 1 × PKR 4,200 = PKR 4,200. Lines 8 and 9
  are the same order 2 plus product 1 pair twice.

Money is whole PKR. Quantities are whole units. There are no
decimals, no tax, and no currency handling in this pack.

The stored line totals sum to PKR 34,299. That number means
nothing as revenue, because it includes the wrong total, the
orphan line, a zero-quantity line, and a negative line. I state
it only so nobody mistakes it for a sales figure. The five clean
lines (1, 2, 3, 4, and 9) sum to PKR 42,200, and each one matches
quantity times product price exactly.

## 5. Architecture / pipeline

The pipeline has four steps. It is deliberately simple.

1. **Store.** `data/schema.sql` defines four tables.
   `data/seed.sql` fills them, defects included.
   `run_queries.py` deletes any old `data/demo.db`, creates a
   fresh one, and loads schema then seed.
2. **Check.** The ten files in `sql/` run against the database in
   number order. Each check is self-contained. No check depends
   on another check's output. The only coordination is by design:
   check 08 excludes orphan lines because check 06 owns them.
3. **Output.** The runner writes one text file per check into
   `outputs/`. Rows are joined with ` | `. Unlike my Mini #3
   pack, these output files have no header row. NULL values print
   as empty text. The output filename matches the query filename.
4. **Verify.** The runner asserts 17 checks (section 9): the ten
   defect counts, three repo-hygiene checks, and four variant
   checks on changed data. It exits with code 1 if any check
   fails.

There is no scheduler, no dashboard, and no external service. The
automation is the runner itself. A reader can also run any single
check by hand against the built database, for example with the
`sqlite3` command line tool.

The database is left dirty after every run. That is the point. If
the runner cleaned the data, the checks would find nothing and
prove nothing.

## 6. Database design

Four tables. It is a small transactional model, not a star schema.
The grain is one row per customer, per product, per order, and per
order line. The schema is deliberately permissive. A strict schema
would reject the defects at insert time, and then there would be
nothing for the checks to find. Real client data usually arrives
without strict constraints, which is why checks like these exist.

### customers — 6 rows

`customer_id` INTEGER primary key. `name` TEXT NOT NULL. `email`,
`phone`, and `city` are TEXT and nullable. There is no unique
constraint on email. That is why the duplicate email can exist,
and why check 01 has to find it.

### products — 6 rows

`product_id` INTEGER primary key. `sku` and `name` TEXT NOT NULL.
`price_pkr` INTEGER NOT NULL. There is no unique constraint on
SKU and no check that price is positive. Checks 03 and 04 exist
because the schema allows both defects.

### orders — 6 rows

`order_id` INTEGER primary key. `customer_id` INTEGER, nullable,
declared as a foreign key to `customers`. `order_date` TEXT NOT
NULL, ISO format `YYYY-MM-DD`. The NULL customer on order 4 is
allowed by the column definition. A foreign key does not reject
NULL; it only checks non-NULL values.

### order_lines — 9 rows

`line_id` INTEGER primary key. `order_id` INTEGER NOT NULL,
declared as a foreign key to `orders`. `product_id` INTEGER NOT
NULL, with no foreign key declared. `qty` and `line_total_pkr`
are INTEGER NOT NULL, with no positivity checks. The missing
foreign key on `product_id` is exactly how line 5 can point at
product 99. Check 06 finds it.

Foreign keys in SQLite are declared in the schema but enforced
only when the connection sets `PRAGMA foreign_keys = ON`. Neither
`data/schema.sql` nor the runner sets that pragma. So the
declared keys document the intended relationships; they do not
police them. I confirmed `PRAGMA foreign_key_check` returns no
rows on this database: the NULL customer is legal, every
`order_id` exists, and `product_id` has no declared key to break.
The orphan product is invisible to the database engine. Only
check 06 sees it. That is the honest state of this design, and it
mirrors how real exported data usually behaves.

## 7. Transformation & analysis logic

There is no transformation. The logic is detection. Each check
below states its rule exactly as the SQL implements it, including
the edge cases the rule handles and the ones it does not.

**Check 01 — duplicate emails.** Group customers by
`lower(trim(email))`, keep groups with more than one customer.
Case and surrounding spaces do not make an email different.
NULL and blank emails are excluded here; they belong to check 02.
The output shows the normalised email, the count, and the customer
ids joined by `GROUP_CONCAT`. On this data: ayesha@example.com,
2 customers, ids 1,3.

**Check 02 — missing contact info.** A customer is flagged when
email is NULL or blank, OR phone is NULL or blank. OR, not AND:
missing either one means one contact channel is dead.
Whitespace-only values count as missing. On this data: Hira Shah,
missing both.

**Check 03 — invalid prices.** Products with `price_pkr <= 0`.
Zero is flagged as well as negative, because a zero-priced product
cannot be sold as listed. A genuine free gift item would also be
flagged; the check cannot tell intent, and a human must decide.

**Check 04 — duplicate SKUs.** Group products by
`upper(trim(sku))`, keep groups with more than one product. Case
and spaces do not make a SKU different. Unlike check 01, blank
SKUs are not excluded: two blank codes group together and are
flagged, not hidden. On this data: SKU-102, 2 products, ids 2,3.

**Check 05 — orders with no lines.** LEFT JOIN `orders` to
`order_lines`, keep orders with no matching line. On this data:
order 6, customer 1, dated 2026-05-20.

**Check 06 — orphan lines.** LEFT JOIN each line to `products` and
to `orders`. A line is flagged when either side is missing: the
product does not exist, or the order does not exist. On this data:
line 5, order 3, product 99. The seed plants only the missing
product case. The runner's variant check plants a line on a
missing order and proves that side too.

**Check 07 — invalid quantities.** Lines with `qty <= 0`. On this
data: line 6 quantity 0, line 7 quantity -1. Note that both lines
pass check 08: 0 × 6,500 = 0 and -1 × 18,900 = -18,900 match
their stored totals. Arithmetic agreement does not make a line
valid. Each check owns its own defect class.

**Check 08 — line total mismatches.** Lines join to products, and
the stored total must equal `qty * price_pkr`. Orphan lines are
excluded by the inner join, because check 06 already owns them.
On this data: line 8, stored PKR 9,999, expected PKR 4,200, a
difference of PKR 5,799. One limit matters for real data: the
expected total uses the product's current list price. There is no
price-at-sale column in this schema. If a price changed after a
sale, an honest old line would be flagged. The check proves
agreement with today's price list, nothing more.

**Check 09 — future-dated orders.** Orders with
`order_date > '2026-06-30'`. The cutoff is a stated parameter in
the SQL, not a guess from the data. It must be changed when the
dataset grows. Comparison is text comparison, which works for ISO
dates. It also means a malformed date is judged as text: a date
like `15-01-2027` would not be flagged, because as text it sorts
before the cutoff. There is no date-validity check in this pack.

**Check 10 — orphan orders and duplicate lines.** Two checks
joined by UNION ALL, because both ask "does this order structure
make sense". Part (a): orders whose customer is NULL or matches no
customer. Part (b): order-plus-product pairs that appear on more
than one line. On this data: orphan order 4, and duplicate pair
order 2 + product 1 with count 2. The seed plants only the NULL
customer case. The runner's variant check plants an order with an
unknown customer id and proves that side too.

No query in this pack has an ORDER BY. Row order in the outputs is
whatever SQLite returns. On this data it matches the natural id
order, but that is not guaranteed by the SQL. The same applies to
the id order inside `GROUP_CONCAT` in checks 01 and 04.

What no check covers: email format, missing names or cities,
duplicate customer or product ids (the primary keys prevent
them), exact duplicate orders, invalid date formats, and prices
or quantities stored as decimals. The pack checks ten defect
classes well. It does not claim to check everything.

## 8. Outputs

Ten output files, one per check, in `outputs/`. Each file is plain
text, one defect row per line, fields joined with ` | `. There is
no header row. NULL values print as empty fields, so check 02's
row ends with two empty fields and check 10's orphan row has an
empty product field. The runner rewrites these files on every run.

| File | Rows | What it shows |
|---|---|---|
| `outputs/01_duplicate_emails.txt` | 1 | ayesha@example.com, 2 customers, ids 1,3 |
| `outputs/02_missing_contact_info.txt` | 1 | Hira Shah, email and phone empty |
| `outputs/03_invalid_prices.txt` | 2 | Broken Kettle -500, Free Notebook 0 |
| `outputs/04_duplicate_skus.txt` | 1 | SKU-102, 2 products, ids 2,3 |
| `outputs/05_orders_with_no_lines.txt` | 1 | Order 6, customer 1, 2026-05-20 |
| `outputs/06_orphan_lines.txt` | 1 | Line 5, order 3, product 99 |
| `outputs/07_invalid_quantities.txt` | 2 | Line 6 qty 0, line 7 qty -1 |
| `outputs/08_line_total_mismatches.txt` | 1 | Line 8, stored 9,999, expected 4,200 |
| `outputs/09_future_dated_orders.txt` | 1 | Order 5, customer 6, 2027-01-15 |
| `outputs/10_orphan_and_duplicate_lines.txt` | 2 | Orphan order 4; duplicate pair order 2 + product 1 |

The other output is `data/demo.db`, the built SQLite database,
left dirty on purpose. `.gitignore` keeps every `*.db` file out of
the repo, and the runner checks that rule. There is no dashboard,
no workbook, and no PDF in this pack. The deliverable is the
checks plus their verified defect rows.

## 9. Data-quality checks

This pack is itself a set of data-quality checks, so this section
covers how the pack verifies its own checks. The verification
lives inside `run_queries.py`. There are 17 checks in three
groups.

- **Defect counts (10 checks).** Each query must return exactly
  its planted defect count: 1, 1, 2, 1, 1, 1, 2, 1, 1, 2. A check
  that finds nothing, or finds extra rows, fails the run.
- **Repo hygiene (3 checks).** The `.gitignore` ignores every
  `.db` file. No `.gitignore` exception line re-includes a `.db`
  file. The local file inventory, excluding `demo.db`, matches
  the live file count stated in the README.
- **Variant checks (4 checks).** The runner copies the database
  in memory and adds defects the seed does not contain: a customer
  with blank email and phone, a customer whose email differs only
  by case, a product whose SKU differs only by case and spaces,
  an order with an unknown customer id, and a line on a missing
  order. Then it proves check 01 catches the case variant (the
  group grows to 3), check 02 catches the blank contact, check 04
  catches the SKU variant, and checks 06 and 10 catch the new
  orphans.

The runner also prints the four table counts (6 customers, 6
products, 6 orders, 9 lines). Those counts are printed, not
asserted. If the seed gained a clean row, the defect counts would
still pass and nothing would flag the change.

Results: on the delivered files, all 17 checks pass. I also ran
the pack from a clean copy with the database and outputs deleted.
All 17 checks passed and every regenerated output file was
byte-identical to the delivered one.

The known failure: this DOCUMENTATION.md file is a new file in the
repo. The inventory check counts 28 files. The README states 27.
That one hygiene check now fails, and the runner exits 1, while
the ten defect counts, the other two hygiene checks, and the four
variant checks still pass. The fix is a one-number README update,
which is outside a documentation pass, so I recorded the failure
here and in section 12 instead of touching the README or the
runner. Any extra file in the repo folder, even an unrelated one,
trips the same check. The check counts files; it does not know
which files belong.

## 10. How to run / reproduce

From a fresh clone:

1. `cd mini4-sql-data-quality-checks`
2. `python3 run_queries.py` — builds `data/demo.db`, runs all 10
   checks, writes `outputs/*.txt`, and asserts the 17 checks.
3. Optional: run one check by hand, for example
   `sqlite3 -header -column data/demo.db < sql/01_duplicate_emails.sql`

Requirements: Python 3 with the standard library. SQLite comes
with Python. I verified this pack on Python 3.12.3 and SQLite
3.45.1.

Two warnings. First, the runner deletes and rebuilds
`data/demo.db` and rewrites every file in `outputs/`. Hand edits
there are lost. Second, with this DOCUMENTATION.md present, step 2
ends with one failing hygiene check (file inventory 28 vs README
27) and exit code 1, as explained in section 9. The ten
data-quality results are unaffected. Read the PASS and FAIL lines,
not only the exit code.

## 11. Results

All figures below are from the SAMPLE data. I inspected every row
of the four tables and confirmed each defect and each clean row.

**The dataset in one line.** 6 customers, 6 products, 6 orders,
9 order lines, 13 planted defects, 10 checks, every defect found,
no clean row flagged.

**Customers.** Ayesha Khan (id 1) and Ayesha Copy (id 3) share
ayesha@example.com. Hira Shah (id 4) cannot be reached: no email,
no phone. The other three customers are clean: Bilal Ahmed, Usman
Tariq, Fatima Noor. So 3 of 6 customer records carry a defect.

**Products.** Bluetooth Speaker (id 2) and Speaker Twin (id 3)
share SKU-102 at PKR 6,500 each. Broken Kettle (id 4) is priced
PKR -500. Free Notebook (id 5) is priced PKR 0. LED Desk Lamp
(PKR 4,200) and Office Chair (PKR 18,900) are clean. So 4 of 6
product records carry a defect.

**Orders.** Order 4 (2026-04-01) has no customer. Order 5 is
dated 2027-01-15, more than six months past the dataset's last
valid month. Order 6 (2026-05-20) has no lines. Orders 1, 2, and
3 are structurally clean, though order 2 carries the duplicate
line pair and order 3 carries the orphan line.

**Order lines.** Line 5 points at missing product 99 with a stored
total of PKR 1,000. Line 6 ships quantity 0 for PKR 0. Line 7
ships quantity -1 for PKR -18,900. Line 8 stores PKR 9,999
against an expected PKR 4,200, overstating that line by
PKR 5,799, and duplicates line 9's order-plus-product pair. Lines
1, 2, 3, 4, and 9 are fully clean and sum to PKR 42,200.

**What this proves.** Each check finds its defect class on data
where the truth is known, including the normalisation cases
(case, spaces, blanks) and the orphan cases the seed does not
plant, proven by the variant checks. What it does not prove is
performance or behaviour on a large real dataset. The method
scales; this demo is a correctness proof, not a benchmark.

## 12. Limitations & honest notes

- SAMPLE data only. The defects are planted. The numbers show the
  method, not the state of any real shop's data.
- The checks detect defects. They do not fix them, and the demo
  database is left dirty on purpose.
- This DOCUMENTATION.md breaks one runner check. The file
  inventory is now 28, the README states 27, so the hygiene check
  fails and the runner exits 1 until the README count is updated.
  The ten data-quality checks are unaffected. Section 9 has the
  detail.
- Check 09's cutoff, 2026-06-30, is hard-coded in the SQL. It must
  be changed when the dataset grows, or valid new orders get
  flagged as future-dated.
- Check 08 compares against the current list price. There is no
  price-at-sale column, so a price change after a sale makes an
  honest line look wrong.
- Check 03 flags zero prices. A genuine free item needs a human
  decision; the check only raises the question.
- No ORDER BY in any query. Output row order and GROUP_CONCAT id
  order are not guaranteed by the SQL.
- No checks for email format, missing names or cities, exact
  duplicate orders, invalid date formats, or decimal money and
  quantities. Ten defect classes are covered; the rest are not
  claimed.
- Foreign keys are declared but not enforced, and `product_id`
  has no declared key at all. The checks exist because the schema
  does not protect the data. On a real system, constraints plus
  checks are better than checks alone.
- The runner asserts defect counts, not defect identity. If a
  defect moved from one row to another with the same count, the
  run would still pass. The variant checks narrow this gap but do
  not close it.
- The runner overwrites `data/demo.db` and `outputs/*.txt` on
  every run, and it assumes exactly one SQL file per check number.
  A missing query file crashes the runner instead of failing
  cleanly.
- SQLite only, whole PKR and whole units only. The SQL itself is
  close to standard, but `GROUP_CONCAT` and the text-date
  comparison are SQLite-flavoured.

## 13. File structure

```text
mini4-sql-data-quality-checks/
├── README.md                  Project summary, check table, verified results
├── DOCUMENTATION.md           This document (see the inventory-check note, section 9)
├── LICENSE                    Licence for the repo
├── .gitignore                 Keeps *.db and caches out of the repo
├── run_queries.py             Builds demo.db, runs 10 checks, asserts 17 checks
├── data/
│   ├── README.md              Data dictionary with every defect named
│   ├── schema.sql             Four table definitions, deliberately permissive
│   ├── seed.sql               SAMPLE rows with 13 defects marked DEFECT
│   └── demo.db                Built database, dirty on purpose (not committed)
├── sql/
│   ├── 01_duplicate_emails.sql              Normalised email groups over 1
│   ├── 02_missing_contact_info.sql          NULL or blank email or phone
│   ├── 03_invalid_prices.sql                Price at or below zero
│   ├── 04_duplicate_skus.sql                Normalised SKU groups over 1
│   ├── 05_orders_with_no_lines.sql          LEFT JOIN anti-join
│   ├── 06_orphan_lines.sql                  Missing product or missing order
│   ├── 07_invalid_quantities.sql            Quantity at or below zero
│   ├── 08_line_total_mismatches.sql         Stored total vs qty x price
│   ├── 09_future_dated_orders.sql           Order date past the 2026-06-30 cutoff
│   └── 10_orphan_and_duplicate_lines.sql    UNION ALL of two structure checks
└── outputs/
    ├── 01_duplicate_emails.txt              1 row, no header
    ├── 02_missing_contact_info.txt          1 row, no header
    ├── 03_invalid_prices.txt                2 rows, no header
    ├── 04_duplicate_skus.txt                1 row, no header
    ├── 05_orders_with_no_lines.txt          1 row, no header
    ├── 06_orphan_lines.txt                  1 row, no header
    ├── 07_invalid_quantities.txt            2 rows, no header
    ├── 08_line_total_mismatches.txt         1 row, no header
    ├── 09_future_dated_orders.txt           1 row, no header
    └── 10_orphan_and_duplicate_lines.txt    2 rows, no header
```

— Muhammad Hashir
