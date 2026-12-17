(() => {
  'use strict';
  const query = new URLSearchParams(location.search);
  const lang = ['en', 'pt', 'ja'].includes(query.get('lang')) ? query.get('lang') : 'en';
  const locale = {en:'en-US', pt:'pt-BR', ja:'ja-JP'}[lang];
  const el = id => document.getElementById(id);
  document.documentElement.lang = lang === 'pt' ? 'pt-BR' : lang;
  const embedded = window.parent !== window;
  // location.origin identifies the URL of this static document, even inside an opaque sandbox.
  const fromLauncher = event => embedded && event.source === window.parent && event.origin === location.origin;
  if (embedded) {
    window.addEventListener('message', event => {
      if (fromLauncher(event) && event.data?.type === 'dataflow:theme' &&
          ['light', 'dark'].includes(event.data.theme)) {
        document.documentElement.dataset.theme = event.data.theme;
      }
    });
    new ResizeObserver(() => {
      const height = Math.ceil(document.body.getBoundingClientRect().height);
      window.parent.postMessage({type:'dataflow:height', height}, location.origin);
    }).observe(document.body);
  }

  const copy = {
    en: {
      title: 'Which sales channel leads?',
      intro: 'These five synthetic order rows include a chair sale recorded twice. Remove the exact duplicate to see how the channel ranking changes.',
      headers: ['Order ID', 'Product', 'Channel', 'Amount'],
      products: ['Office chair', '24-inch monitor', 'Mechanical keyboard'],
      channels: {Retail:'Retail', Online:'Online'},
      ranking: (leader, other, margin) => leader + ' leads ' + other + ' by ' + margin + ' in recorded sales.',
      basis: (rows, priced, missing) => rows + ' rows · ' + priced + ' with a recorded amount · ' + missing + ' missing amount.',
      totals: ['Recorded total', 'Mean priced order'], apply: 'Remove duplicate sale', undo: 'Undo last change',
      note: 'Chair order 100002 appears twice with identical fields. The two monitor orders have different IDs, so both count. I left the keyboard order in the table and excluded it from the totals because its price was missing.',
      orders: 'Orders included in the comparison', missing: 'Missing'
    },
    pt: {
      title: 'Qual canal lidera as vendas?',
      intro: 'Neste exemplo simulado, a venda de uma cadeira entrou duas vezes na soma. Qual canal vendeu mais depois de corrigir o erro?',
      headers: ['Pedido', 'Produto', 'Canal', 'Valor'],
      products: ['Cadeira de escritório', 'Monitor de 24 polegadas', 'Teclado mecânico'],
      channels: {Retail:'Loja física', Online:'Online'},
      ranking: (leader, other, margin) => leader + ' supera ' + other + ' em ' + margin + ' nas vendas com valor informado.',
      basis: (rows, priced, missing) => rows + ' linhas · ' + priced + ' com valor informado · ' + missing + ' sem valor.',
      totals: ['Total com valor informado', 'Média dos pedidos com valor'], apply: 'Remover venda duplicada', undo: 'Desfazer alteração',
      note: 'O pedido de cadeira 100002 aparece duas vezes com os mesmos dados. Os dois monitores têm números de pedido diferentes, por isso ambos entram na soma. Deixei o pedido do teclado na tabela e fora da soma porque faltava o preço.',
      orders: 'Pedidos incluídos na comparação', missing: 'Sem valor'
    },
    ja: {
      title: 'どちらの販売チャネルの売上が多い？',
      intro: '架空の注文データ5行には、同じ椅子の注文が2回記録されています。重複行を除くと、店舗とオンラインの売上順位はどう変わるでしょうか。',
      headers: ['注文番号', '商品', '販売チャネル', '金額'],
      products: ['オフィスチェア', '24インチモニター', 'メカニカルキーボード'],
      channels: {Retail:'店舗', Online:'オンライン'},
      ranking: (leader, other, margin) => '金額が記録された売上では、' + leader + 'が' + other + 'を' + margin + '上回ります。',
      basis: (rows, priced, missing) => '全' + rows + '行のうち、金額あり' + priced + '行、金額未入力' + missing + '行。',
      totals: ['金額が記録された売上合計', '金額のある注文の平均額'], apply: '重複した注文を除く', undo: '元に戻す',
      note: '椅子の注文番号100002は、すべての項目が一致します。2件のモニターは注文番号が異なるため、どちらも集計します。キーボードの注文は金額が未入力のまま残ります。',
      orders: '比較に使用した注文', missing: '未入力'
    }
  };
  // Pinned sales-replay.csv in the bundled workspace, with amounts in centavos.
  const chair = {id:100002, date:'2024-01-02', customer:'John Santos', product:0, category:'Furniture', amount:89990, channel:'Retail', state:'RJ'};
  const monitor = {id:100003, date:'2024-01-02', customer:'Carla Lima', product:1, category:'Computers', amount:69900, channel:'Online', state:'MG'};
  const keyboard = {id:100004, date:'2024-01-03', customer:'Lucas Rocha', product:2, category:'Accessories', amount:null, channel:'Online', state:'SP'};
  const sample = [chair, monitor, keyboard, {...monitor, id:100005}, {...chair}];
  const moneyFormat = new Intl.NumberFormat(locale, {style:'currency', currency:'BRL'});
  const money = cents => moneyFormat.format(cents / 100);
  function cell(type, value, scope) {
    const node = document.createElement(type);
    node.textContent = value;
    if (scope) node.scope = scope;
    return node;
  }

  function showSales() {
    const t = copy[lang];
    el('sales').hidden = false;
    document.title = el('sales-heading').textContent = t.title;
    el('sales-intro').textContent = t.intro;
    el('sales-note').textContent = t.note;
    el('orders-caption').textContent = t.orders;
    el('order-columns').replaceChildren(...t.headers.map(label => cell('th', label, 'col')));
    el('apply').textContent = t.apply;
    el('undo').textContent = t.undo;

    function render(rows) {
      const channels = {Retail:0, Online:0};
      let recorded = 0;
      const display = rows.map(order => {
        const amount = order.amount;
        if (amount !== null) {
          channels[order.channel] += amount;
          recorded++;
        }
        const row = document.createElement('tr');
        const value = cell('td', amount === null ? t.missing : money(amount));
        if (amount === null) value.className = 'missing';
        row.append(cell('th', order.id, 'row'), cell('td', t.products[order.product]), cell('td', t.channels[order.channel]), value);
        return row;
      });
      el('order-rows').replaceChildren(...display);
      const total = channels.Retail + channels.Online;
      const [leader, other] = channels.Retail > channels.Online ? ['Retail', 'Online'] : ['Online', 'Retail'];
      el('ranking').textContent = t.ranking(t.channels[leader], t.channels[other], money(channels[leader] - channels[other]));
      el('basis').textContent = t.basis(rows.length, recorded, rows.length - recorded);
      const metrics = [[t.channels.Retail, channels.Retail], [t.channels.Online, channels.Online], [t.totals[0], total], [t.totals[1], total / recorded]];
      el('totals').replaceChildren(...metrics.map(([label, amount]) => {
        const pair = document.createElement('div');
        pair.append(cell('dt', label), cell('dd', money(amount)));
        return pair;
      }));
      el('apply').disabled = rows.length < sample.length;
      el('undo').disabled = !el('apply').disabled;
    }
    el('apply').addEventListener('click', () => {
      const seen = new Set();
      const distinct = sample.filter(order => {
        const key = JSON.stringify(order);
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
      });
      render(distinct);
      el('undo').focus({preventScroll: true});
    });
    el('undo').addEventListener('click', () => {
      render(sample);
      el('apply').focus({preventScroll: true});
    });
    render(sample);
  }

  async function retailCsv() {
    if (!embedded) {
      const response = await fetch('../../case-studies/data/ibge-retail-2025.csv');
      return response.ok ? response.text() : null;
    }
    return new Promise(resolve => {
      function receive(event) {
        if (!fromLauncher(event) || event.data?.type !== 'dataflow:retail') return;
        window.removeEventListener('message', receive);
        resolve(event.data.csv);
      }
      window.addEventListener('message', receive);
    });
  }

  async function showRetail() {
    el('retail').hidden = false;
    document.title = el('retail-heading').textContent;
    const names = ['燃料・潤滑油', '大型店・スーパー、食品・飲料・たばこ', '繊維・衣料・靴', '家具・家電', '医薬品・医療用品・整形外科用品・香水・化粧品', '書籍・新聞・雑誌・文具', '事務・情報通信機器・用品', 'その他の身の回り品・家庭用品'];
    const filter = el('sector-filter');
    const status = el('sector-status');
    filter.disabled = true;
    try {
      const csv = await retailCsv();
      if (typeof csv !== 'string' || !csv.startsWith('country,year,comparison_year,activity_id,')) {
        throw new Error('CSV unavailable');
      }
      // A sandboxed document cannot download a cross-origin HTTP link by filename.
      const link = el('retail').querySelector('a[download]');
      link.download = 'ibge-retail-2025.csv';
      link.href = URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8'}));
      const lines = csv.trim().split(/\r?\n/).slice(1);
      const sectors = lines.map(line => {
        // The quoted Portuguese label can contain commas. Only read the fixed numeric columns on either side.
        const parts = line.split(',');
        const [revenue, volume, gap] = parts.slice(-3).map(Number);
        return {name:names[Number(parts[3]) - 1], revenue, volume, gap};
      });
      const format = new Intl.NumberFormat('ja-JP', {minimumFractionDigits:1, maximumFractionDigits:1, signDisplay:'always'});
      function render() {
        const shown = filter.checked ? sectors.filter(sector => sector.revenue > 0 && sector.volume < 0) : sectors;
        el('sector-rows').replaceChildren(...shown.map(sector => {
          const row = document.createElement('tr');
          row.append(cell('th', sector.name, 'row'), cell('td', format.format(sector.revenue) + '%'), cell('td', format.format(sector.volume) + '%'), cell('td', format.format(sector.gap)));
          return row;
        }));
        status.textContent = sectors.length + '業種のうち' + shown.length + '業種を表示しています。';
      }
      filter.disabled = false;
      filter.addEventListener('change', render);
      render();
    } catch {
      status.textContent = '表を読み込めませんでした。ページを再読み込みするか、下のリンクからCSVを開いてください。';
    }
  }
  if (query.get('case') === 'brazil-retail' && lang === 'ja') showRetail();
  else showSales();
})();
