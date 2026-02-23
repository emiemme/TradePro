<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { browser } from '$app/environment';
  import resolveConfig from 'tailwindcss/resolveConfig';
  import tailwindConfig from '../../../../tailwind.config.js';

  const fullConfig = resolveConfig(tailwindConfig);
  const themeColors = fullConfig.theme.colors;

  export let data: {
    dates: string[];
    predicted_prices: number[];
    model_accuracy: number;
    model_type: string;
  };
  export let symbol: string;

  let chart: any = null;
  let error: string | null = null;
  let chartElement: HTMLElement;

  onMount(async () => {
    if (browser) {
      try {
        const ApexCharts = (await import('apexcharts')).default;
        if (data && chartElement) {
          createChart(ApexCharts);
        }
      } catch (err) {
        console.error('Failed to initialize ApexCharts:', err);
        error = 'Failed to initialize chart';
      }
    }
  });

  onDestroy(() => {
    if (chart) {
      chart.destroy();
    }
  });

  function createChart(ApexCharts: any) {
    if (!data?.predicted_prices || data.predicted_prices.length === 0) {
      error = 'No forecast data available';
      return;
    }

    const series = [{
      name: `Forecast (${data.model_type})`,
      data: data.dates.map((date, i) => [new Date(date).getTime(), data.predicted_prices[i]])
    }];

    const options = {
      chart: {
        type: 'area',
        height: '100%',
        width: '100%',
        toolbar: { show: false },
        zoom: { enabled: false },
        background: 'transparent',
        foreColor: themeColors.neutral[400]
      },
      theme: {
        mode: 'dark'
      },
      colors: [themeColors.warning[500]],
      stroke: {
        curve: 'smooth',
        width: 2
      },
      fill: {
        type: 'gradient',
        gradient: {
          shade: 'dark',
          type: 'vertical',
          shadeIntensity: 0.5,
          gradientToColors: [themeColors.warning[500], themeColors.neutral[900]],
          inverseColors: false,
          opacityFrom: 0.6,
          opacityTo: 0.1,
          stops: [0, 100]
        }
      },
      markers: { size: 0 },
      xaxis: {
        type: 'datetime',
        labels: {
          datetimeUTC: false,
          style: {
             colors: themeColors.neutral[400]
          }
        },
        axisBorder: { show: false },
        axisTicks: { show: false }
      },
      yaxis: {
        labels: {
          formatter: (value: number) => `$${value.toFixed(2)}`,
          style: {
            colors: themeColors.neutral[400]
          }
        },
        opposite: true
      },
      tooltip: {
        theme: 'dark',
        x: { format: 'dd MMM yyyy' },
      },
      legend: {
        show: false,
      },
      grid: {
        borderColor: themeColors.neutral[700],
        strokeDashArray: 4,
        xaxis: { lines: { show: false } },
        yaxis: { lines: { show: true } }
      }
    };

    if (chart) {
      chart.updateOptions(options);
    } else {
      chart = new ApexCharts(chartElement, options);
      chart.render();
    }
  }
  
  $: if (browser && data && chartElement) {
    createChart((window as any).ApexCharts);
  }
</script>

<div class="bg-neutral-800 rounded-xl shadow-lg p-6 border border-neutral-700">
  <div class="flex items-center justify-between mb-4">
    <h3 class="text-xl font-bold text-white">Price Forecast</h3>
    {#if data.model_accuracy}
    <div class="flex items-center space-x-2 text-sm text-warning-400">
      <div class="w-2 h-2 bg-warning-400 rounded-full"></div>
      <span>{data.model_accuracy.toFixed(1)}% acc.</span>
    </div>
    {/if}
  </div>

  <div class="relative h-96">
    {#if error}
      <div class="absolute inset-0 flex items-center justify-center bg-error-900/50 rounded-xl border border-error-800">
        <div class="text-center p-6">
          <div class="text-error-400 mb-3 text-4xl">❌</div>
          <div class="text-lg font-bold text-white mb-2">Chart Error</div>
          <div class="text-error-300">{error}</div>
        </div>
      </div>
    {:else}
      <div bind:this={chartElement} class="w-full h-full"></div>
    {/if}
  </div>
</div>
