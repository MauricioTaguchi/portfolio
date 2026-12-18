import { setUpLanguage, sharedCopy } from './language.js';
import { samples, summarize } from './sample.js';

const labels = {
  en: {play:'Play', pause:'Pause', replay:'Play again', positionText:(n,total,time) => `Minute ${n} of ${total} · ${time} UTC`},
  pt: {
    ...sharedCopy.pt,
    provider:'Como usar cotações públicas ou dados simulados no aplicativo completo',
    title:'MarketPulse · Simulação de mercado · Maurício Taguchi',
    description:'Explore uma sessão de mercado fictícia e compare preços de fechamento, volume e latência de ingestão a cada minuto.',
    demoKicker:'MARKETPULSE / DEMONSTRAÇÃO INTERATIVA', demoHeading:'Simulação de mercado',
    demoLead:'Explore 12 minutos de dados simulados de BTC/USDT. Avance um minuto de cada vez para comparar o preço de fechamento, o volume negociado e o tempo que cada atualização levou para chegar.',
    synthetic:'Dados sintéticos', last:'Preço de fechamento', change:'Variação desde a abertura', sessionOpen:'Abertura da sessão',
    volume:'Volume negociado', cumulative:'BTC · acumulado', latency:'Latência de ingestão', latencyUnit:'ms · p95 da sessão',
    chart:'Preço de fechamento e volume', oneMin:'Candles de 1 minuto · UTC', legendPrice:'Preço (USDT)', legendVol:'Volume (BTC)',
    position:'Posição na simulação', play:'Reproduzir', pause:'Pausar', replay:'Reproduzir novamente', next:'Próximo minuto', reset:'Reiniciar',
    positionText:(n,total,time) => `Minuto ${n} de ${total} · ${time} UTC`,
    log:'Histórico de candles', logLead:'Cada linha representa um minuto concluído, do mais recente ao mais antigo. O atraso é a diferença entre os horários simulados de ocorrência e de ingestão.',
    utc:'Hora (UTC)', open:'Abertura (USDT)', close:'Fechamento (USDT)', delay:'Atraso (ms)',
    sourceNote:'Esta simulação usa uma amostra fictícia fixa no navegador. No projeto completo, o backend se conecta à Binance.',
    contact:'Conversar por e-mail sobre atrasos nos dados', contactSubject:'MarketPulse - Monitoramento de atrasos nos dados',
  },
  ja: {
    ...sharedCopy.ja,
    provider:'アプリで公開相場データと模擬データを切り替える方法',
    title:'MarketPulse 市場データリプレイ · Maurício Taguchi',
    description:'架空の取引データを再生し、1分ごとの終値、出来高、データの取り込み遅延を比較できます。',
    demoKicker:'MARKETPULSE / インタラクティブデモ', demoHeading:'市場データリプレイ',
    demoLead:'BTC/USDTの12分間の模擬データを再生します。1分ずつ進めて、終値、出来高、更新情報が届くまでの時間を比較できます。',
    synthetic:'合成データ', last:'終値', change:'開始時からの騰落率', sessionOpen:'セッションの始値比',
    volume:'取引量', cumulative:'BTC・累積', latency:'取り込み遅延', latencyUnit:'ミリ秒・セッション内のp95',
    chart:'終値と出来高', oneMin:'1分足・UTC', legendPrice:'価格（USDT）', legendVol:'出来高（BTC）',
    position:'再生位置', play:'再生', pause:'一時停止', replay:'もう一度再生', next:'1分進める', reset:'先頭に戻る',
    positionText:(n,total,time) => `${total}分中${n}分目・${time} UTC`,
    log:'ローソク足の履歴', logLead:'確定した1分足を、新しい順に表示します。遅延はサンプルのイベント発生から取り込みまでの時間です。',
    utc:'時刻（UTC）', open:'始値（USDT）', close:'終値（USDT）', delay:'遅延（ミリ秒）',
    sourceNote:'このリプレイは固定の架空データをブラウザーで再生します。プロジェクト本体ではバックエンドがBinanceに接続します。',
    contact:'データの遅延監視について英語のメールで相談する', contactSubject:'MarketPulse - データの遅延監視について',
  },
};

const byId = id => document.getElementById(id);
const cursor = byId('cursor');
const plot = byId('plot');
const contact = byId('latency-contact');
const defaultContactQuery = contact.search;
let count = Number(cursor.value);
let timer = null;
let strings, priceFormat, volumeFormat, percentFormat;
const utcTime = timestamp => new Date(timestamp).toISOString().slice(11,16);

function svgNode(tag, attrs, text) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function drawChart() {
  const width = Math.max(170, plot.clientWidth);
  const height = Math.max(190, Math.min(250, innerWidth * .25));
  const left = Math.min(60, width * .2);
  const right = width - 13;
  const top = 15, base = height - 90, volumeBase = height - 25;
  const chart = svgNode('svg', {viewBox:`0 0 ${width} ${height}`});
  const x = index => left + (right-left)*index/(samples.length-1);
  const low = 64800, high = 65100;
  const y = value => top + (high-value)/(high-low)*(base-top);
  for (const tick of [low,64950,high]) {
    chart.append(svgNode('line',{x1:left,y1:y(tick),x2:right,y2:y(tick),class:'mp-grid'}));
    chart.append(svgNode('text',{x:left-6,y:y(tick)+4,'text-anchor':'end',class:'mp-axis'},priceFormat.format(tick)));
  }
  chart.append(svgNode('line',{x1:left,y1:volumeBase,x2:right,y2:volumeBase,class:'mp-grid'}));
  chart.append(svgNode('line',{x1:x(count-1),x2:x(count-1),y1:top,y2:volumeBase,class:'mp-marker'}));
  const candles = samples.slice(0,count);
  const maxVolume = Math.max(...samples.map(item=>item.volume));
  const barWidth = Math.min(26,(right-left)/(samples.length-1)*.5);
  for (const [index, item] of candles.entries()) {
    const barHeight = 42 * item.volume / maxVolume;
    chart.append(svgNode('rect',{x:x(index)-barWidth/2,y:volumeBase-barHeight,width:barWidth,height:barHeight,class:'mp-volume-bar'}));
  }
  const points = candles.map((item,i) => `${x(i)},${y(item.close)}`).join(' ');
  chart.append(svgNode('polyline',{points,class:'mp-line'}));
  for (const [index, item] of candles.entries()) chart.append(svgNode('circle',{cx:x(index),cy:y(item.close),r:index===count-1?4.5:2.5,class:'mp-dot'}));
  for (const index of [0,5,11]) chart.append(svgNode('text',{x:x(index),y:height-6,
    'text-anchor':index===0?'start':index===11?'end':'middle',class:'mp-axis'},utcTime(samples[index].eventTime)));
  plot.replaceChildren(chart);
}

function render() {
  const candles = samples.slice(0,count);
  const { price, volume, change, p95 } = summarize(candles);
  byId('price').textContent = priceFormat.format(price);
  byId('volume').textContent = volumeFormat.format(volume);
  byId('latency').textContent = priceFormat.format(p95);
  byId('change').textContent = percentFormat.format(change);
  byId('change').className = change >= 0 ? 'mp-up' : 'mp-down';
  const position = strings.positionText(count,samples.length,utcTime(candles[count-1].eventTime));
  byId('position').textContent = position;
  cursor.value = count;
  cursor.setAttribute('aria-valuetext', position);
  byId('step').disabled = count >= samples.length;
  byId('play').textContent = timer !== null ? strings.pause : count === samples.length ? strings.replay : strings.play;
  const rows = candles.reverse().map(item => {
    const row = document.createElement('tr');
    for (const value of [utcTime(item.eventTime),priceFormat.format(item.open),priceFormat.format(item.close),volumeFormat.format(item.volume),priceFormat.format(item.ingestedAt-item.eventTime)]) {
      const cell = row.insertCell();
      cell.textContent = value;
    }
    return row;
  });
  byId('rows').replaceChildren(...rows);
  drawChart();
}

function stop() {
  clearInterval(timer);
  timer = null;
}
function seek(next) {
  stop();
  count = next;
  render();
}
cursor.addEventListener('input', () => seek(Number(cursor.value)));
byId('reset').addEventListener('click', () => seek(1));
byId('step').addEventListener('click', () => seek(Math.min(count+1,samples.length)));
byId('play').addEventListener('click', () => {
  if (timer !== null) stop();
  else {
    if (count === samples.length) count = 1;
    timer = setInterval(() => {
      count++;
      if (count >= samples.length) stop();
      render();
    }, 1200);
  }
  render();
});
document.addEventListener('visibilitychange', () => { if (document.hidden && timer !== null) seek(count); });
setUpLanguage(labels, (t, locale) => {
  strings = t;
  contact.search = t.contactSubject ? '?subject=' + encodeURIComponent(t.contactSubject) : defaultContactQuery;
  priceFormat = new Intl.NumberFormat(locale);
  volumeFormat = new Intl.NumberFormat(locale,{minimumFractionDigits:2,maximumFractionDigits:3});
  percentFormat = new Intl.NumberFormat(locale,{style:'percent',signDisplay:'exceptZero',minimumFractionDigits:2,maximumFractionDigits:2});
  render();
});
new ResizeObserver(drawChart).observe(plot);
