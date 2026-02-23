<script lang="ts">
import { onMount } from 'svelte';
import { LineSeries, CandlestickSeries, Chart } from "lightweight-charts-svelte";

  export let data: any[] = []; // [timestamps(ms), opens, highs, lows, closes]
  export let chartType: 'candlestick' | 'line' = 'candlestick';

  $: ohlcData = data?.[0]?.length
    ? data[0].map((ts, i) => ({
        time: Math.floor(ts / 1000), // secondi
        open: data[1][i],
        high: data[2][i],
        low: data[3][i],
        close: data[4][i],
      }))
    : []; // se vuoto, niente serie viene creata

  $: lineData = ohlcData.map(d => ({ time: d.time, value: d.close }));
  
</script>

<Chart>
  {#if ohlcData.length > 0}
    {#if chartType === 'candlestick'}
      <CandlestickSeries data={ohlcData} />
    {:else}
      <LineSeries data={lineData} />
    {/if}
  {/if}
</Chart>

