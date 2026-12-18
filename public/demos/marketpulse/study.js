import { setUpLanguage, sharedCopy } from './language.js';

const translations = {
  en: { alt:'Open the full MarketPulse dashboard showing one-minute candles, trading volume and pipeline health' },
  pt: {
    ...sharedCopy.pt,
    title:'MarketPulse · Estudo de caso · Maurício Taguchi',
    description:'Acompanhe 12 minutos de cotações simuladas de BTC/USDT e veja como o MarketPulse mede o atraso na chegada dos dados da Binance.',
    caseKicker:'ESTUDO DE CASO / ENGENHARIA DE DADOS',
    caseLead:'Na simulação, o atraso de uma cotação de BTC/USDT passa de 125 para 890 milissegundos entre 09:05 e 09:06 UTC. O navegador reproduz 12 minutos de dados fictícios. Na aplicação completa, o servidor pode receber cotações da Binance em tempo real.',
    caption:'MarketPulse em modo de demonstração. Selecione a imagem para ver o painel completo. A simulação no navegador usa outra amostra fixa.', alt:'Abrir o painel completo do MarketPulse com candles de um minuto, volume e saúde do pipeline',
    problem:'O problema', problemText:'Uma reconexão pode deixar lacunas no gráfico. Uma atualização duplicada pode distorcer o volume. Para interpretar o preço, é preciso distinguir o movimento do mercado de um atraso ou de uma interrupção na origem.',
    implementation:'Do evento à tela',
    ingest:'Um serviço em Java recebe negócios, cotações e candles da Binance Spot. Ele normaliza os horários em UTC, remove eventos duplicados e atribui versões às atualizações de cada tópico.',
    persist:'O Redis mantém os snapshots recentes e o candle em formação. O PostgreSQL grava os candles fechados de forma idempotente. O backend só publica o candle final após confirmar a transação no banco.',
    stream:'O React carrega o estado inicial via REST e recebe as atualizações por WebSocket/STOMP. Após uma interrupção, o backend compara os candles recentes com o histórico da API REST da Binance para recuperar lacunas.',
    measure:'Como ler a saúde do pipeline', measureText:'O tempo desde a última atualização indica há quanto tempo o fluxo está sem novidades. A latência de ingestão indica quanto tempo um evento levou para chegar. O MarketPulse acompanha esses dois sinais, além da taxa de eventos, cobertura e reconexões.',
    stack:'Tecnologias', backend:'Processamento', storage:'Armazenamento', ui:'Interface', ops:'Observabilidade',
    try:'Experimente na simulação', tryText:'Às 09:05 UTC, a última atualização levou 125 ms para chegar. O percentil 95 (p95) da sessão era de 145 ms. Avance um minuto. A nova atualização levou 890 ms e o p95 da sessão também subiu para 890 ms.',
  },
  ja: {
    ...sharedCopy.ja,
    title:'MarketPulse ケーススタディ · Maurício Taguchi',
    description:'BTC/USDTの12分間の模擬データで、MarketPulseがBinanceからのデータ受信の遅延を測る仕組みを確認できます。',
    caseKicker:'ケーススタディ / データエンジニアリング',
    caseLead:'デモでは、BTC/USDTのデータ受信の遅延が09:05から09:06（UTC）にかけて125ミリ秒から890ミリ秒に増えます。ブラウザーでは架空の12分間のデータを再生します。アプリ本体では、サーバーがBinanceからリアルタイムで価格を取得できます。',
    caption:'MarketPulseのデモモード。画像を選択するとダッシュボード全体を表示できます。ブラウザー版リプレイは別の固定サンプルを使用しています。', alt:'1分足、出来高、パイプラインの状態を示すMarketPulseのダッシュボード全体を開く',
    problem:'課題', problemText:'再接続時には価格チャートに欠損が生じることがあり、重複した更新は出来高を歪めます。相場の値動きを読み取るには、配信の遅れや中断も把握する必要があります。',
    implementation:'イベントを画面に届ける仕組み',
    ingest:'JavaサービスがBinance Spotの約定、ティッカー、ローソク足を受信します。時刻をUTCに統一し、重複を取り除き、トピックごとに更新へバージョン番号を付けます。',
    persist:'Redisは直近のスナップショットと形成中の足を保持します。PostgreSQLは確定足を冪等に保存し、バックエンドはトランザクションのコミット後に確定足を配信します。',
    stream:'ReactはRESTで初期状態を読み込み、その後はWebSocket/STOMPで更新を受け取ります。切断後、バックエンドは直近の足をBinanceのREST履歴と照合して欠損を補います。',
    measure:'データ配信の状態を読む', measureText:'最終更新からの経過時間は、配信がどれだけ途絶えているかを示します。取り込み遅延は、イベントの発生から受信までの時間です。MarketPulseはこれらとともに、処理件数、データの網羅率、再接続回数を追跡します。',
    stack:'使用技術', backend:'処理', storage:'ストレージ', ui:'画面', ops:'監視',
    try:'リプレイで確認する', tryText:'09:05（UTC）時点では、直近の更新が届くまでに125ミリ秒かかり、セッション全体の遅延の95パーセンタイル値（p95）は145ミリ秒でした。1分進めてみてください。次の更新には890ミリ秒かかり、p95も890ミリ秒に上がります。',
  },
};
setUpLanguage(translations, t => { document.getElementById('screen').alt = t.alt; });
