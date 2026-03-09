<script lang="ts">
  import { onMount, createEventDispatcher } from 'svelte';
  import { Chart, CandlestickSeries, LineSeries } from 'svelte-lightweight-charts';
  import { PUBLIC_API_URL } from '$env/static/public';

  export let symbol: string;

  let chart;
  let series = [];
  let candlestickData = [];
  let sma50Data = [];
  let sma200Data = [];
  let rsiData = [];
  let macdData = [];
  let macdSignalData = [];
  let chartError = null;

  const dispatch = createEventDispatcher();

  async function getSwingChartData(symbol) {
    const response = await fetch(`${PUBLIC_API_URL}/api/v1/charts/swing-chart/${symbol}`);
    if (!response.ok) {
      throw new Error('Failed to fetch swing chart data');
    }
    return response.json();
  }

  async function loadData() {
    try {
      chartError = null;
      dispatch('loading', true);
      const rawData = await getSwingChartData(symbol);

      const data = rawData.data.dates.map((date, i) => ({
        time: new Date(date).getTime() / 1000,
        open: rawData.data.open[i],
        high: rawData.data.high[i],
        low: rawData.data.low[i],
        close: rawData.data.close[i],
      }));
      candlestickData = data;

      sma50Data = rawData.indicators.sma_50.map((value, i) => ({
        time: data[i].time,
        value,
      })).filter(d => d.value > 0);

      sma200Data = rawData.indicators.sma_200.map((value, i) => ({
        time: data[i].time,
        value,
      })).filter(d => d.value > 0);
      
      rsiData = rawData.indicators.rsi_7.map((value, i) => ({
        time: data[i].time,
        value,
      }));

      macdData = rawData.indicators.macd.map((value, i) => ({
        time: data[i].time,
        value,
      }));

      macdSignalData = rawData.indicators.macd_signal.map((value, i) => ({
        time: data[i].time,
        value,
      }));

    } catch (e) {
      chartError = e.message || "Failed to load chart data.";
      console.error(e);
    } finally {
      dispatch('loading', false);
    }
  }

  onMount(() => {
    if (typeof window !== 'undefined') {
      loadData();
    }
  });

  const chartOptions = {
    layout: {
      background: { color: '#1a202c' }, // bg-gray-900
      textColor: '#d1d4dc',
    },
    grid: {
      vertLines: { color: '#2d3748' }, // bg-gray-800
      horzLines: { color: '#2d3748' },
    },
    timeScale: {
      timeVisible: true,
      secondsVisible: false,
      borderColor: '#4a5568',
    },
    rightPriceScale: {
      borderColor: '#4a5568',
    },
  };

</script>

<div class="chart-container">
  {#if chartError}
    <div class="error-message">{chartError}</div>
  {:else if candlestickData.length > 0}
    <Chart options={chartOptions}>
      <!-- Prezzo e Medie Mobili -->
      <CandlestickSeries data={candlestickData} options={{ upColor: '#38a169', downColor: '#ef4444', borderVisible: false, wickUpColor: '#38a169', wickDownColor: '#ef4444' }} />
      <LineSeries data={sma50Data} options={{ color: '#3b82f6', lineWidth: 2, title: 'SMA 50' }} />
      <LineSeries data={sma200Data} options={{ color: '#f97316', lineWidth: 2, title: 'SMA 200' }} />

      <!-- RSI -->
      <LineSeries data={rsiData} options={{ color: '#a78bfa', lineWidth: 2, title: 'RSI(7)', priceScaleId: 'rsi', scaleMargins: { top: 0.8, bottom: 0 } }} />

      <!-- MACD -->
      <LineSeries data={macdData} options={{ color: '#22d3ee', lineWidth: 2, title: 'MACD', priceScaleId: 'macd', scaleMargins: { top: 0.8, bottom: 0 } }} />
      <LineSeries data={macdSignalData} options={{ color: '#f472b6', lineWidth: 2, title: 'Signal', priceScaleId: 'macd' }} />
    </Chart>
  {:else}
    <div class="loading-message">Loading chart...</div>
  {/if}
</div>

<style>
  .chart-container {
    width: 100%;
    height: 350px;
    position: relative;
  }
  .error-message, .loading-message {
    color: #a0aec0;
    text-align: center;
    padding-top: 5rem;
  }
</style>