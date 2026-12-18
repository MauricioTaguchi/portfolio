'use strict';
const copy = {
  en: {
    label:'DataFlow / Synthetic invoice and payment records', title:'Which payments need a second look?',
    intro:'Two different invoices can have the same amount. Match each deposit by invoice ID and amount, then open any case to see why it cleared or needs review.',
    amount:'Matched payments', matched:'Matched', review:'For review', all:'All', reports:'Check the underlying records',
    details:'The Excel file identifies the source file, row number and amount in cents. The PDF summarizes the nine cases. Both reports are in English. This example uses fictional records and has no connection to bank accounts.',
    source:'Python and example CSVs', contact:'Discuss reconciling your reports by email',
    copyAddress:'Copy email address', copied:'Email address copied.', privacy:'Privacy notice',
    manual:'Automatic copy failed. Copy the address above manually.',
    labels:['Matched','Amount mismatch','Two payments','No receipt','Repeated invoice','Unknown invoice','Missing reference'],
    reasons:['Only one receipt matches the reference and the amount. The other payment for the same amount has a different reference.', 'The invoice is BRL 360. The bank recorded BRL 365. Check the BRL 5 difference.', 'Both receipts reference the same invoice. Check for installments or a duplicate before recording payment.', 'Check the payment window and any unreferenced deposits before following up.', 'The invoice appears twice. Check the export before recording its payment.', 'The reference does not appear in the invoice list. Check the ID against the source.', 'The amount matches INV-G, but a missing reference prevents an automatic match.']
  },
  pt: {
    label:'DataFlow / Faturas e pagamentos simulados', title:'Quais pagamentos precisam de revisão?',
    intro:'Duas faturas podem ter o mesmo valor. A conciliação cruza o código da fatura com o valor recebido. Abra um caso para conferir o motivo da decisão.',
    amount:'Total conciliado', matched:'Conciliados', review:'Para revisar', all:'Todos', reports:'Confira os registros',
    details:'O Excel indica o arquivo, a linha de origem e o valor em centavos. O PDF resume os nove casos. Os dois arquivos estão em inglês. A demonstração usa dados fictícios e funciona sem conexão bancária.',
    source:'Código em Python e arquivos CSV', contact:'Conversar sobre a conciliação dos meus relatórios',
    copyAddress:'Copiar endereço de e-mail', copied:'Endereço de e-mail copiado.', privacy:'Aviso de privacidade',
    manual:'A cópia automática falhou. Copie o endereço acima manualmente.',
    labels:['Conciliado','Diferença de valor','Dois pagamentos','Sem recebimento identificado','Fatura repetida','Fatura não localizada','Sem referência'],
    reasons:['Um único pagamento corresponde à fatura e ao valor. O outro pagamento de mesmo valor tem uma referência diferente.', 'A fatura é de R$ 360 e o extrato registra R$ 365. Verifique a diferença de R$ 5.', 'Dois recebimentos apontam para a mesma fatura. Confira se houve parcelamento ou duplicidade antes de dar baixa.', 'Confira o prazo e os pagamentos sem referência antes de cobrar o cliente.', 'A fatura aparece duas vezes. Confira a exportação antes de registrar o recebimento.', 'O código não aparece na lista de faturas. Confira a referência no sistema de origem.', 'O valor coincide com a INV-G, mas falta o código para confirmar a correspondência.']
  },
  ja: {
    label:'DataFlow / 架空の請求書と入金データ', title:'確認が必要な入金はどれですか？',
    intro:'同額の入金でも請求先が違う場合があります。請求書番号と金額の両方を照合します。各行を開くと判定理由がわかります。',
    amount:'照合済みの合計', matched:'照合済み', review:'要確認', all:'すべて', reports:'元のデータを確認',
    details:'Excelには元ファイル名、行番号、金額（センターボ）、PDFには9件の概要が記載されています。どちらも英語です。架空のデータを使用し、銀行口座には接続しません。',
    source:'PythonのコードとCSV', contact:'入金照合について英語で相談する',
    copyAddress:'メールアドレスをコピー', copied:'メールアドレスをコピーしました。', privacy:'個人情報の取り扱い',
    manual:'自動コピーができませんでした。上のメールアドレスを手動でコピーしてください。',
    labels:['照合済み','金額相違','入金が2件','入金未確認','請求書重複','請求書なし','番号なし'],
    reasons:['請求書番号と金額が一致する入金は1件です。同額のもう1件は別の請求書です。','請求額は360レアル、入金は365レアルです。差額を確認してください。','同じ請求書に2件の入金があります。分割払いか重複かを確認してください。','入金期限と番号のない入金を確認してください。','請求書が重複しています。元の明細を確認してください。','請求書一覧に番号が見当たりません。元の番号を確認してください。','金額はINV-Gと同じですが、番号がなく自動照合できません。']
  }
};
// Values in cents, matching the exported invoices and bank statement in the example.
const rows = [
  ['INV-A',0,24000],['INV-B',0,24000],['INV-C',1,36500],['INV-D',2,11500,11500],
  ['INV-E',3],['INV-F',4,7000],['INV-G',3],['INV-H',5,5600],['TX-08',6,8800]
];
const params = new URLSearchParams(location.search);
const requested = params.get('lang');
const lang = Object.hasOwn(copy, requested) ? requested : 'en';
const t = copy[lang];
const el = id => document.getElementById(id);
document.documentElement.lang = lang === 'pt' ? 'pt-BR' : lang;
document.title = 'DataFlow · ' + t.title;
document.querySelectorAll('[data-text]').forEach(a => a.textContent = t[a.dataset.text]);
document.querySelector('a[hreflang="'+document.documentElement.lang+'"]').setAttribute('aria-current','page');
el('home').href += '?lang=' + lang;
el('privacy').href = el('home').href + '#privacidade';
el('sales').href += '&lang=' + lang;
el('copy').hidden = false;
el('copy').addEventListener('click', async () => {
  const address = el('address');
  const status = el('copy-status');
  status.textContent = '';
  try {
    await navigator.clipboard.writeText(address.textContent);
    status.textContent = t.copied;
  } catch {
    address.focus({ preventScroll: true });
    window.getSelection()?.selectAllChildren(address);
    status.textContent = t.manual;
  }
});
const brl = new Intl.NumberFormat(document.documentElement.lang,{style:'currency',currency:'BRL'});
const price = cents => brl.format(cents/100);
const matched = rows.filter(row => row[1] === 0);
el('count').textContent = matched.length;
el('pending').textContent = rows.length - matched.length;
el('sum').textContent = price(matched.reduce((sum,row) => sum+row[2],0));
const buttons = document.querySelectorAll('[data-filter]');
function render(filter) {
  const url = new URL(location.href);
  if (filter === 'all') url.searchParams.delete('filter');
  else url.searchParams.set('filter', filter);
  if (url.href !== location.href) history.replaceState(history.state, '', url);
  for (const link of document.querySelectorAll('a[hreflang]')) {
    const target = new URL(url);
    target.searchParams.set('lang', link.hreflang.split('-')[0]);
    link.href = target.href;
  }
  buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.filter === filter)));
  el('cases').replaceChildren();
  for(const [id, reason, ...receipts] of rows) {
    if(filter !== 'all' && (filter === 'matched') !== (reason === 0)) continue;
    const item = document.createElement('details');
    const summary = document.createElement('summary');
    const entry = document.createElement('b');
    entry.textContent = id;
    const state = document.createElement('span');
    state.textContent = t.labels[reason];
    const value = document.createElement('b');
    value.textContent = receipts.map(price).join(' + ') || '—';
    summary.append(entry,state,value);
    const note = document.createElement('p');
    note.textContent = t.reasons[reason];
    item.append(summary,note);
    el('cases').append(item);
  }
}
buttons.forEach(b => b.addEventListener('click', () => render(b.dataset.filter)));
const initialFilter = params.get('filter');
render(['review', 'matched'].includes(initialFilter) ? initialFilter : 'all');
