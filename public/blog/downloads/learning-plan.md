# Two ways to make a duplicate warning disappear

A sales file has two rows with the same ID. A change to one character can make both warnings disappear. Try these experiments with the synthetic orders in [the examples ZIP](https://mauriciotaguchi.com.br/blog/downloads/technical-examples.zip).

## How much does the order of the rows matter?

Use just the first three sales in `csv-validation/sales_invalid.csv`. Work on a copy and import the ID column as text.

```csv
sale_id,date,amount_brl
0001,2026-10-01,150.00
0002,2026-10-02,59.90
0002,2026-10-03,80.00
```

Select only `sale_id` as the key when you remove duplicates. Keep the first occurrence of each ID and add up the amounts. Start again with the original three rows, reverse their order and repeat the calculation.

The first total is R$209.90 and the second is R$230.00. If you get R$289.90 both times, check the columns you selected. The two rows for 0002 differ in both date and amount. Comparing all three fields keeps both sales.

## What happens if I change the ID?

Make another copy of the full six-record file in the same folder and name it `changed-id.csv`. Change the second 0002 to 0003. From the `csv-validation` folder, run the following commands with Python 3.11 or later. Use `py` on Windows or `python3` on macOS or Linux if needed.

```sh
python -B validate_sales.py sales_invalid.csv
python -B validate_sales.py changed-id.csv
```

The warning count drops from five to three. Both duplicate warnings disappear. The date on order 0004 still fails, order 0005 still lacks an amount and order 0006 still has a negative amount.

A real change of ID would require a record of two separate orders. If someone corrected a price on an existing order, assigning a new ID could double the sale count.

## What happens if I keep both IDs and add a field?

Save these lines in `two-orders.csv` in the same folder.

```csv
sale_id,date,amount_brl
0002,2026-10-02,59.90
0002,2026-10-03,80.00
```

Run `python -B validate_sales.py two-orders.csv`. You should see two `duplicate_id` warnings.

Append `,extra` to the last line so it reads `0002,2026-10-03,80.00,extra`. Run the command again. Now the only warning is `column_count`. The validator checks the number of fields before it counts IDs. The last row has four fields, so only the first occurrence reaches the duplicate check.

Both versions of this small file return exit code 1. The absence of a duplicate warning in the second result tells you which rows the validator compared.

## One question to take back to the source

Does each row in the export represent a whole order or a single item? A customer who orders two items could legitimately appear twice under the same order ID. In that case, look for an item number before choosing a key.
