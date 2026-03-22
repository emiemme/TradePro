<script lang="ts">
  import { onMount, onDestroy, tick } from 'svelte';
  import uPlot from 'uplot';
  import 'uplot/dist/uPlot.min.css';

  export let timestamps: number[] = [];
  export let open: number[]       = [];
  export let high: number[]       = [];
  export let low: number[]        = [];
  export let close: number[]      = [];

  export let chartType: 'candlestick' | 'line' = 'candlestick';

  export let sma50:      number[] | null = null;
  export let sma200:     number[] | null = null;
  export let rsi:        number[] | null = null;
  export let macd:       number[] | null = null;
  export let macdSignal: number[] | null = null;

  let mainEl:  HTMLDivElement;
  let rsiEl:   HTMLDivElement;
  let macdEl:  HTMLDivElement;

  let mainPlot: uPlot | null = null;
  let rsiPlot:  uPlot | null = null;
  let macdPlot: uPlot | null = null;

  let showRsi  = false;
  let showMacd = false;

  // Evita loop infiniti nel sync zoom
  let syncing = false;

  function syncXScale(source: uPlot, scaleKey: string) {
    if (scaleKey !== 'x' || syncing) return;
    syncing = true;
    const min = source.scales.x.min!;
    const max = source.scales.x.max!;
    [mainPlot, rsiPlot, macdPlot].forEach(p => {
      if (p && p !== source) p.setScale('x', { min, max });
    });
    syncing = false;
  }

  // Y range calcolato da high/low visibili per il pannello principale
  function yRangeMain(u: uPlot): [number, number] {
    const idxs = u.series[0].idxs;
    const i0 = idxs ? idxs[0] : 0;
    const i1 = idxs ? idxs[1] : high.length - 1;
    let yMin = Infinity, yMax = -Infinity;
    for (let i = i0; i <= i1; i++) {
      if (high[i] > yMax) yMax = high[i];
      if (low[i]  < yMin) yMin = low[i];
    }
    if (!isFinite(yMin) || !isFinite(yMax)) return [0, 1];
    const pad = (yMax - yMin) * 0.05;
    return [yMin - pad, yMax + pad];
  }

  function candlestickPlugin(): uPlot.Plugin {
    return {
      hooks: {
        draw: (u) => {
          const { ctx } = u;
          const { left, top, width, height } = u.bbox;
          ctx.save();
          ctx.rect(left, top, width, height);
          ctx.clip();

          const idxs = u.series[0].idxs!;
          const bodyW = Math.max(2, Math.floor(width / (idxs[1] - idxs[0] + 1)) - 1);

          for (let i = idxs[0]; i <= idxs[1]; i++) {
            const x = u.valToPos(timestamps[i], 'x', true);
            const o = u.valToPos(open[i],  'y', true);
            const h = u.valToPos(high[i],  'y', true);
            const l = u.valToPos(low[i],   'y', true);
            const c = u.valToPos(close[i], 'y', true);

            ctx.strokeStyle = close[i] >= open[i] ? '#38a169' : '#ef4444';

            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(x, h); ctx.lineTo(x, l); ctx.stroke();

            ctx.lineWidth = bodyW;
            ctx.beginPath(); ctx.moveTo(x, o); ctx.lineTo(x, c); ctx.stroke();
          }
          ctx.restore();
        }
      }
    };
  }

  // Plugin che disegna linee orizzontali di riferimento (RSI 30/70)
  function hLinesPlugin(levels: number[], color = 'rgba(255,255,255,0.25)'): uPlot.Plugin {
    return {
      hooks: {
        draw: (u) => {
          const { ctx } = u;
          ctx.save();
          ctx.strokeStyle = color;
          ctx.lineWidth = 1;
          ctx.setLineDash([4, 4]);
          levels.forEach(level => {
            const y = u.valToPos(level, 'y', true);
            ctx.beginPath();
            ctx.moveTo(u.bbox.left, y);
            ctx.lineTo(u.bbox.left + u.bbox.width, y);
            ctx.stroke();
          });
          ctx.restore();
        }
      }
    };
  }

  const AXIS_STYLE: uPlot.Axis = {
    stroke: '#a0aec0',
    grid: { stroke: 'rgba(255,255,255,0.08)' },
    ticks: { stroke: 'rgba(255,255,255,0.08)' },
  };

  function buildMainPlot() {
    if (!mainEl || !timestamps.length) return;
    if (mainPlot) { mainPlot.destroy(); mainPlot = null; }

    const isCandlestick = chartType === 'candlestick';

    const series: uPlot.Series[] = [
      {},
      isCandlestick
        ? { label: 'Price', paths: () => null, points: { show: false } }
        : { label: 'Close', stroke: '#f97316', width: 2, points: { show: false } },
    ];

    const plotData: (number[] | null)[] = [timestamps, close];

    if (sma50)  { series.push({ label: 'SMA 50',  stroke: '#3b82f6', width: 1.5, points: { show: false } }); plotData.push(sma50); }
    if (sma200) { series.push({ label: 'SMA 200', stroke: '#f97316', width: 1.5, points: { show: false } }); plotData.push(sma200); }

    const opts: uPlot.Options = {
      width:   mainEl.clientWidth || 800,
      height:  360,
      padding: [10, 20, 0, 10],
      plugins: isCandlestick ? [candlestickPlugin()] : [],
      cursor:  { sync: { key: 'chart-panes' } },
      series,
      axes: [
        { ...AXIS_STYLE, show: false }, // X nascosta, la mostra il pannello in basso
        { ...AXIS_STYLE, size: 70 },
      ],
      scales: {
        x: { time: true },
        y: { auto: false, range: (u) => yRangeMain(u) },
      },
      hooks: {
        setScale: [(u, key) => syncXScale(u, key)],
      },
    };

    mainPlot = new uPlot(opts, plotData as uPlot.AlignedData, mainEl);
  }

  function buildRsiPlot() {
    if (!rsiEl || !rsi || !timestamps.length) return;
    if (rsiPlot) { rsiPlot.destroy(); rsiPlot = null; }

    const opts: uPlot.Options = {
      width:   rsiEl.clientWidth || 800,
      height:  120,
      padding: [5, 20, 0, 10],
      plugins: [hLinesPlugin([30, 70])],
      cursor:  { sync: { key: 'chart-panes' } },
      series: [
        {},
        { label: 'RSI', stroke: '#a78bfa', width: 1.5, points: { show: false } },
      ],
      axes: [
        { ...AXIS_STYLE, show: !showMacd }, // X visibile solo se è l'ultimo pannello
        { ...AXIS_STYLE, size: 70, values: (_u, vals) => vals.map(v => v?.toFixed(0) ?? '') },
      ],
      scales: {
        x: { time: true, min: mainPlot?.scales.x.min, max: mainPlot?.scales.x.max },
        y: { auto: false, range: () => [0, 100] },
      },
      hooks: {
        setScale: [(u, key) => syncXScale(u, key)],
      },
    };

    rsiPlot = new uPlot(opts, [timestamps, rsi] as uPlot.AlignedData, rsiEl);
  }

  function buildMacdPlot() {
    if (!macdEl || !macd || !macdSignal || !timestamps.length) return;
    if (macdPlot) { macdPlot.destroy(); macdPlot = null; }

    const opts: uPlot.Options = {
      width:   macdEl.clientWidth || 800,
      height:  120,
      padding: [5, 20, 0, 10],
      plugins: [hLinesPlugin([0])],
      cursor:  { sync: { key: 'chart-panes' } },
      series: [
        {},
        { label: 'MACD',   stroke: '#22d3ee', width: 1.5, points: { show: false } },
        { label: 'Signal', stroke: '#f472b6', width: 1.5, points: { show: false } },
      ],
      axes: [
        { ...AXIS_STYLE }, // X sempre visibile (è sempre l'ultimo pannello)
        { ...AXIS_STYLE, size: 70, values: (_u, vals) => vals.map(v => v?.toFixed(2) ?? '') },
      ],
      scales: {
        x: { time: true, min: mainPlot?.scales.x.min, max: mainPlot?.scales.x.max },
        y: { auto: true },
      },
      hooks: {
        setScale: [(u, key) => syncXScale(u, key)],
      },
    };

    macdPlot = new uPlot(opts, [timestamps, macd, macdSignal] as uPlot.AlignedData, macdEl);
  }

  async function toggleRsi() {
    showRsi = !showRsi;
    if (!showRsi) { rsiPlot?.destroy(); rsiPlot = null; }
    await tick();
    if (showRsi) buildRsiPlot();
    // Ricostruisce il pannello RSI per aggiornare la visibilità dell'asse X
    if (showRsi && showMacd) { await tick(); buildRsiPlot(); }
  }

  async function toggleMacd() {
    showMacd = !showMacd;
    if (!showMacd) { macdPlot?.destroy(); macdPlot = null; }
    await tick();
    if (showMacd) buildMacdPlot();
    // Aggiorna asse X del pannello RSI se presente
    if (showRsi && rsiPlot) { rsiPlot.destroy(); rsiPlot = null; await tick(); buildRsiPlot(); }
  }

  onMount(async () => { await tick(); buildMainPlot(); });

  onDestroy(() => {
    mainPlot?.destroy();
    rsiPlot?.destroy();
    macdPlot?.destroy();
  });

  $: if (mainEl && timestamps.length) buildMainPlot();
  $: chartType, buildMainPlot();
</script>

<div class="chart-wrapper">
  <!-- Toolbar indicatori -->
  <div class="indicator-toolbar">
    {#if rsi != null}
      <button class="ind-btn" class:active={showRsi} on:click={toggleRsi}>
        RSI
      </button>
    {/if}
    {#if macd != null && macdSignal != null}
      <button class="ind-btn" class:active={showMacd} on:click={toggleMacd}>
        MACD
      </button>
    {/if}
  </div>

  <!-- Pannello principale -->
  <div bind:this={mainEl} class="chart-pane main-pane"></div>

  <!-- Pannello RSI (opzionale) -->
  {#if showRsi && rsi != null}
    <div class="pane-label">RSI (14)</div>
    <div bind:this={rsiEl} class="chart-pane sub-pane"></div>
  {/if}

  <!-- Pannello MACD (opzionale) -->
  {#if showMacd && macd != null && macdSignal != null}
    <div class="pane-label">MACD</div>
    <div bind:this={macdEl} class="chart-pane sub-pane"></div>
  {/if}
</div>

<style>
  .chart-wrapper {
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 0;
    background: transparent;
  }

  .indicator-toolbar {
    display: flex;
    gap: 6px;
    padding: 6px 0;
  }

  .ind-btn {
    background: #2d3748;
    color: #a0aec0;
    border: 1px solid #4a5568;
    border-radius: 4px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s;
  }
  .ind-btn:hover  { background: #4a5568; color: #fff; }
  .ind-btn.active { background: #553c9a; border-color: #805ad5; color: #e9d8fd; }

  .pane-label {
    font-size: 11px;
    font-weight: 600;
    color: #718096;
    padding: 4px 0 0 4px;
    border-top: 1px solid #2d3748;
  }

  .chart-pane { width: 100%; }
  .main-pane  { height: 360px; }
  .sub-pane   { height: 120px; }

  :global(.chart-pane .u-wrap)    { background: transparent !important; }
  :global(.chart-pane .u-over)    { cursor: crosshair; }
  :global(.chart-pane .u-select)  { background: rgba(255,255,255,0.05); }
  :global(.chart-pane .u-legend)  {
    background: rgba(17,24,39,0.85);
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 11px;
  }
  :global(.chart-pane .u-legend .u-series th) { color: #d1d4dc; }
  :global(.chart-pane .u-legend .u-series td) { color: #fff; }
</style>
