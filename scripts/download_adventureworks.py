"""Download the sales slice of AdventureWorks (OLTP) and convert it to CSV with headers.

Source: Microsoft sql-server-samples (MIT license),
https://github.com/microsoft/sql-server-samples/tree/master/samples/databases/adventure-works

The OLTP install script ships headerless, tab- or "+|"-delimited files. This script reads
the column names from ``instawdb.sql``, drops the columns that are not plain values
(XML, geography, hierarchyid) and writes snake_case CSVs to
``test_data/adventureworks_sales/`` (kept out of git).

Usage (from the repository root):

    uv run --frozen python scripts/download_adventureworks.py
"""

from __future__ import annotations

import csv
import re
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/microsoft/sql-server-samples/master/samples/databases/adventure-works"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "test_data" / "adventureworks_sales"

# Sales slice: the OLTP tables behind FactInternetSales, FactResellerSales and
# FactCurrencyRate in AdventureWorksDW.
TABLES = [
    "SalesOrderHeader",
    "SalesOrderDetail",
    "Customer",
    "Person",
    "Store",
    "SalesPerson",
    "SalesTerritory",
    "SpecialOffer",
    "Product",
    "ProductSubcategory",
    "ProductCategory",
    "Currency",
    "CurrencyRate",
]
DROP_TYPES = {"XML", "geography", "hierarchyid"}
RENAME = {"group": "territory_group"}  # "group" is a reserved SQL word


def snake(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    name = name.lower()
    return RENAME.get(name, name)


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def table_specs(script: str) -> dict[str, tuple[list[tuple[str, str]], str, str]]:
    columns: dict[str, list[tuple[str, str]]] = {}
    for match in re.finditer(r"CREATE TABLE \[(\w+)\]\.\[(\w+)\]\((.*?)\n\) ON", script, re.S):
        columns[match.group(2)] = re.findall(r"^\s*\[(\w+)\] \[?([\w\.]+)", match.group(3), re.M)
    specs = {}
    for match in re.finditer(r"BULK INSERT \[\w+\]\.\[(\w+)\] FROM .*?WITH\s*\((.*?)\);", script, re.S):
        options = match.group(2)
        field = re.search(r"FIELDTERMINATOR\s*=\s*'([^']*)'", options).group(1)
        row = re.search(r"ROWTERMINATOR\s*=\s*'([^']*)'", options).group(1)
        field = "\t" if field == "\\t" else field
        row = "\n" if row in {"\\n", "0x0a"} else row.replace("\\n", "\n")
        specs[match.group(1)] = (columns[match.group(1)], field, row)
    return specs


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    script = fetch(f"{BASE}/oltp-install-script/instawdb.sql").decode("utf-8-sig").replace("\r", "")
    specs = table_specs(script)
    for table in TABLES:
        columns, field_sep, row_sep = specs[table]
        raw = fetch(f"{BASE}/oltp-install-script/{table}.csv")
        text = raw.decode("utf-16") if raw[:2] in {b"\xff\xfe", b"\xfe\xff"} else raw.decode("utf-8-sig")
        text = text.replace("\r", "")
        rows = [r for r in text.split(row_sep) if r.strip()]
        keep = [i for i, (_, kind) in enumerate(columns) if kind not in DROP_TYPES]
        header = [snake(columns[i][0]) for i in keep]
        out_path = OUT / f"{snake(table)}.csv"
        with out_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            for row in rows:
                values = row.split(field_sep)
                if len(values) != len(columns):
                    raise SystemExit(f"{table}: {len(values)} campos, esperados {len(columns)}")
                writer.writerow([values[i] for i in keep])
        print(f"{out_path.relative_to(ROOT)}: {len(rows)} linhas, {len(header)} colunas")


if __name__ == "__main__":
    main()
