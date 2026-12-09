// A fixed fictional session. Each row holds close in USDT, volume in milli-BTC
// and elapsed milliseconds from the candle event to its ingestion.
const rows = [
  [64852, 1520, 110], [64886, 1260, 95], [64872, 1910, 130],
  [64935, 2210, 145], [64970, 1840, 105], [64952, 1630, 125],
  [64880, 3390, 890], [64898, 2740, 230], [64968, 2150, 155],
  [65030, 2610, 115], [65002, 1950, 120], [65056, 2320, 100],
];
const start = Date.UTC(2026, 0, 1, 9);
const openingPrice = 64820;

export const samples = rows.map(([close, volume, lag], minute) => {
  const eventTime = start + minute * 60000;
  return { open: minute ? rows[minute-1][0] : openingPrice, close, volume:volume/1000,
    eventTime, ingestedAt: eventTime + lag };
});

export function summarize(candles) {
  const current = candles[candles.length - 1];
  const delays = candles.map(item => item.ingestedAt - item.eventTime).sort((a,b) => a-b);
  return {
    price: current.close,
    change: (current.close / candles[0].open - 1),
    volume: candles.reduce((sum, item) => sum + item.volume, 0),
    p95: delays[Math.ceil(delays.length * 0.95) - 1],
  };
}
