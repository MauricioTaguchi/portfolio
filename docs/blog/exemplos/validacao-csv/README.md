# Sales CSV validation

The sample files contain synthetic sales in Brazilian reais. Use Python 3.11 or later. The validator and tests use only the standard library.

## Run both files

Open a terminal here. On Windows, use `py` if that is your Python launcher.

```sh
python -B -m unittest -v
python -B validate_sales.py sales_valid.csv
python -B validate_sales.py sales_invalid.csv --output report.json
```

The first file passes with exit code 0. The second returns 1. Look for five diagnostics across six sales in `report.json`. Two refer to sale `0002`. The other three flag an impossible date, an empty amount and a negative amount. Exit code 2 indicates an input, configuration or output error.

## Try the duplicate check

Make a copy of the invalid CSV. Add `,extra` at the end of the row for sale `0002` dated October 3 and run the validator with a new report name. You should now see four diagnostics. The row with four fields gets one `column_count` issue and skips the ID check, so the two `duplicate_id` issues disappear. The file still fails validation.

## File format

The header must be `sale_id,date,amount_brl`, in that order. A sale needs a unique nonempty text ID, a calendar date in `YYYY-MM-DD` format and a positive decimal amount with up to two fractional digits. These sales are paid orders. Refunds need their own rule.

The validator trims surrounding spaces during the check and preserves leading zeroes in IDs. Leave out currency symbols, thousands separators and scientific notation. For an export with semicolons between fields and commas in amounts, use the following options.

```sh
python -B validate_sales.py sales.csv --delimiter ";" --decimal-separator ","
```

## Read the report

- `record` starts at 1 after the header. A header issue or an empty dataset gets 0.
- `line_end` gives the last physical line of each record. A quoted field can span multiple lines.
- `records_checked` counts the data rows inspected. Check `complete` first. A parsing error or a record limit can stop the run early.
- `valid` is true only when the check finishes without issues.

IDs stay in memory. The command accepts files up to 10 MiB and 100,000 records. It checks size before reading, so use a stable copy. Diagnostics contain positions and field names without the original data.

## Saving and testing

Use a fresh path for each report. Exclusive creation protects existing files, symbolic links and hard links. An interruption during writing can leave a partial report. Check the command's exit code before using the JSON.

The suite includes 31 validation tests and eight output tests. Systems that restrict file links can skip the corresponding tests.

[Python CSV reader](https://docs.python.org/3/library/csv.html) · [Decimal arithmetic](https://docs.python.org/3/library/decimal.html)
