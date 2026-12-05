import csv
from decimal import Decimal
from pathlib import Path


DATA_FILE = Path(__file__).parent / "data" / "financial_values.csv"
MILLION = Decimal(1_000_000)
METRICS = {
    "sales_revenue": "Sales and service income",
    "cost_of_sales": "Cost of sales and services",
    "gross_profit": "Gross profit",
    "net_profit_parent": "Net profit (parent holders)",
}


def read_values(path):
    values_by_period = {}
    tickers = set()

    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if row["unit"] != "THB" or row["statement_scope"] != "consolidated":
                raise ValueError("Expected consolidated figures in THB.")

            tickers.add(row["ticker"])
            period = (row["period_start"], row["period_end"])
            values = values_by_period.setdefault(period, {})
            metric = row["metric"]
            if metric in values:
                raise ValueError(f"Duplicate {metric} for {period[1]}.")
            values[metric] = int(row["value"])

    if len(tickers) != 1 or len(values_by_period) != 2:
        raise ValueError("Expected one company and two fiscal periods.")

    for (_, period_end), values in values_by_period.items():
        if values.keys() != METRICS.keys():
            raise ValueError(f"Expected all four metrics for {period_end}.")
        if values["sales_revenue"] - values["cost_of_sales"] != values["gross_profit"]:
            raise ValueError(f"Gross profit does not reconcile for {period_end}.")

    return tickers.pop(), values_by_period


def percent_change(previous, current):
    if previous <= 0 or current < 0:
        return "n/a"
    return f"{Decimal(current - previous) / previous * 100:+.2f}%"


def gross_margin(values):
    revenue = values["sales_revenue"]
    if revenue == 0:
        return None
    return Decimal(values["gross_profit"]) / revenue * 100


def main():
    ticker, values_by_period = read_values(DATA_FILE)
    previous_period, current_period = sorted(values_by_period)
    previous_end, current_end = previous_period[1], current_period[1]
    previous, current = values_by_period[previous_period], values_by_period[current_period]

    print(f"{ticker} | Consolidated | Money values in THB million")
    print(f"{'Metric':30} {previous_end:>14} {current_end:>14} {'Change':>14} {'Change %':>10}")
    for metric, label in METRICS.items():
        before, after = previous[metric], current[metric]
        print(
            f"{label:30} {before / MILLION:>14,.2f} {after / MILLION:>14,.2f} "
            f"{(after - before) / MILLION:>+14,.2f} {percent_change(before, after):>10}"
        )

    before_margin, after_margin = gross_margin(previous), gross_margin(current)
    before_display = f"{before_margin:.2f}%" if before_margin is not None else "n/a"
    after_display = f"{after_margin:.2f}%" if after_margin is not None else "n/a"
    margin_change = "n/a"
    if before_margin is not None and after_margin is not None:
        margin_change = f"{after_margin - before_margin:+.2f} pp"
    print(f"{'Gross margin':30} {before_display:>14} {after_display:>14} {margin_change:>14}")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError) as error:
        raise SystemExit(f"Could not compare financial statements: {error}") from error
