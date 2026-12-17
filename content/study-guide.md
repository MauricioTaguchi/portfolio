# Reading a sales validation report

Maurício Taguchi

The validator flags five problems in six sales records. Two records share the ID 0002, but their dates and amounts differ.

## Where to start

Download the [Python examples](https://mauriciotaguchi.com.br/blog/downloads/technical-examples.zip), extract them and open a terminal in the `csv-validation` directory. Use Python 3.11 or later. If needed, replace `python` with `py` on Windows or `python3` on macOS or Linux.

```sh
python -B validate_sales.py sales_invalid.csv --output report.json
```

The program prints the JSON and writes the same text to `report.json`. It returns exit code 1 for this file. If the report already exists, choose another name.

## Why the report starts with a date problem

The validator checks individual records as it reads the file. It waits until the end to count repeated IDs. That puts the two duplicate warnings last, even though they refer to records 2 and 3.

- Record 4 has `invalid_date`. February 30 looks like a date in the expected format, but it does not exist.
- Record 5 has `required`. The amount is empty. I’d check the invoice before calculating an average.
- Record 6 has `non_positive`. This file covers paid sales. A refund would need a separate rule.
- Records 2 and 3 each have `duplicate_id`. The dates differ, and the second amount is R$20.10 higher.

The report gives record numbers and field names. The original values stay in the CSV.

## How to find a record

Record 1 is the first sale after the header. Record 0 refers to the file as a whole, for instance an incorrect header. The field `line_end` tells you the final physical line of the record. A quoted field can span several lines, so record and line numbers can drift apart.

If a row contains the wrong number of fields, the validator reports `column_count` and skips the rest of that row. Its ID never enters the duplicate count. The [exercise sheet](https://mauriciotaguchi.com.br/blog/downloads/learning-plan.md) lets you reproduce that case with two rows.

## Can I use the file?

Check `complete` first. A value of `false` means the validator could not finish the inspection. In this sample, `complete` is true and `valid` is false. The validator finished reading the file and found problems.

The program returns 0 when the file passes, 1 when the data fails a rule or the inspection is incomplete, and 2 when it encounters an operational problem such as an unavailable input file or an existing report path. If a write stops halfway through, the file may contain only part of the JSON.

## Rules for this export

The header must be `sale_id,date,amount_brl`, in that order. The reader trims outer whitespace and keeps the order ID as text. It checks that the date exists and uses YYYY-MM-DD. Each paid order needs a positive amount with at most two decimal places. The command accepts files up to 10 MiB and checks up to 100,000 records.

For an export that uses semicolons between fields and a decimal comma, specify both settings.

```sh
python -B validate_sales.py sales.csv --delimiter ";" --decimal-separator ","
```

## What would settle the question about 0002?

I’d compare the order history with the two rows. If someone corrected the price on October 3, I’d ask which entry the monthly report should include. If the rows represent different orders, I’d ask why they share an ID. The [walkthrough](https://mauriciotaguchi.com.br/blog/csv-validation.html) shows how this choice changes the total.
