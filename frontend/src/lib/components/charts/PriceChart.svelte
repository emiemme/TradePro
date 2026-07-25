<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { browser } from '$app/environment';
  import { colors as themeColors } from '$lib/theme';
  import ChartWrapper from '$lib/components/ui/ChartWrapper.svelte';

  export let data: {
    symbol: string;
    timeframe: string;
    data: {
      dates: string[];
      open: number[];
      high: number[];
      low: number[];
      close: number[];
      volume: number[];
    };
    indicators?: Record<string, number[]>;
  };

  export let showBollinger: boolean = false;
  export let loading: boolean = false;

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
        error = 'Impossibile inizializzare il grafico ApexCharts';
      }
    }
  });

  onDestroy(() => {
    if (chart) {
      chart.destroy();
    }
  });

  function createChart(ApexCharts: any) {
    if (!data?.data?.close || data.data.close.length === 0) {
      return;
    }

    const series = [{
      name: 'Prezzo Chiusura',
      data: data.data.dates.map((date, i) => [new Date(date).getTime(), data.data.close[i]])
    }];

    if (showBollinger && data.indicators) {
      const { bollinger_upper, bollinger_middle, bollinger_lower } = data.indicators;
      if (bollinger_upper && bollinger_middle && bollinger_lower) {
        series.push(
          { name: 'Bollinger Superiore', data: bollinger_upper.map((val, i) => [new Date(data.data.dates[i]).getTime(), val]) },
          { name: 'Bollinger Media', data: bollinger_middle.map((val, i) => [new Date(data.data.dates[i]).getTime(), val]) },
          { name: 'Bollinger Inferiore', data: bollinger_lower.map((val, i) => [new Date(data.data.dates[i]).getTime(), val]) }
        );
      }
    }

    const options = {
      chart: {
        type: 'line',
        height: '100%',
        width: '100%',
        toolbar: { show: false },
        zoom: { enabled: true },
        background: 'transparent',
        foreColor: themeColors.neutral[400]
      },
      theme: {
        mode: 'dark'
      },
      colors: showBollinger ? [themeColors.primary[500], themeColors.warning[500], themeColors.secondary[500], themeColors.warning[500]] : [themeColors.primary[500]],
      stroke: {
        curve: 'smooth',
        width: showBollinger ? [2, 1.5, 1.5, 1.5] : 2,
        dashArray: showBollinger ? [0, 4, 2, 4] : 0
      },
      markers: {
        size: 0,
        hover: { size: 5 }
      },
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
        show: showBollinger,
        position: 'top',
        horizontalAlign: 'center',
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
      chart.updateSeries(series);
    } else {
      chart = new ApexCharts(chartElement, options);
      chart.render();
      chart.updateSeries(series);
    }
  }

  $: if (browser && chartElement && data) {
    createChart((window as any).ApexCharts);
  }

  $: isEmpty = !loading && !error && (!data?.data?.close || data.data.close.length === 0);
</script>

<ChartWrapper {loading} {error} {isEmpty} title={data?.symbol ? `Prezzi per ${data.symbol}` : 'Grafico Prezzi'}>
  <div bind:this={chartElement} class="w-full h-full min-h-[350px]"></div>
</ChartWrapper>
