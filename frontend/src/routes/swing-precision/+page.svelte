<script lang="ts">
  import { onMount } from 'svelte';
  import { slide } from 'svelte/transition';
  import UplotChart from '$lib/components/charts/UplotChart.svelte';

  const fmt = (v: number | null | undefined, decimals = 2) =>
    v != null ? v.toFixed(decimals) : '—';

  let scanning = false;
  let loading = false;
  let results: any[] = [];
  let expandedTicker: string | null = null;
  let chartDataStore: Record<string, any> = {};
  
  // Get today's date in YYYY-MM-DD format
  const today = new Date().toISOString().split('T')[0];
  let selectedDate = today;

  // Function to run a new scan
  async function runNewScan() {
    scanning = true;
    results = [];
    expandedTicker = null;
    chartDataStore = {};
    try {
      const response = await fetch(`/api/v1/analysis/scan/swing-precision`);
      if (!response.ok) throw new Error('Scan failed');
      results = await response.json();
      selectedDate = today; // Reset date to today after a new scan
    } catch (error) {
      console.error(error);
    } finally {
      scanning = false;
    }
  }

  // Function to load data for a specific date
  async function loadByDate() {
    loading = true;
    results = [];
    expandedTicker = null;
    chartDataStore = {};
    try {
      const response = await fetch(`/api/v1/analysis/scan/swing-precision/${selectedDate}`);
      if (!response.ok) throw new Error('Failed to load data for the selected date');
      results = await response.json();
    } catch (error) {
      console.error(error);
    } finally {
      loading = false;
    }
  }

  async function toggleExpand(ticker: string) {
    if (expandedTicker === ticker) {
      expandedTicker = null;
    } else {
      expandedTicker = ticker;
      if (!chartDataStore[ticker]) {
        try {
          const response = await fetch(`/api/v1/charts/swing-chart/${ticker}`);
          if (!response.ok) throw new Error('Failed to fetch chart data');
          chartDataStore[ticker] = await response.json();
        } catch (e) {
          console.error(e);
          chartDataStore[ticker] = { error: e.message };
        }
      }
    }
  }

  onMount(() => {
    // Load today's data on initial mount
    loadByDate();
  });
</script>

<div class="p-4 md:p-8 bg-gray-900 min-h-screen text-gray-100">
  <div class="max-w-7xl mx-auto">
    
    <!-- Header Card -->
    <div class="bg-gray-800 rounded-xl shadow-2xl p-6 mb-8">
      <div class="flex flex-col md:flex-row justify-between items-center">
        <div class="mb-4 md:mb-0 text-center md:text-left">
          <h1 class="text-2xl font-bold text-white">Swing Precision</h1>
          <p class="text-gray-400">
            Visualizza le scansioni giornaliere o avviane una nuova.
          </p>
        </div>
        <div class="flex items-center gap-4">
          <button
            on:click={runNewScan}
            disabled={scanning}
            class="scan-button"
            class:scanning
          >
            {#if scanning}
              <div class="spinner"></div>
              Scansione...
            {:else}
              Avvia Nuova Scansione
            {/if}
          </button>
        </div>
      </div>
      <div class="border-t border-gray-700 mt-4 pt-4 flex flex-col md:flex-row items-center justify-center gap-4">
        <label for="scan-date" class="font-semibold text-gray-300">Visualizza una data passata:</label>
        <input type="date" id="scan-date" bind:value={selectedDate} class="bg-gray-700 text-white rounded-md p-2 border border-gray-600 focus:ring-orange-500 focus:border-orange-500">
        <button on:click={loadByDate} disabled={loading} class="scan-button">
          {#if loading}
            <div class="spinner"></div>
            Caricamento...
          {:else}
            Carica
          {/if}
        </button>
      </div>
    </div>

    <!-- Results Table -->
    {#if results.length > 0}
      <div class="table-container">
        <table class="results-table">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>Prezzo alla Scansione</th>
              <th>Variazione</th>
              <th>Segnale</th>
              <th>Stop Loss Suggerito</th>
              <th class="details-cell">Dettagli</th>
            </tr>
          </thead>
          <tbody>
            {#each results as result (result.ticker)}
              <tr 
                on:click={() => toggleExpand(result.ticker)}
              >
                <td>
                  <span class="font-bold text-lg text-white">{result.ticker}</span>
                </td>
                <td>
                  <span class="text-gray-300">€{fmt(result.price)}</span>
                </td>
                <td>
                  <span class:text-green-400={result.price_change_percent > 0} class:text-red-400={result.price_change_percent < 0}>
                    {result.price_change_percent != null ? fmt(result.price_change_percent) + '%' : '—'}
                  </span>
                </td>
                <td>
                  <span class="signal-chip"
                    class:buy={result.status === 'buy'}
                    class:hold={result.status === 'hold'}
                  >
                    {result.status.toUpperCase()}
                  </span>
                </td>
                <td>
                  <span class="text-red-400 font-semibold">€{fmt(result.stop_loss)}</span>
                </td>
                <td class="details-cell">
                  <svg class="details-icon" class:expanded={expandedTicker === result.ticker} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd" />
                  </svg>
                </td>
              </tr>
              {#if expandedTicker === result.ticker}
              <tr class="details-row" transition:slide>
                <td colspan="6">
                  <div class="details-content grid grid-cols-1 md:grid-cols-2 gap-8">
                    <!-- Left Column: Text Details -->
                    <div>
                      <h4 class="text-md font-semibold text-orange-400 mb-3">Dettagli Indicatori</h4>
                      <ul>
                        <li>
                          <span>Prezzo (Scan / Attuale):</span>
                          <span class="font-mono">€{fmt(result.price)} / {result.current_price != null ? '€' + fmt(result.current_price) : '—'}</span>
                        </li>
                        <li>
                          <span>Prezzo / SMA 50:</span>
                          <span class="font-mono">{fmt(result.price)} / {fmt(result.sma50)}</span>
                        </li>
                        <li>
                          <span>Prezzo / SMA 200:</span>
                          <span class="font-mono">{fmt(result.price)} / {fmt(result.sma200)}</span>
                        </li>
                        <li>
                          <span>RSI (7):</span>
                          <span class="font-mono">{fmt(result.rsi)}</span>
                        </li>
                        <li>
                          <span>MACD / Signal Line:</span>
                          <span class="font-mono">{fmt(result.macd)} / {fmt(result.signal)}</span>
                        </li>
                      </ul>
                    </div>
                    <!-- Right Column: Chart -->
                    <div>
                      {#if chartDataStore[result.ticker] && !chartDataStore[result.ticker].error}
                        {#if chartDataStore[result.ticker]?.data}
                          <UplotChart
                            timestamps={chartDataStore[result.ticker].data.dates.map((d: string) => new Date(d).getTime() / 1000)}
                            open={chartDataStore[result.ticker].data.open}
                            high={chartDataStore[result.ticker].data.high}
                            low={chartDataStore[result.ticker].data.low}
                            close={chartDataStore[result.ticker].data.close}
                            sma50={chartDataStore[result.ticker].indicators?.sma_50 ?? null}
                            sma200={chartDataStore[result.ticker].indicators?.sma_200 ?? null}
                            rsi={chartDataStore[result.ticker].indicators?.rsi_7 ?? null}
                            macd={chartDataStore[result.ticker].indicators?.macd ?? null}
                            macdSignal={chartDataStore[result.ticker].indicators?.macd_signal ?? null}
                          />
                        {/if}
                      {:else if chartDataStore[result.ticker] && chartDataStore[result.ticker].error}
                        <p class="text-red-400">Error loading chart data.</p>
                      {:else}
                        <p>Loading chart...</p>
                      {/if}
                    </div>
                  </div>
                </td>
              </tr>
            {/if}
            {/each}
          </tbody>
        </table>
      </div>
        {:else if !scanning && !loading}
          <p class="text-center text-gray-500 mt-8 text-lg">Nessun risultato trovato per la data selezionata. Avvia una nuova scansione o scegli un'altra data.</p>
        {/if}
    
      </div>
    </div>
    
    <style>
      /* Styles remain the same */
      .scan-button {
        background-color: #ff7f00;
        color: white;
        font-weight: 500;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        transition: background-color 0.3s ease;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border: none;
        cursor: pointer;
      }
      .scan-button:hover {
        background-color: #e66f00;
      }
      .scan-button.scanning, .scan-button:disabled {
        background-color: #4a5568;
        cursor: not-allowed;
      }
      .spinner {
        animation: spin 1s linear infinite;
        border: 2px solid rgba(255, 255, 255, 0.3);
        border-top-color: white;
        border-radius: 50%;
        height: 1rem;
        width: 1rem;
        margin-right: 0.75rem;
      }
      @keyframes spin {
        to {
          transform: rotate(360deg);
        }
      }

      .table-container {
        background-color: #2d3748; /* bg-gray-800 */
        border-radius: 0.75rem; /* rounded-xl */
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04); /* shadow-xl */
        overflow: hidden;
        margin-top: 2rem;
      }
      .results-table {
        min-width: 100%;
        line-height: 1.5;
      }
      .results-table thead {
        background-color: #1a202c; /* bg-gray-900 */
      }
      .results-table th {
        padding: 0.75rem 1.5rem; /* px-6 py-3 */
        text-align: left;
        font-size: 0.75rem; /* text-xs */
        font-weight: 600; /* font-semibold */
        color: #a0aec0; /* text-gray-400 */
        text-transform: uppercase;
        letter-spacing: 0.05em; /* tracking-wider */
      }
      .results-table tbody tr {
        border-bottom: 1px solid #4a5568; /* border-b border-gray-700 */
        cursor: pointer;
        transition: background-color 0.2s ease-in-out;
      }
      .results-table tbody tr:hover {
        background-color: #4a5568; /* hover:bg-gray-700 */
      }
      .results-table td {
        padding: 1rem 1.5rem; /* px-6 py-4 */
      }
      .signal-chip {
        padding: 0.25rem 0.75rem; /* px-3 py-1 */
        font-size: 0.75rem; /* text-xs */
        font-weight: 700; /* font-bold */
        border-radius: 9999px; /* rounded-full */
      }
      .signal-chip.buy {
        background-color: #38a169; /* bg-green-500 */
        color: white;
      }
      .signal-chip.hold {
        background-color: #d69e2e; /* bg-yellow-500 */
        color: #1a202c; /* text-gray-900 */
      }
      .details-cell {
        text-align: center;
      }
      .details-icon {
        height: 1.25rem; /* h-5 */
        width: 1.25rem; /* w-5 */
        color: #a0aec0; /* text-gray-400 */
        margin: 0 auto;
        transition: transform 0.3s ease;
      }
        .details-icon.expanded {
          transform: rotate(180deg);
        }
        .details-row td {
          padding: 0;
          background-color: #1a202c; /* bg-gray-900 */
        }
        .details-content {
          padding: 1.5rem; /* p-6 */
        }
        .details-content h4 {
          font-size: 1rem; /* text-md */
          font-weight: 600; /* font-semibold */
          color: #dd6b20; /* text-orange-500 */
          margin-bottom: 0.75rem; /* mb-3 */
        }
        .details-content ul {
          list-style: none;
          padding: 0;
          margin: 0;
          space-y: 0.5rem;
        }
        .details-content li {
          display: flex;
          justify-content: space-between;
          background-color: #2d3748; /* bg-gray-800 */
          padding: 0.75rem;
          border-radius: 0.375rem; /* rounded-md */
        }
        .details-content li span:first-child {
          color: #a0aec0; /* text-gray-400 */
        }
      </style>