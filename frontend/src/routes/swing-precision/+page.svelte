<script lang="ts">
  import { getSwingPrecisionScan } from '$lib/api/swing_precision';
  import { slide } from 'svelte/transition';
  import SwingUplotChart from '$lib/components/charts/SwingUplotChart.svelte';
  import { PUBLIC_API_URL } from '$env/static/public';

  let scanning = false;
  let results: any[] = [];
  let expandedTicker: string | null = null;
  let chartDataStore: Record<string, any> = {};

  async function startScan() {
    scanning = true;
    results = [];
    expandedTicker = null;
    chartDataStore = {};
    try {
      results = await getSwingPrecisionScan();
    } catch (error) {
      console.error(error);
    } finally {
      scanning = false;
    }
  }

  async function toggleExpand(ticker: string) {
    if (expandedTicker === ticker) {
      expandedTicker = null;
    } else {
      expandedTicker = ticker;
      if (!chartDataStore[ticker]) {
        try {
          const response = await fetch(`${PUBLIC_API_URL}/api/v1/charts/swing-chart/${ticker}`);
          if (!response.ok) throw new Error('Failed to fetch chart data');
          chartDataStore[ticker] = await response.json();
        } catch (e) {
          console.error(e);
          chartDataStore[ticker] = { error: e.message };
        }
      }
    }
  }
</script>

<div class="p-4 md:p-8 bg-gray-900 min-h-screen text-gray-100">
  <div class="max-w-7xl mx-auto">
    
    <!-- Header Card -->
    <div class="bg-gray-800 rounded-xl shadow-2xl flex flex-col md:flex-row justify-between items-center p-6 mb-8">
      <div class="mb-4 md:mb-0">
        <h1 class="text-2xl font-bold text-white">Swing Precision</h1>
        <p class="text-gray-400">
          Scansiona i mercati per trovare opportunità basate sull'algoritmo <strong>Swing Precision</strong>.
        </p>
      </div>
      <button
        on:click={startScan}
        disabled={scanning}
        class="scan-button"
        class:scanning
      >
        {#if scanning}
          <div class="spinner"></div>
          Scansione...
        {:else}
          Avvia Scansione
        {/if}
      </button>
    </div>

    <!-- Results Table -->
    {#if results.length > 0}
      <div class="table-container">
        <table class="results-table">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>Prezzo Corrente</th>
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
                  <span class="text-gray-300">€{result.price.toFixed(2)}</span>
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
                  <span class="text-red-400 font-semibold">€{result.stop_loss.toFixed(2)}</span>
                </td>
                <td class="details-cell">
                  <svg class="details-icon" class:expanded={expandedTicker === result.ticker} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd" />
                  </svg>
                </td>
              </tr>
              {#if expandedTicker === result.ticker}
              <tr class="details-row" transition:slide>
                <td colspan="5">
                  <div class="details-content grid grid-cols-1 md:grid-cols-2 gap-8">
                    <!-- Left Column: Text Details -->
                    <div>
                      <h4 class="text-md font-semibold text-orange-400 mb-3">Dettagli Indicatori</h4>
                      <ul>
                        <li>
                          <span>Prezzo / SMA 50:</span>
                          <span class="font-mono">{result.price.toFixed(2)} / {result.sma50.toFixed(2)}</span>
                        </li>
                        <li>
                          <span>Prezzo / SMA 200:</span>
                          <span class="font-mono">{result.price.toFixed(2)} / {result.sma200.toFixed(2)}</span>
                        </li>
                        <li>
                          <span>RSI (7):</span>
                          <span class="font-mono">{result.rsi.toFixed(2)}</span>
                        </li>
                        <li>
                          <span>MACD / Signal Line:</span>
                          <span class="font-mono">{result.macd.toFixed(2)} / {result.signal.toFixed(2)}</span>
                        </li>
                      </ul>
                    </div>
                    <!-- Right Column: Chart -->
                    <div>
                      {#if chartDataStore[result.ticker] && !chartDataStore[result.ticker].error}
                        <SwingUplotChart chartData={chartDataStore[result.ticker]} />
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
        {:else if !scanning}
          <p class="text-center text-gray-500 mt-8 text-lg">Nessun risultato trovato. Avvia la scansione per iniziare.</p>
        {/if}
    
      </div>
    </div>
    
    <style>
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
      .scan-button.scanning {
        background-color: #e66f00;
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