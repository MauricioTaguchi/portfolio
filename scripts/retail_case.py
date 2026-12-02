"""Render the December 2025 IBGE release snapshot as an accessible paired-dot plot."""
import csv
from decimal import Decimal
from html import escape

SOURCE = "https://ftp.ibge.gov.br/Comercio_e_Servicos/Pesquisa_Mensal_de_Comercio/Fasciculo_Indicadores_IBGE/2025/pmc_202512caderno.pdf"
METHOD = "https://github.com/MauricioTaguchi/data-analytics-platform/blob/main/docs/IBGE_RETAIL_CASE.md"
SECTORS = {
    1: "Fuels and lubricants",
    2: "Supermarkets, food, beverages and tobacco",
    3: "Textiles, clothing and footwear",
    4: "Furniture and appliances",
    5: "Pharmaceuticals, medical goods and cosmetics",
    6: "Books, newspapers, magazines and stationery",
    7: "Office, computing and communications equipment",
    8: "Other personal and household goods",
}


def position(value):
    # All rows share the same linear domain, from -2% to +10%.
    if not -2 <= value <= 10:
        raise ValueError("A value lies outside the displayed chart domain.")
    return f"{(value + 2) * 100 / 12:.3f}%"


def signed(value):
    return f"{value:+.1f}%".replace("-", "−")


def retail_body(snapshot):
    with snapshot.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    if (len(rows) != len(SECTORS) or {int(row["activity_id"]) for row in rows} != set(SECTORS)
            or any((row["country"], row["year"], row["comparison_year"]) != ("Brazil", "2025", "2024") for row in rows)):
        raise ValueError("Expected one row per Brazilian retail activity for 2025 versus 2024.")
    table_rows = []
    reversals = []
    for row in rows:
        activity = int(row["activity_id"])
        revenue = Decimal(row["nominal_revenue_change_pct"])
        volume = Decimal(row["sales_volume_change_pct"])
        if revenue - volume != Decimal(row["gap_pp"]):
            raise ValueError(f"Incorrect percentage-point gap for activity {activity}.")
        focus = revenue > 0 > volume
        if focus:
            reversals.append((activity, revenue, volume))
        table_rows.append(f"""
          <tr{' class="retail-focus"' if focus else ''}>
            <th scope="row">{escape(SECTORS[activity])}</th>
            <td class="plot-cell" aria-hidden="true"><div class="track" style="--nom:{position(revenue)};--vol:{position(volume)}">
              <i class="join"></i><i class="dot nominal"></i><i class="dot volume"></i></div></td>
            <td>{signed(revenue)}</td><td>{signed(volume)}</td>
          </tr>""")
    if reversals != [(6, Decimal("4.8"), Decimal("-0.9"))]:
        raise ValueError("The snapshot no longer supports the editorial finding.")
    return f"""
    <div class="retail-report">
      <div class="eyebrow">BRAZIL · RETAIL TRADE · 2025</div>
      <h1>Where did retail revenue rise as sales volume fell?</h1>
      <p class="lead">Books, newspapers, magazines and stationery was the only one of Brazil’s eight retail segments with this pattern.
      Nominal revenue rose <strong>4.8%</strong> while sales volume fell <strong>0.9%</strong> compared with 2024.</p>
      <div class="actions"><a class="button" href="/demos/dataflow/?case=brazil-retail">Explore the eight sectors in DataFlow</a></div>
      <figure aria-labelledby="retail-figure-title">
        <figcaption><h2 id="retail-figure-title">Revenue and volume by retail segment</h2>
          <p>Brazil · January–December 2025 compared with January–December 2024 · change (%)</p></figcaption>
        <div class="retail-legend" aria-hidden="true"><span><i class="key nominal"></i>Nominal revenue</span><span><i class="key volume"></i>Sales volume</span></div>
        <table><caption class="sr-retail">Annual change by activity. The highlighted row has rising revenue and falling volume.</caption>
          <thead><tr><th scope="col">Segment</th><th aria-hidden="true" class="plot-cell"><div class="axis"><span>−2%</span><span>0</span><span>+10%</span></div></th>
          <th scope="col">Nominal revenue</th><th scope="col">Sales volume</th></tr></thead>
          <tbody>{''.join(table_rows)}</tbody></table>
        <p class="retail-source">Figures from <a href="{SOURCE}#page=29">IBGE Monthly Survey of Trade, table 1</a> (volume) and <a href="{SOURCE}#page=46">table 6</a> (revenue). December 2025 release.</p>
      </figure>
      <h2>What I would investigate</h2>
      <p>A bookseller using this national figure to plan stock could mistake revenue growth for stronger demand.
      Before expanding orders, I would compare units sold and realized prices for the same titles in the same stores, then look separately at new titles and the mix of stationery sales. That would help decide which products merit a larger order.</p>
      <h2>How to read the difference</h2>
      <p>The two annual rates for books and stationery differ by <strong>5.7 percentage points</strong>. IBGE’s volume index adjusts sales for price changes. These sector aggregates neither count individual books sold nor identify the contributions of prices, product mix or individual retailers.</p>
      <p>I compared the January–December columns of the two national tables, matching the eight main retail activities by their IBGE codes. Subcategories and the extra activities in the expanded retail index are excluded. The CSV preserves the Portuguese activity names and the values as published.</p>
      <div class="actions"><a class="button" href="data/ibge-retail-2025.csv" download>Download the eight-sector CSV</a>
      <a href="{METHOD}">Reproduce the analysis</a></div>
    </div>"""
