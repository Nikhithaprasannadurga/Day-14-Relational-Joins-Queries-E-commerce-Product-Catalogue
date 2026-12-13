# Day 14 – Relational Joins Queries: E-commerce Product Catalogue

## Goal
Create relational product, category, inventory, and review tables; execute INNER and OUTER JOIN queries; and benchmark a 10,000-product workload. The schema includes indexes on join keys.

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python run.py
```

## Outputs
- `outputs/inner_join.csv`
- `outputs/left_outer_join.csv`
- `outputs/right_outer_join_equivalent.csv`
- `outputs/query_plan.csv`
- `outputs/benchmark.json`

## SQL concepts
- INNER JOIN returns rows with matching keys in both joined tables.
- LEFT OUTER JOIN retains all rows from the left table and fills unmatched right-side columns with NULL.
- RIGHT OUTER JOIN equivalent: reverse the table order and use LEFT JOIN, which is portable to SQLite versions without RIGHT JOIN.
- FULL OUTER JOIN query example is in `sql/queries.sql`; verify SQLite engine version before using it.

## Tests and security
```powershell
pytest -q
python -m pip install pip-audit
pip-audit
```
GitHub Actions executes tests on every push and pull request.

## Benchmark
Default configuration creates exactly 10,000 products, inventory rows, and category rows, plus reviews for most products. Actual elapsed time and join-query time are saved to `outputs/benchmark.json`. Runtime is machine-dependent. The configuration includes `large_scale_record_count` as a planning value; increase `record_count` deliberately to test larger volumes. SQLite is suitable for this educational benchmark, but multi-million-row production workloads should be tested on the intended database engine and hardware.

## Design notes and trade-offs
- Normalised tables reduce duplication but require joins.
- Indexes on foreign/join keys can improve lookups at the cost of storage and write overhead.
- INNER JOIN excludes unmatched records; LEFT OUTER JOIN preserves left-side records.
- SQLite is lightweight and reproducible, but it is not a substitute for benchmarking PostgreSQL/MySQL/SQL Server at multi-million scale.
- Pandas loads query results into memory; production pipelines should paginate or aggregate in SQL for large exports.

## Input validation and error handling
Record count must be a positive integer. Database constraints enforce primary keys, foreign keys, nonnegative price and stock, and valid rating bounds. SQLite connection is closed in a finally block.

## One-command run
After environment setup, execute `python run.py`.
