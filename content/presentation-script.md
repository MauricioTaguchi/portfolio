# Two sales share an ID. Which one counts?

Maurício Taguchi

## 1. Two sales share an ID. Which one counts?

Two rows in this sample share the code 0002. One lists a sale of R$59.90 on October 2. The other lists R$80.00 on October 3. Would you keep the first row, the last row or both? I’d start by checking what each choice does to the total.

## 2. A R$20.10 difference in three rows

I’m using just the first three orders. If I select only sale_id as the duplicate key and keep the first occurrence, I get R$209.90. Reversing the order of the rows first gives me R$230.00. If I compare all the columns, the two dates and amounts differ, so both rows stay in the file.

## 3. Rules for the paid orders file

The header has to match these three names in this order. I read IDs as text so that 0002 stays distinct from 2. For the amount, I check the format first and pass the text to Decimal. The example uses Brazilian reais.

Python references
https://docs.python.org/3/library/csv.html
https://docs.python.org/3/library/decimal.html

## 4. The six rows in sales_invalid.csv

The two entries for 0002 account for two warnings. Farther down, February 30 is impossible, one amount is missing and the last amount is negative. I’d check whether the last row belongs in a separate file of refunds.

## 5. Running the validator

Extract technical-examples.zip and open a terminal in csv-validation. Replace python with py or python3 if you use one of those commands to start Python. The first command runs 39 CSV tests. The next two check the sample files. Open report.json to see the five warnings. The output file must be new. If it already exists, Python refuses to overwrite it.

Python file modes
https://docs.python.org/3/library/functions.html#open

## 6. What the exit codes mean

With exit code 1, look at complete in the JSON. In this example it’s true because the validator read all six records. The file still fails the rules. With code 2, read the error message. The input might be missing or the report name might already be in use.

## 7. An extra column changes the result

To reproduce this, put the header and the two rows for 0002 in a separate CSV. Run the validator and look for two duplicate_id warnings. Now append ,extra to the second row for 0002 and try again. This time I get one column_count warning. The validator skips that row before counting IDs, so the other row has no match. The file still fails validation.

## 8. What I’d check against the orders

I’d ask for the original receipts and the history of changes to order 0002. Filling an empty amount with zero would change the report, and converting a refund to a positive sale would inflate revenue. I’d keep this batch out of the dashboard until I could explain the entries.

## 9. What if the two IDs differ?

The duplicate warnings disappear, but the invalid date, blank amount and negative amount remain. If you repeat the exercise with a real export, look up both transactions first. The test tells you how the rule works. The original order history tells you which values belong in the report.

## 10. The sales file and the Python checks

You can download the sample files and run both Python examples in one command. The exercise sheet also includes a smaller file that isolates the effect of the extra column. Before using a new sales export, I’d ask whether a row represents an order or an item in an order. An ID can legitimately repeat in a file of line items.

https://mauriciotaguchi.com.br/blog/reproduce.html#downloads
