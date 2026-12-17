# Questions about the portfolio data

## What does one row represent?

In the [income lab](income-lab/README.md), one row represents a Brazilian federal unit in a particular quarter. I expect 27 distinct units in each of 20 quarters. I check both the row count and the distinct state codes. A repeated state and a missing one can cancel each other out in a row count.

## What does the regional mean measure?

The dashboard gives each federal unit the same weight. For the Southeast, it averages four state figures. It answers a question about the states. Estimating the income of a typical worker in the region would require information about the worker population and survey weights.

## How do I compare quarters when the series has gaps?

The [exact_yoy query](income-lab/queries.sql) matches the same state code and quarter number one year earlier. A left join keeps the current observation if there’s no match. The percentage stays null if the earlier value is missing or zero. A zero percent change would mean both observations were available and equal.

## How do I decide whether to remove a row?

In the [sales sample](https://mauriciotaguchi.com.br/case-studies/dataflow.html), both copies of the chair order match in every field. In the [CSV example](https://mauriciotaguchi.com.br/blog/csv-validation.html), the amounts and dates differ even though the sales share an ID. I’d check the order history before choosing which line belongs in the report.

## How does the same issue show up in payments?

Two deposits for R$240 can correspond to different invoices. In the [reconciliation demo](https://mauriciotaguchi.com.br/demos/reconciliation/?lang=en), I match them by invoice ID and amount. A payment with no reference stays in the review queue. Someone with access to the original records needs to confirm which invoice it belongs to.

[Walk through the income and sales examples](demonstration-script.md)
