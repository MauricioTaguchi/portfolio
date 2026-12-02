"""Render annual and monthly retail comparisons from their respective IBGE snapshots."""
import csv
from decimal import Decimal
from html import escape
from math import ceil, floor

from retail_copy import EDITIONS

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


def signed(value, language):
    label = f"{value:+.1f}%".replace("-", "−")
    return label.replace(".", ",") if language == "pt-BR" else label


MONTHLY_FILE = "ibge-books-monthly-2025.csv"


def monthly_figure(path, language="en"):
    copy = EDITIONS[language]
    months = copy["months"]
    with path.open(encoding="utf-8", newline="") as source:
        records = list(csv.DictReader(source))
    if [row["month"] for row in records] != [f"2025-{n:02d}" for n in range(1, 13)]:
        raise ValueError("Expected all twelve calendar months of 2025 in order.")

    rates = [(Decimal(row["nominal_revenue_change_pct"]), Decimal(row["sales_volume_change_pct"]))
             for row in records]
    if any(not value.is_finite() for pair in rates for value in pair):
        raise ValueError("Every monthly observation must include two finite rates.")
    values = [value for pair in rates for value in pair]
    low = min(-5, 5 * floor(min(values) / 5))
    high = max(5, 5 * ceil(max(values) / 5))
    # Use equal-width month slots and one scale for both series.
    def y(value):
        return float(100 * (high - value) / (high - low))

    grid, ticks = [], []
    for tick in range(low, high + 1, 5):
        top = y(tick)
        rule = "zero" if tick == 0 else "grid"
        grid.append(f'<line class="{rule}" x1="0" x2="120" y1="{top:.2f}" y2="{top:.2f}"/>')
        label = f"{tick:+d}%".replace("-", "−") if tick else "0%"
        ticks.append(f'<span style="top:{top:.2f}%">{label}</span>')

    series = {"revenue": [], "volume": []}
    bands, markers, table = [], [], []
    matches = []
    for index, (revenue, volume) in enumerate(rates):
        month = months[index]
        match = revenue > 0 and volume < 0
        if match:
            matches.append(index)
            bands.append(f'<rect class="month-band" x="{10 * index}" y="0" width="10" height="100"/>')
        x = 10 * index + 5
        for key, rate in (("revenue", revenue), ("volume", volume)):
            top = y(rate)
            series[key].append(f"{x},{top:.2f}")
            # A zero-length round-capped stroke stays circular as the chart resizes.
            markers.append(f'<path class="month-dot monthly-{key}" d="M{x},{top:.2f}h0"/>')
        row_class = ' class="retail-focus"' if match else ""
        table.append(f'<tr{row_class}><th scope="row">{month}</th><td>{signed(revenue, language)}</td>'
                     f'<td>{signed(volume, language)}</td><td>{copy["yes"] if match else copy["no"]}</td></tr>')

    lines = [f'<polyline class="series-line monthly-{key}" points="{" ".join(points)}"/>'
             for key, points in series.items()]
    months_axis = "".join(f"<span>{month[:3]}</span>" for month in months)
    if matches != [0, 1, 3, 5, 8, 11]:
        raise ValueError("The monthly extract no longer supports the published interpretation.")
    names = [months[index] for index in matches]
    match_text = ", ".join(names[:-1]) + copy["join_last"] + names[-1]
    finding = copy["monthly_finding"].format(count=len(matches), months=match_text)
    return f"""
      <figure class="monthly-figure" aria-labelledby="retail-monthly-title">
        <figcaption><h2 id="retail-monthly-title">{copy['monthly_title']}</h2>
          <p>{copy['monthly_period']}</p></figcaption>
        <p class="monthly-finding">{finding}</p>
        <div class="retail-legend monthly-legend" aria-hidden="true">
          <span><i class="revenue-line"></i>{copy['revenue']}</span><span><i class="volume-line"></i>{copy['volume']}</span>
          <span><i class="match-key"></i>{copy['match']}</span></div>
        <div class="monthly-chart">
          <div class="monthly-y" aria-hidden="true">{''.join(ticks)}</div>
          <svg viewBox="0 0 120 100" preserveAspectRatio="none" role="img" aria-labelledby="monthly-chart-name monthly-chart-desc">
            <title id="monthly-chart-name">{copy['chart_title']}</title>
            <desc id="monthly-chart-desc">{copy['chart_desc']}</desc>
            {''.join(bands)}{''.join(grid)}{''.join(lines)}{''.join(markers)}
          </svg>
          <div class="monthly-x" aria-hidden="true">{months_axis}</div>
        </div>
        <details class="monthly-values">
          <summary>{copy['monthly_details']}</summary>
          <table><caption class="sr-retail">{copy['monthly_caption']}</caption>
            <thead><tr><th scope="col">{copy['month_column']}</th><th scope="col">{copy['revenue']}</th><th scope="col">{copy['volume']}</th>
            <th scope="col">{copy['match']}</th></tr></thead><tbody>{''.join(table)}</tbody></table>
        </details>
        <p class="retail-source">{copy['monthly_source']} · <a href="data/{MONTHLY_FILE}" download>{copy['monthly_download']}</a></p>
      </figure>"""


def retail_body(snapshot, language="en"):
    copy = EDITIONS[language]
    demo_url = "/demos/dataflow/?case=brazil-retail"
    if language == "pt-BR":
        demo_url += "&amp;lang=pt-BR"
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
        label = row["activity_pt"] if language == "pt-BR" else SECTORS[activity]
        table_rows.append(f"""
          <tr{' class="retail-focus"' if focus else ''}>
            <th scope="row">{escape(label)}</th>
            <td class="plot-cell" aria-hidden="true"><div class="track" style="--nom:{position(revenue)};--vol:{position(volume)}">
              <i class="join"></i><i class="dot nominal"></i><i class="dot volume"></i></div></td>
            <td>{signed(revenue, language)}</td><td>{signed(volume, language)}</td>
          </tr>""")
    if reversals != [(6, Decimal("4.8"), Decimal("-0.9"))]:
        raise ValueError("The snapshot no longer supports the editorial finding.")
    return f"""
    <div class="retail-report">
      <div class="eyebrow">{copy['eyebrow']}</div>
      <h1>{copy['question']}</h1>
      <p class="lead">{copy['lead']}</p>
      <p>{copy['contribution']}</p>
      <div class="actions"><a class="button" href="{demo_url}">{copy['demo']}</a></div>
      <figure aria-labelledby="retail-figure-title">
        <figcaption><h2 id="retail-figure-title">{copy['annual_title']}</h2>
          <p>{copy['annual_period']}</p></figcaption>
        <p class="retail-benchmark">{copy['national']}</p>
        <div class="retail-legend" aria-hidden="true"><span><i class="key nominal"></i>{copy['revenue']}</span><span><i class="key volume"></i>{copy['volume']}</span></div>
        <table><caption class="sr-retail">{copy['annual_caption']}</caption>
          <thead><tr><th scope="col">{copy['segment']}</th><th aria-hidden="true" class="plot-cell"><div class="axis"><span>−2%</span><span>0</span><span>+10%</span></div></th>
          <th scope="col">{copy['revenue']}</th><th scope="col">{copy['volume']}</th></tr></thead>
          <tbody>{''.join(table_rows)}</tbody></table>
        <p class="retail-source">{copy['annual_source'].format(source=SOURCE)}</p>
      </figure>
{monthly_figure(snapshot.with_name(MONTHLY_FILE), language)}
      <h2>{copy['next_title']}</h2>
      <p>{copy['next_finding']}</p>
      <p>{copy['next_action']}</p>
      <h2>{copy['method_title']}</h2>
      <p>{copy['method_gap']}</p>
      <p>{copy['method_scope']}</p>
      <div class="actions"><a class="button" href="data/ibge-retail-2025.csv" download>{copy['annual_download']}</a>
      <a href="{METHOD}">{copy['reproduce']}</a></div>
    </div>"""
