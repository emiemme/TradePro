<script>
    import { page } from '$app/stores';
    import { onMount } from "svelte";
    import UplotChart from '$lib/components/charts/UplotChart.svelte';
    import { getChartData } from '$lib/api/charts';
    import { getTickerSentiment, getTrendingTickers } from '$lib/api/reddit';
    import { getIndicators, getValuation, getScore, getForecast, getCompleteAnalysis } from '$lib/api/analysis';

    let symbol = '';
    let loading = true;
    let analysisData = null;
    let activeTab = 'overview';
    let chartOhlc = { timestamps: [], open: [], high: [], low: [], close: [] };
    let chartSma50 = null, chartSma200 = null, chartRsi = null, chartMacd = null, chartMacdSignal = null;
    let chartError = null;
    let selectedPeriod = '3mo';
    let redditData = null;
    let trendingData = [];
    let redditLoading = false;
    let indicatorsData = null;
    let valuationData = null;
    let scoreData = null;
    let forecastData = null;
    let analysisLoading = false;
    let selectedChartType = 'candlestick'; // New state for chart type

    $: symbol = $page.params.symbol;

    onMount(async () => {
        await Promise.all([loadChartData(), loadAnalysis()]);
    });

    async function loadChartData() {
        try {
            chartError = null;
            const raw = await getChartData(symbol, selectedPeriod);
            const { dates, open, high, low, close } = raw.data;

            chartOhlc = {
                timestamps: dates.map(d => new Date(d).getTime() / 1000),
                open, high, low, close,
            };

            const ind = raw.indicators ?? {};
            chartSma50      = ind.sma_50      ?? null;
            chartSma200     = ind.sma_200     ?? null;
            chartRsi        = ind.rsi         ?? null;
            chartMacd       = ind.macd        ?? null;
            chartMacdSignal = ind.macd_signal ?? null;

        } catch (error) {
            console.error('Errore caricamento grafico:', error);
            chartError = 'Impossibile caricare i dati del grafico.';
        }
    }

    async function loadAnalysis() {
        loading = true;
        analysisLoading = true;
        try {
            let completeAnalysis = await getCompleteAnalysis(symbol, { period: '1d', include_forecast: true, forecast_days: 30, forecast_model: 'trend' });
            analysisData = {
                symbol: completeAnalysis.symbol,
                name: getCompanyName(completeAnalysis.symbol),
                price: completeAnalysis.last_price?.toFixed(2) || 'N/A',
                change: completeAnalysis.price_change?.toFixed(2) || '0.00',
                changePercent: completeAnalysis.price_change_percent?.toFixed(2) || '0.00',
                score: completeAnalysis.scoring?.overall_score || 71,
                valuation: completeAnalysis.valuation ? { pe: completeAnalysis.valuation.pe_ratio?.toFixed(2) || '--', pb: completeAnalysis.valuation.pb_ratio?.toFixed(2) || '--', ps: completeAnalysis.valuation.ps_ratio?.toFixed(2) || '--', marketCap: completeAnalysis.market_cap ? (completeAnalysis.market_cap / 1000000000).toFixed(1) + 'B' : '--', dividend: completeAnalysis.valuation.dividend_yield?.toFixed(2) || '--', } : { pe: '--', pb: '--', ps: '--', marketCap: '--', dividend: '--' },
                indicators: completeAnalysis.indicators || { rsi: '--', macd: '--', sma20: '--', sma50: '--' },
                forecast: completeAnalysis.forecast && completeAnalysis.forecast.expected_return ? { nextWeek: ((completeAnalysis.forecast.expected_return / 30) * 7).toFixed(2), nextMonth: completeAnalysis.forecast.expected_return.toFixed(2), nextQuarter: (completeAnalysis.forecast.expected_return * 3).toFixed(2), } : { nextWeek: '--', nextMonth: '--', nextQuarter: '--' },
                recommendation: completeAnalysis.scoring?.recommendation || 'HOLD'
            };
            indicatorsData = completeAnalysis.indicators;
            valuationData = completeAnalysis.valuation;
            scoreData = completeAnalysis.scoring;
            forecastData = completeAnalysis.forecast;
            await loadRedditData();
        } catch (error) {
            console.error('Errore nel caricamento:', error);
            analysisData = { symbol, name: getCompanyName(symbol), price: 'N/A', change: '0.00', changePercent: '0.00', score: 70, valuation: { pe: '--', pb: '--', ps: '--', marketCap: '--', dividend: '--' }, indicators: { rsi: '--', macd: '--', sma20: '--', sma50: '--' }, forecast: { nextWeek: '--', nextMonth: '--', nextQuarter: '--' }, recommendation: 'HOLD' };
        } finally {
            loading = false;
            analysisLoading = false;
        }
    }

    async function changePeriod(period) {
        selectedPeriod = period;
        await loadChartData();
    }

    function getCompanyName(sym) {
        const companies = { 'AAPL': 'Apple Inc.', 'MSFT': 'Microsoft Corporation', 'GOOGL': 'Alphabet Inc.', 'AMZN': 'Amazon.com Inc.', 'TSLA': 'Tesla Inc.', 'META': 'Meta Platforms Inc.', 'NVDA': 'NVIDIA Corporation', 'JPM': 'JPMorgan Chase & Co.', };
        return companies[sym] || sym;
    }

    function getScoreColor(score) { if (score >= 80) return '#00cc00'; if (score >= 60) return '#ff7f00'; return '#ff4444'; }
    function getRecommendationColor(rec) { if (rec === 'BUY' || rec === 'STRONG_BUY') return '#00cc00'; if (rec === 'HOLD') return '#ff7f00'; return '#ff4444'; }

    async function loadRedditData() {
        redditLoading = true;
        try {
            redditData = await getTickerSentiment(symbol);
            trendingData = await getTrendingTickers(10);
        } catch (error) {
            console.error('Errore caricamento dati Reddit:', error);
        } finally {
            redditLoading = false;
        }
    }
</script>

<div class="analysis-page">
    {#if loading}
        <div class="loading"><div class="spinner"></div><p>Caricamento analisi per {symbol}...</p></div>
    {:else if analysisData}
        <div class="header">
            <div class="header-left"><h1>{analysisData.symbol}</h1><h2>{analysisData.name}</h2></div>
            <div class="header-right">
                <div class="price"><span class="price-value">${analysisData.price}</span><span class="price-change" class:positive={parseFloat(analysisData.change) >= 0} class:negative={parseFloat(analysisData.change) < 0}>{parseFloat(analysisData.change) >= 0 ? '+' : ''}{analysisData.change}%</span></div>
                <div class="recommendation" style="background: {getRecommendationColor(analysisData.recommendation)}20; color: {getRecommendationColor(analysisData.recommendation)}">{analysisData.recommendation}</div>
            </div>
        </div>

        <div class="score-section">
            <div class="score-card">
                <div class="score-circle" style="background: conic-gradient({getScoreColor(analysisData.score)} {analysisData.score * 3.6}deg, #333 0deg)">
                    <div class="score-inner"><span class="score-value">{analysisData.score}</span><span class="score-label">Score</span></div>
                </div>
                <h3>Punteggio di Trading</h3><p>Basato su analisi tecnica e fondamentale</p>
            </div>
        </div>

        <div class="tabs">
            <button class="tab" class:active={activeTab === 'overview'} on:click={() => activeTab = 'overview'}>Panoramica</button>
            <button class="tab" class:active={activeTab === 'indicators'} on:click={() => activeTab = 'indicators'}>Indicatori</button>
            <button class="tab" class:active={activeTab === 'valuation'} on:click={() => activeTab = 'valuation'}>Valutazione</button>
            <button class="tab" class:active={activeTab === 'forecast'} on:click={() => activeTab = 'forecast'}>Previsioni</button>
            <button class="tab" class:active={activeTab === 'reddit'} on:click={() => activeTab = 'reddit'}>Reddit</button>
        </div>

        <div class="tab-content">
            {#if activeTab === 'overview'}
                <div class="overview-grid">
                    <div class="card">
                        <h3>Dati di Mercato</h3>
                        <div class="data-row"><span>Prezzo Attuale</span><span class="value">${analysisData.price}</span></div>
                        <div class="data-row"><span>Variazione</span><span class="value" class:positive={parseFloat(analysisData.change) >= 0} class:negative={parseFloat(analysisData.change) < 0}>{parseFloat(analysisData.change) >= 0 ? '+' : ''}{analysisData.change}%</span></div>
                        <div class="data-row"><span>Market Cap</span><span class="value">${analysisData.valuation.marketCap}</span></div>
                        <div class="data-row"><span>Dividendo</span><span class="value">{analysisData.valuation.dividend}%</span></div>
                    </div>
                    <div class="card chart-card">
                        <h3>Grafico Prezzo</h3>
                        {#if chartError}
                            <p>{chartError}</p>
                        {:else}
                            <UplotChart
                                timestamps={chartOhlc.timestamps}
                                open={chartOhlc.open}
                                high={chartOhlc.high}
                                low={chartOhlc.low}
                                close={chartOhlc.close}
                                chartType={selectedChartType}
                                sma50={chartSma50}
                                sma200={chartSma200}
                                rsi={chartRsi}
                                macd={chartMacd}
                                macdSignal={chartMacdSignal}
                            />
                        {/if}
                        <div class="chart-controls">
                            <div class="timeframe-buttons">
                                <button class="tf-btn" class:active={selectedPeriod === '5d'} on:click={() => changePeriod('5d')}>5D</button>
                                <button class="tf-btn" class:active={selectedPeriod === '1mo'} on:click={() => changePeriod('1mo')}>1M</button>
                                <button class="tf-btn" class:active={selectedPeriod === '3mo'} on:click={() => changePeriod('3mo')}>3M</button>
                                <button class="tf-btn" class:active={selectedPeriod === '1y'} on:click={() => changePeriod('1y')}>1A</button>
                                <button class="tf-btn" class:active={selectedPeriod === '2y'} on:click={() => changePeriod('2y')}>2A</button>
                            </div>
                            <div class="chart-type-buttons">
                                <button class="tf-btn" class:active={selectedChartType === 'candlestick'} on:click={() => selectedChartType = 'candlestick'}>Candele</button>
                                <button class="tf-btn" class:active={selectedChartType === 'line'} on:click={() => selectedChartType = 'line'}>Linea</button>
                            </div>
                        </div>
                    </div>
                </div>
            {/if}
        </div>
    {/if}
</div>

<style>
    .analysis-page { padding: 2rem; max-width: 1400px; margin: 0 auto; }
    .loading { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 400px; color: #888; }
    .spinner { width: 50px; height: 50px; border: 3px solid #333; border-top-color: #ff7f00; border-radius: 50%; animation: spin 1s linear infinite; margin-bottom: 1rem; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 2rem; flex-wrap: wrap; gap: 1rem; }
    .header-left h1 { font-size: 2.5rem; margin: 0; color: #ff7f00; }
    .header-left h2 { font-size: 1.2rem; color: #888; margin: 0.5rem 0 0; font-weight: normal; }
    .header-right { text-align: right; }
    .price-value { font-size: 2rem; font-weight: bold; color: #fff; }
    .price-change { display: block; font-size: 1rem; margin-top: 0.25rem; }
    .price-change.positive { color: #00cc00; }
    .price-change.negative { color: #ff4444; }
    .recommendation { display: inline-block; padding: 0.5rem 1.5rem; border-radius: 8px; font-weight: bold; border: 2px solid; margin-top: 0.5rem; }
    .score-card { background: #1a1a1a; border-radius: 16px; padding: 2rem; text-align: center; border: 1px solid #2a2a2a; margin-bottom: 2rem; }
    .score-circle { width: 150px; height: 150px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 1.5rem; }
    .score-inner { width: 120px; height: 120px; background: #1a1a1a; border-radius: 50%; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    .score-value { font-size: 2.5rem; font-weight: bold; color: #fff; }
    .score-label { font-size: 0.9rem; color: #888; }
    .tabs { display: flex; gap: 0.5rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
    .tab { padding: 0.75rem 1.5rem; background: #1a1a1a; border: 1px solid #333; border-radius: 8px; color: #888; cursor: pointer; transition: all 0.3s ease; }
    .tab:hover { border-color: #ff7f00; color: #fff; }
    .tab.active { background: #ff7f00; border-color: #ff7f00; color: #fff; }
    .card { background: #1a1a1a; border-radius: 12px; padding: 1.5rem; border: 1px solid #2a2a2a; }
    .card h3 { margin: 0 0 1.5rem; color: #ff7f00; font-size: 1.1rem; }
    .chart-card { min-height: 300px; }
    .chart-controls { display: flex; justify-content: space-between; align-items: center; margin-top: 1rem; }
    .timeframe-buttons, .chart-type-buttons { display: flex; gap: 0.5rem; }
    .tf-btn { padding: 0.5rem 1rem; background: transparent; border: 1px solid #333; border-radius: 4px; color: #888; cursor: pointer; font-size: 0.85rem; }
    .tf-btn:hover, .tf-btn.active { border-color: #ff7f00; color: #ff7f00; }
</style>
