<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { browser } from '$app/environment';
  import resolveConfig from 'tailwindcss/resolveConfig';
  import tailwindConfig from '../../../../tailwind.config.js';

  const fullConfig = resolveConfig(tailwindConfig);
  const themeColors = fullConfig.theme.colors;

  export let title: string;
  export let data: string[];
  export let values: number[];
  export let signal: number[] | undefined = undefined;
  export let histogram: number[] | undefined = undefined;
  export let type: string;

  let chart: any = null;
  let error: string | null = null;
  let chartElement: HTMLElement;

  onMount(async () => {
    if (browser) {
      try {
        const ApexCharts = (await import('apexcharts')).default;
        if (values?.length && chartElement) {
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
    if (!values?.length) {
      error = 'No indicator data available';
      return;
    }

    const series = [];
    if (type === 'rsi') {
      series.push({
        name: title,
        data: values.map((val, i) => [new Date(data[i]).getTime(), val])
      });
    } else if (type === 'macd') {
      series.push(
        { name: 'MACD', type: 'line', data: values.map((val, i) => [new Date(data[i]).getTime(), val]) },
        { name: 'Signal', type: 'line', data: signal?.map((val, i) => [new Date(data[i]).getTime(), val]) || [] },
        { name: 'Histogram', type: 'bar', data: histogram?.map((val, i) => [new Date(data[i]).getTime(), val]) || [] }
      );
    }

    const options = {
      chart: {
        type: 'line',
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
      colors: getColors(type),
      stroke: {
        curve: 'smooth',
        width: 2
      },
      markers: { size: 0 },
      xaxis: {
        type: 'datetime',
        labels: { show: false },
        axisBorder: { show: false },
        axisTicks: { show: false }
      },
      yaxis: {
        labels: {
          formatter: (value: number) => value.toFixed(2),
          style: {
            colors: themeColors.neutral[400]
          }
        },
        opposite: true
      },
      tooltip: {
        theme: 'dark',
        x: { show: false },
      },
      legend: {
        show: type === 'macd',
        position: 'top',
        horizontalAlign: 'left',
        fontSize: '12px',
        labels: {
          colors: themeColors.neutral[400]
        }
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

  function getColors(type: string): string[] {
    if (type === 'rsi') {
      return [themeColors.secondary[500]];
    } else if (type === 'macd') {
      return [themeColors.primary[500], themeColors.error[500], themeColors.success[500]];
    }
    return [themeColors.neutral[400]];
  }
  
  $: if (browser && values?.length && chartElement) {
    createChart((window as any).ApexCharts);
  }
</script>

<div class="bg-neutral-800 rounded-xl shadow-lg p-4 border border-neutral-700 h-full">
  <h4 class="text-base font-bold text-white mb-3">{title}</h4>
  <div class="relative h-48">
    {#if error}
      <div class="absolute inset-0 flex items-center justify-center bg-error-900/50 rounded-lg border border-error-800">
        <div class="text-center p-4">
          <div class="text-error-400 mb-2 text-3xl">❌</div>
          <div class="text-sm text-white">{error}</div>
        </div>
      </div>
    {:else if values?.length > 0}
      <div bind:this={chartElement} class="w-full h-full"></div>
    {:else}
       <div class="absolute inset-0 flex items-center justify-center text-neutral-500">No data</div>
    {/if}
  </div>
</div>
