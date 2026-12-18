# Two numbers worth checking

I’m Maurício Taguchi, a data analyst in São Paulo. Here are two cases where I wanted to know why a figure had changed. In the first, I checked the date of the data release. In the second, I checked which rows contributed to the total.

## Did the income gap change?

Open the [August extract](https://mauriciotaguchi.com.br/demos/income/?lang=en&edition=2026q1) for the first quarter of 2026. The average monthly earnings shown for the Federal District are R$6,720. For Maranhão they’re R$2,240. Subtracting one from the other gives a difference of R$4,480.

Now open the [December extract for the same quarter](https://mauriciotaguchi.com.br/demos/income/?lang=en&quarter=202601). The numbers are R$6,881 and R$2,317. The gap comes to R$4,564, an increase of R$84 in the reported difference.

Both files cover January through March. The December figures are R$161 higher for the Federal District and R$77 higher for Maranhão. That accounts for the R$84 difference. The files don’t identify the price base, so I can’t tell from them why the estimates differ. I keep the August extract with the Power BI report and label the December data separately. For a year-over-year comparison, I select both quarters from the same release.

[View the Power BI checks](https://mauriciotaguchi.com.br/case-studies/brazil-income.html#power-bi-validation) · [Inspect the SQL](income-lab/queries.sql)

## Which channel sold more?

Open the [DataFlow sales example](https://mauriciotaguchi.com.br/demos/dataflow/?lang=en&case=sales-replay). There are five rows of synthetic sales data. Retail initially leads. The chair order, 100002, appears twice with the same details. The two monitors also have the same price, but their order numbers differ.

Remove the duplicate chair order. Four rows remain. The two monitor orders add up to R$1,398.00 online, compared with R$899.90 in the store. Online now leads by R$498.10. The keyboard still has no recorded price, so the comparison covers only orders with amounts.

Choose **Undo last change** to restore the five rows. This replay runs in the browser. The [revision example](https://mauriciotaguchi.com.br/blog/data-revisions.html) explores what happens if a confirmation gets lost and the same request arrives a second time.
