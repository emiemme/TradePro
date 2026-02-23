<script lang="ts">
  import { onMount, createEventDispatcher } from 'svelte';
  import { Chart, CandlestickSeries, HistogramSeries } from 'svelte-lightweight-charts';
  import { getChartData } from '$lib/api/charts';

  export let symbol: string;
  export let timeframe: string = '3mo';
  export let indicators: Record<string, boolean> = {};

  let chart: any;
  let candlestickData: any[] = [];
  let volumeData: any[] = [];
  let chartError: string | null = null;
  const dispatch = createEventDispatcher();

  async function loadData() {
    try {
      chartError = null;
      dispatch('loading', true);
      
      const activeIndicators = Object.keys(indicators).filter(k => indicators[k]);
      const rawData = await getChartData(symbol, timeframe, activeIndicators);

      if (!rawData || !rawData.data || !Array.isArray(rawData.data.dates)) {
        throw new Error("Invalid data format from API");
      }
      
      const data = rawData.data.dates.map((date, i) => ({
        time: new Date(date).getTime() / 1000,
        open: rawData.data.open[i],
        high: rawData.data.high[i],
        low: rawData.data.low[i],
        close: rawData.data.close[i],
      }));

      candlestickData = data;
      
      const volume = rawData.data.dates.map((date, i) => ({
        time: (new Date(date)).getTime() / 1000,
        value: rawData.data.volume[i],
        color: rawData.data.close[i] > rawData.data.open[i] ? 'rgba(0, 150, 136, 0.5)' : 'rgba(255, 82, 82, 0.5)',
      }));

      volumeData = volume;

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

  $: if (symbol && timeframe && typeof window !== 'undefined') {
    loadData();
  }
  
  $: if (indicators && typeof window !== 'undefined') {
    loadData();
  }

  const chartOptions = {
    layout: {
      background: { color: '#1a1a1a' },
      textColor: '#d1d4dc',
    },
    grid: {
      vertLines: { color: '#2a2a2a' },
      horzLines: { color: '#2a2a2a' },
    },
    timeScale: {
      timeVisible: true,
      secondsVisible: false,
    },
  };

  const candlestickSeriesOptions = {
    upColor: '#00b746',
    downColor: '#ef4444',
    borderDownColor: '#ef4444',
    borderUpColor: '#00b746',
    wickDownColor: '#ef4444',
    wickUpColor: '#00b746',
  };

</script>

<div class="chart-container">
  {#if chartError}
    <div class="error-message">{chartError}</div>
  {:else}
    <Chart
      options={chartOptions}
      on:init={e => (chart = e.detail.chart)}
    >
      <CandlestickSeries
        options={candlestickSeriesOptions}
        data={candlestickData}
      />
      <HistogramSeries
        options={{
          priceFormat: {
            type: 'volume',
          },
          priceScaleId: '', 
          scaleMargins: {
            top: 0.8,
            bottom: 0,
          }
        }}
        data={volumeData}
      />
    </Chart>
  {/if}
</div>

<style>
  .chart-container {
    width: 100%;
    height: 500px;
    position: relative;
  }
  .error-message {
    color: #ef4444;
    text-align: center;
    padding: 2rem;
  }
</style>