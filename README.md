# Profit Trace

How can sales grow while net profit falls? Profit Trace uses Python to compare revenue, costs, and profit in PTT's 2021 and 2022 consolidated financial statements. The project starts with eight values recorded in a CSV, each with a link and page number for the original statement.

## Run the comparison

From the repository directory, run the following command. The script uses Python 3 and its standard library.

```sh
python compare.py
```

Sales and service income rose **49.07%**, gross profit rose **22.28%**, gross margin fell **3.00 percentage points**, and net profit attributable to PTT shareholders fell **15.86%**. The CSV stores amounts in whole baht. The script converts them to millions of baht and rounds them for display.

## Trace a value back to the statement

1. Open [`data/financial_values.csv`](data/financial_values.csv) and find the `sales_revenue` row for the period ending `2022-12-31`.
2. Follow `source_url` to the **Statement of Income**, printed page 4. Find **Sales and service income** under **Consolidated financial statements** for 2022. The amount is **3,367,202,701,454 baht**. [PTT's 2022 financial statements](https://ptt.listedcompany.com/misc/FS/2022/20230217-ptt-fs-fy2022-en.pdf)
3. In [`compare.py`](compare.py), read `read_values()` to see how the script groups CSV rows by period. Then read `gross_margin()` to follow the calculation `gross profit ÷ sales and service income × 100`.

## Import the data into SQLite

```sh
python import_data.py
```

The importer writes the eight values and their source references to `data/profit_trace.sqlite3`. Rerun it to update existing records from the CSV.

## Run the web app

From the repository directory, run these commands in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe import_data.py
.\.venv\Scripts\python.exe -m flask --app app run
```

Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/) to see PTT's 2022 sales revenue and a link to the original financial statement.

## Next steps

Use Flask to display the comparison and link the net profit row to management's explanation. Start with a manually selected paragraph, then add keyword search and embeddings. [PTT's 2022 Management Discussion and Analysis, page 3](https://ptt.listedcompany.com/misc/mdna/20230217-ptt-mdna-fy2022-th.pdf#page=3)
