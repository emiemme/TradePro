<script lang="ts">
  import { onMount, tick } from 'svelte';
  import uPlot from 'uplot';
  import 'uplot/dist/uPlot.min.css';

  export let chartData: any; // Raw chart data from the API
  let chartEl;
  let plot;

  // Function to draw candlesticks using a plugin
  function candlestickPlugin() {
    return {
      hooks: {
        draw: u => {
          const { ctx } = u;
          const { left, top, width, height } = u.bbox;
          ctx.save();
          ctx.rect(left, top, width, height);
          ctx.clip();
          
          const ohlc = u.data[1]; // Candlestick data is at index 1 in plotData
          const [ i0, i1 ] = u.series[0].idxs;

          for (let i = i0; i <= i1; i++) {
            const x     = u.valToPos(ohlc[0][i], 'x', true);
            const open  = u.valToPos(ohlc[1][i], 'y', true);
            const high  = u.valToPos(ohlc[2][i], 'y', true);
            const low   = u.valToPos(ohlc[3][i], 'y', true);
            const close = u.valToPos(ohlc[4][i], 'y', true);
            
            // Determine color based on open/close
            ctx.strokeStyle = close >= open ? '#38a169' : '#ef4444'; // Green for up, Red for down
            
            // Wick
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(x, high);
            ctx.lineTo(x, low);
            ctx.stroke();

            // Body
            ctx.lineWidth = 5;
            ctx.beginPath();
            ctx.moveTo(x, open);
            ctx.lineTo(x, close);
            ctx.stroke();
          }
          ctx.restore();
        }
      }
    };
  }

  onMount(async () => {
    await tick();
    if (chartEl && chartData && chartData.data) {
      const { dates, open, high, low, close } = chartData.data;
      const { sma_50, sma_200, rsi_7, macd, macd_signal } = chartData.indicators;
      
      const timestamps = dates.map(d => new Date(d).getTime() / 1000);

      const opts = {
        width: chartEl.clientWidth,
        height: 400,
        padding: [15, 15, 0, 15],
        plugins: [candlestickPlugin()], // Re-add plugin here
        series: [
          {}, // x-series
          { label: "Candlestick", paths: () => null }, // Use paths: () => null for custom drawing
          { label: "SMA 50", stroke: "#3b82f6", width: 1 },
          { label: "SMA 200", stroke: "#f97316", width: 1 },
          { label: "RSI", scale: "rsi", stroke: "#a78bfa", width: 1, show: false }, // Hidden by default
          { label: "MACD", scale: "macd", stroke: "#22d3ee", width: 1, show: false }, // Hidden by default
          { label: "Signal", scale: "macd", stroke: "#f472b6", width: 1, show: false }, // Hidden by default
        ],
        axes: [
          {}, // x-axis
          { // Price axis
            space: 40, 
            stroke: 'white', 
            grid: { stroke: "rgba(255,255,255,0.1)" },
          },
          { // RSI axis
            scale: 'rsi', 
            side: 1, 
            size: 60, 
            stroke: 'white', 
            grid: { stroke: "rgba(255,255,255,0.1)" },
          },
          { // MACD axis
            scale: 'macd', 
            side: 1, 
            size: 80, 
            stroke: 'white', 
            grid: { stroke: "rgba(255,255,255,0.1)" },
          },
        ],
        scales: {
          x: { time: true },
          y: { auto: true },
          rsi: { auto: true, range: [0, 100] },
          macd: { auto: true },
        }
      };

      const plotData = [
        timestamps,
        [timestamps, open, high, low, close], // Candlestick data for plugin
        sma_50,
        sma_200,
        rsi_7,
        macd,
        macd_signal,
      ];

      plot = new uPlot(opts, plotData, chartEl);
    }
  });
</script>

<div bind:this={chartEl} class="uplot-chart-container"></div>

<style>
  .uplot-chart-container {
    width: 100%;
    height: 400px;
  }
  /* Dark theme overrides for uPlot */
  :global(.u-legend .u-series th) { color: #d1d4dc; }
  :global(.u-legend .u-series td) { color: white; }
  :global(.u-axis.u-side-0 .u-ticks .u-grid, .u-axis.u-side-2 .u-ticks .u-grid) { border-color: rgba(255, 255, 255, 0.1); }
  :global(.u-axis.u-side-1 .u-ticks .u-grid, .u-axis.u-side-3 .u-ticks .u-grid) { border-color: rgba(255, 255, 255, 0.1); }
  :global(.u-axis .u-stroke) { color: #a0aec0; }
  :global(.u-legend) { background-color: rgba(26, 32, 44, 0.8); }
</style>