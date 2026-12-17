'use strict';
(() => {
  const initialFilters = new URLSearchParams(location.search);
  const archive = initialFilters.get('edition') === '2026q1';
  const rows = archive ? window.INCOME_DATA : window.INCOME_REVISED;
  const languages = window.INCOME_LANGUAGES;
  const preferenceKey = 'portfolio-language-v1';
  const $ = id => document.getElementById(id);
  const quarters = [...new Set(rows.map(row => row.quarter_code))].sort();
  const otherQuarters = new Set((archive ? window.INCOME_REVISED : window.INCOME_DATA).map(row => row.quarter_code));
  let quarterPinned = quarters.includes(initialFilters.get('quarter'));
  const states = [...new Map(rows.map(row => [row.state_code, row])).values()];
  const regionCodes = [...new Set(rows.map(row => row.region))];
  const lookup = new Map(rows.map(row => [`${row.quarter_code}:${row.state_code}`, row]));
  const copyElements = document.querySelectorAll('[data-copy]');
  const labelElements = document.querySelectorAll('[data-label]');
  const english = Object.fromEntries([
    ...Array.from(copyElements, node => [node.dataset.copy, node.textContent]),
    ...Array.from(labelElements, node => [node.dataset.label, node.getAttribute('aria-label')]),
  ]);
  let strings;
  let number;
  let integer;
  const unitName = row => strings.unitNames[row.state_code] || row.state;
  const regionName = code => strings.regionNames[code] || code;
  const period = code => strings.period(code.slice(0, 4), Number(code.slice(4)));
  const percent = value => value === null ? strings.unavailable : `${value >= 0 ? '+' : ''}${number.format(value)}%`;
  const mean = values => values.length ? values.reduce((sum, row) => sum + row.income_real_brl, 0) / values.length : null;
  const prior = row => lookup.get(`${(row.year - 1) * 100 + row.quarter_number}:${row.state_code}`);
  function yearChange(row) {
    const previous = prior(row);
    return previous?.income_real_brl ? (row.income_real_brl / previous.income_real_brl - 1) * 100 : null;
  }
  function option(value, text) {
    const element = document.createElement('option');
    element.value = value;
    element.textContent = text;
    return element;
  }
  function rebuildStates(previous = $('state').value) {
    const state = $('state');
    const displayed = states.filter(row => !$('region').value || row.region === $('region').value);
    displayed.sort((a, b) => unitName(a).localeCompare(unitName(b), strings.locale));
    state.replaceChildren(option('', strings.allUnits), ...displayed.map(row => option(row.state_code, unitName(row))));
    if (displayed.some(row => String(row.state_code) === previous)) state.value = previous;
  }
  function selected(row) {
    return (!$('region').value || row.region === $('region').value) &&
      (!$('state').value || String(row.state_code) === $('state').value);
  }
  function svgElement(tag, attrs, text) {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
    if (text !== undefined) node.textContent = text;
    return node;
  }
  function trend() {
    const svg = $('trend');
    svg.replaceChildren(svgElement('title', {id: 'trend-title'}, strings.chartTitle(quarters.length)));
    const series = quarters.map(q => mean(rows.filter(row => row.quarter_code === q && selected(row))));
    const max = Math.ceil(Math.max(...series) / 1000) * 1000;
    const ink = 'var(--muted)';
    for (let j = 0; j <= 4; j++) {
      const y = 230 - j * 50;
      svg.append(svgElement('line', {x1: 62, x2: 480, y1: y, y2: y, stroke: 'var(--line)'}));
      svg.append(svgElement('text', {x: 54, y: y + 4, 'text-anchor': 'end', fill: ink, 'font-size': 12}, integer.format(Math.round(max * j / 4))));
    }
    const x = i => 62 + i * 418 / (series.length - 1);
    const y = v => 230 - v / max * 200;
    const points = series.map((v, i) => `${x(i)},${y(v)}`).join(' ');
    svg.append(svgElement('polyline', {points, fill: 'none', stroke: 'var(--blue)', 'stroke-width': 3}));
    series.forEach((v, i) => {
      const dot = svgElement('circle', {cx: x(i), cy: y(v), r: 3, fill: 'var(--blue)'});
      dot.append(svgElement('title', {}, `${period(quarters[i])} · BRL ${number.format(v)}`));
      svg.append(dot);
    });
    svg.append(svgElement('text', {x: 62, y: 260, fill: ink, 'font-size': 12}, period(quarters[0])));
    svg.append(svgElement('text', {x: 480, y: 260, 'text-anchor': 'end', fill: ink, 'font-size': 12}, period(quarters.at(-1))));
  }
  function render() {
    const view = rows.filter(row => row.quarter_code === $('quarter').value && selected(row))
      .sort((a, b) => b.income_real_brl - a.income_real_brl);
    const current = mean(view);
    const previous = view.map(prior).filter(Boolean);
    const full = previous.length === view.length;
    $('income').textContent = number.format(current);
    $('income-label').textContent = view.length === 1 ? strings.single : strings.multiple;
    $('change').textContent = percent(full ? (current / mean(previous) - 1) * 100 : null);
    $('comparison').textContent = view.length === 1
      ? (full ? strings.priorYes : strings.priorNo)
      : (full ? strings.matches : strings.incomplete)(previous.length, view.length);
    $('coverage').textContent = integer.format(view.length);
    $('period').textContent = period($('quarter').value);
    $('scope').textContent = ['quarter', 'region', 'state'].map(id => $(id).selectedOptions[0].textContent).join(' · ');
    $('ranking').replaceChildren();
    $('details').replaceChildren();
    for (const row of view) {
      const li = document.createElement('li');
      li.className = 'bar-row';
      const line = document.createElement('span');
      const label = document.createElement('span');
      label.textContent = unitName(row);
      const value = document.createElement('span');
      value.textContent = number.format(row.income_real_brl);
      line.append(label, value);
      const bar = document.createElement('div');
      bar.className = 'bar';
      bar.style.width = `${row.income_real_brl / view[0].income_real_brl * 100}%`;
      li.append(line, bar);
      $('ranking').append(li);
      const tr = document.createElement('tr');
      for (const value of [period(row.quarter_code), unitName(row), regionName(row.region), number.format(row.income_real_brl), percent(yearChange(row))]) {
        const cell = document.createElement('td');
        cell.textContent = value;
        tr.append(cell);
      }
      $('details').append(tr);
    }
    trend();
  }
  function updateFilterUrl() {
    const url = new URL(window.location.href);
    const hasGeography = Boolean($('region').value || $('state').value);
    const hasFilters = hasGeography || quarterPinned;
    if (hasFilters && url.searchParams.get('lang') !== $('language').value) {
      url.searchParams.set('lang', $('language').value);
    }
    for (const name of ['quarter', 'region', 'state']) {
      const value = $(name).value;
      const defaultValue = name === 'quarter' && !hasGeography && !quarterPinned ? quarters.at(-1) : '';
      if (value === defaultValue) {
        if (url.searchParams.has(name)) url.searchParams.delete(name);
      } else if (url.searchParams.get(name) !== value || url.searchParams.getAll(name).length > 1) {
        url.searchParams.set(name, value);
      }
    }
    if (url.href !== location.href) history.replaceState(history.state, '', url);
  }
  function renderFilters() {
    const code = $('quarter').value;
    renderGap(code);
    updateEditionLink(code);
    render();
    updateFilterUrl();
  }
  function updateEditionLink(code) {
    const link = $('edition-link');
    const target = new URL(location.href);
    target.search = new URLSearchParams({lang: $('language').value});
    if (!archive) target.searchParams.set('edition', '2026q1');
    // An explicit selection compares the same quarter. Reset opens each edition at its latest quarter.
    const sameQuarter = (quarterPinned || $('region').value || $('state').value) && otherQuarters.has(code);
    if (sameQuarter) target.searchParams.set('quarter', code);
    for (const name of ['region', 'state']) {
      if ($(name).value) target.searchParams.set(name, $(name).value);
    }
    link.href = target.href;
    link.textContent = sameQuarter ? strings.compareEdition(period(code), archive)
      : archive ? strings.openLatest : strings.openArchive;
  }
  function renderRelease() {
    if (archive) return;
    const repo = 'https://github.com/MauricioTaguchi/analise-renda-brasil';
    const release = 'a6675d095ad39f69c763a28c11025039f254e8b5';
    $('gap-sql').href = repo + '/blob/' + release + '/dashboard/power-bi/df_ma_income_gap.sql';
    $('release-repo').href = repo + '/tree/' + release;
    $('release-csv').href = '../../case-studies/data/income-2026q3.csv';
    document.querySelector('[data-copy="snapshot"]').textContent = strings.latestSnapshot;
  }
  function gapFor(code) {
    const df = lookup.get(code + ':53')?.income_real_brl;
    const ma = lookup.get(code + ':21')?.income_real_brl;
    if (df == null || ma == null) return null;
    return {period: period(code), df, ma, difference: df - ma, gap: integer.format(df - ma), ratio: number.format(df / ma)};
  }
  function gapRow(row) {
    const tr = document.createElement('tr');
    const th = document.createElement('th');
    th.scope = 'row';
    th.textContent = row.period;
    tr.append(th);
    for (const value of [integer.format(row.df), integer.format(row.ma), row.gap]) {
      const td = document.createElement('td');
      td.textContent = value;
      tr.append(td);
    }
    return tr;
  }
  function renderGap(code) {
    const current = gapFor(code);
    const previous = gapFor(String(Number(code) - 100));
    const title = $('df-ma-gap-title');
    const finding = $('gap-finding');
    const details = title.closest('section').querySelector('details');
    details.hidden = !current;
    if (!current) {
      title.textContent = strings.gapUnavailable;
      finding.textContent = period(code);
      $('gap-values').replaceChildren();
      return;
    }
    const rows = previous ? [previous, current] : [current];
    $('gap-values').replaceChildren(...rows.map(gapRow));
    if (previous) {
      const delta = current.difference - previous.difference;
      title.textContent = strings.gapTitle(delta, integer.format(Math.abs(delta)));
      const change = amount => strings.earningsChange(amount, integer.format(Math.abs(amount)));
      finding.textContent = strings.gapFinding(previous, current,
        change(current.df - previous.df), change(current.ma - previous.ma), archive);
    } else {
      title.textContent = strings.singleGap(current);
      finding.textContent = strings.noComparison;
    }
    const summary = details.querySelector('summary');
    summary.textContent = previous ? (strings.compare || english.compare) : strings.singleComparison;
    // The published SQL query always selects the newest quarter of its extract.
    $('gap-sql').textContent = code === quarters.at(-1) ? (strings.sql || english.sql)
      : strings.sqlExample(period(quarters.at(-1)));
  }
  function setLanguage(lang, initialFilters) {
    strings = languages[lang];
    number = new Intl.NumberFormat(strings.locale, {minimumFractionDigits: 2, maximumFractionDigits: 2});
    integer = new Intl.NumberFormat(strings.locale);
    document.documentElement.lang = lang === 'pt' ? 'pt-BR' : lang;
    $('language').value = lang;
    copyElements.forEach(node => { node.textContent = strings[node.dataset.copy] || english[node.dataset.copy]; });
    labelElements.forEach(node => node.setAttribute('aria-label', strings[node.dataset.label] || english[node.dataset.label]));
    document.title = `${strings.title || english.title} - Maurício Taguchi`;
    document.querySelector('meta[name="description"]').content = strings.description;
    $('income-contact').search = '?subject=' + encodeURIComponent(strings.contactSubject);
    document.querySelectorAll('[data-page]').forEach(link => {
      const url = new URL(link.href);
      url.searchParams.set('lang', lang);
      link.href = url.href;
    });
    document.querySelectorAll('[data-uf]').forEach(node => { node.textContent = unitName(states.find(row => row.state_code === Number(node.dataset.uf))); });
    renderRelease();
    const currentQuarter = initialFilters?.get('quarter') ?? $('quarter').value;
    const currentRegion = initialFilters?.get('region') ?? $('region').value;
    const currentState = initialFilters?.get('state') ?? $('state').value;
    $('quarter').replaceChildren(...quarters.slice().reverse().map(code => option(code, period(code))));
    $('quarter').value = quarters.includes(currentQuarter) ? currentQuarter : quarters.at(-1);
    const sortedRegions = [...regionCodes].sort((a, b) => regionName(a).localeCompare(regionName(b), strings.locale));
    $('region').replaceChildren(option('', strings.allRegions), ...sortedRegions.map(code => option(code, regionName(code))));
    $('region').value = regionCodes.includes(currentRegion) ? currentRegion : '';
    rebuildStates(currentState);
    renderFilters();
    try { localStorage.setItem(preferenceKey, lang); } catch { /* Language changes also work without storage. */ }
  }
  $('language').addEventListener('change', () => {
    const lang = $('language').value;
    const url = new URL(window.location.href);
    url.searchParams.set('lang', lang);
    history.replaceState(history.state, '', url);
    setLanguage(lang);
  });
  $('region').addEventListener('change', () => { rebuildStates(); renderFilters(); });
  $('state').addEventListener('change', renderFilters);
  $('quarter').addEventListener('change', () => {
    quarterPinned = true;
    renderFilters();
  });
  $('reset').addEventListener('click', () => {
    quarterPinned = false;
    $('quarter').value = quarters.at(-1);
    $('region').value = '';
    $('state').value = '';
    rebuildStates();
    renderFilters();
  });
  $('export').addEventListener('click', () => {
    const columns = ['quarter_code', 'quarter', 'state_code', 'state', 'region', 'income_real_brl'];
    const chosen = rows.filter(row => row.quarter_code === $('quarter').value && selected(row));
    const quote = value => '"' + String(value).replaceAll('"', '""') + '"';
    const text = [columns.join(','), ...chosen.map(row => columns.map(key => quote(row[key])).join(',')), ''].join('\r\n');
    const url = URL.createObjectURL(new Blob([text], {type: 'text/csv;charset=utf-8'}));
    const a = document.createElement('a');
    a.href = url;
    a.download = `income-${archive ? '2026q1' : '2026q3'}-${$('quarter').value}.csv`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  let saved;
  try { saved = localStorage.getItem(preferenceKey); } catch { /* Use the default when storage is unavailable. */ }
  const requested = initialFilters.get('lang');
  setLanguage([requested, saved, 'en'].find(lang => Object.hasOwn(languages, lang)), initialFilters);
})();
