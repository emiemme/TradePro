<script>
    import { page } from '$app/stores';
    import { onMount } from "svelte";
    import { getCandlestickData } from '$lib/api/charts';
    import { getTickerSentiment, getTrendingTickers } from '$lib/api/reddit';
    import { getIndicators, getValuation, getScore, getForecast, getCompleteAnalysis } from '$lib/api/analysis';

    let symbol = '';
    let loading = true;
    let analysisData = null;
    let activeTab = 'overview';
    let candlestickData = [];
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

    $: symbol = $page.params.symbol;

    onMount(async () => {
        await Promise.all([loadChartData(), loadAnalysis()]);
    });

    async function loadChartData() {
        try {
            chartError = null;
            const data = await getCandlestickData(symbol, selectedPeriod);
            candlestickData = data.data || [];
        } catch (error) {
            console.error('Errore caricamento grafico:', error);
            chartError = 'Impossibile caricare i dati del grafico. Usa dati demo.';
            generateDemoCandlestickData();
        }
    }

    function generateDemoCandlestickData() {
        candlestickData = [];
        let price = 150;
        for (let i = 0; i < 30; i++) {
            const open = price;
            const close = price + (Math.random() - 0.5) * 10;
            const high = Math.max(open, close) + Math.random() * 5;
            const low = Math.min(open, close) - Math.random() * 5;
            price = close;
            candlestickData.push({ open, close, high, low });
        }
    }

    async function loadAnalysis() {
        loading = true;
        analysisLoading = true;
        try {
            // Prima prova a ottenere l'analisi completa con dati reali
            let completeAnalysis = null;
            try {
                completeAnalysis = await getCompleteAnalysis(symbol, {
                    period: '1d',
                    include_forecast: true,
                    forecast_days: 30,
                    forecast_model: 'trend'
                });
            } catch (error) {
                console.warn('Analisi completa non disponibile, uso dati separati:', error);
            }

            // Se abbiamo dati completi reali, li usiamo
            if (completeAnalysis) {
                analysisData = {
                    symbol: completeAnalysis.symbol,
                    name: getCompanyName(completeAnalysis.symbol),
                    price: completeAnalysis.last_price?.toFixed(2) || 'N/A',
                    change: completeAnalysis.price_change?.toFixed(2) || '0.00',
                    changePercent: completeAnalysis.price_change_percent?.toFixed(2) || '0.00',
                    score: completeAnalysis.scoring?.overall_score || 71,
                    valuation: completeAnalysis.valuation ? {
                        pe: completeAnalysis.valuation.pe_ratio?.toFixed(2) || '--',
                        pb: completeAnalysis.valuation.pb_ratio?.toFixed(2) || '--',
                        ps: completeAnalysis.valuation.ps_ratio?.toFixed(2) || '--',
                        marketCap: completeAnalysis.market_cap ? (completeAnalysis.market_cap / 1000000000).toFixed(1) + 'B' : '--',
                        dividend: completeAnalysis.valuation.dividend_yield?.toFixed(2) || '--',
                    } : {
                        pe: '--',
                        pb: '--',
                        ps: '--',
                        marketCap: '--',
                        dividend: '--',
                    },
                    indicators: completeAnalysis.indicators || {
                        rsi: '--',
                        macd: '--',
                        sma20: '--',
                        sma50: '--',
                    },
                    forecast: completeAnalysis.forecast && completeAnalysis.forecast.expected_return ? {
                        nextWeek: ((completeAnalysis.forecast.expected_return / 30) * 7).toFixed(2),
                        nextMonth: completeAnalysis.forecast.expected_return.toFixed(2),
                        nextQuarter: (completeAnalysis.forecast.expected_return * 3).toFixed(2),
                    } : {
                        nextWeek: '--',
                        nextMonth: '--',
                        nextQuarter: '--',
                    },
                    recommendation: completeAnalysis.scoring?.recommendation || 'HOLD'
                };

                // Salva anche i dati separati per compatibilità
                indicatorsData = completeAnalysis.indicators;
                valuationData = completeAnalysis.valuation;
                scoreData = completeAnalysis.scoring;
                forecastData = completeAnalysis.forecast;

            } else {
                // Fallback: usa dati separati come prima
                const [indicators, valuation, score, forecast] = await Promise.all([
                    getIndicators(symbol).catch(() => null),
                    getValuation(symbol).catch(() => null),
                    getScore(symbol).catch(() => null),
                    getForecast(symbol).catch(() => null)
                ]);

                indicatorsData = indicators;
                valuationData = valuation;
                scoreData = score;
                forecastData = forecast;

                analysisData = {
                    symbol,
                    name: getCompanyName(symbol),
                    price: 'N/A', // Nessun dato reale disponibile
                    change: '0.00',
                    changePercent: '0.00',
                    score: score?.overall_score || 70,
                    valuation: valuation || {
                        pe: '--',
                        pb: '--',
                        ps: '--',
                        marketCap: '--',
                        dividend: '--',
                    },
                    indicators: indicators || {
                        rsi: '--',
                        macd: '--',
                        sma20: '--',
                        sma50: '--',
                    },
                    forecast: forecast && forecast.expected_return ? {
                        nextWeek: ((forecast.expected_return / 30) * 7).toFixed(2),
                        nextMonth: forecast.expected_return.toFixed(2),
                        nextQuarter: (forecast.expected_return * 3).toFixed(2),
                    } : {
                        nextWeek: '--',
                        nextMonth: '--',
                        nextQuarter: '--',
                    },
                    recommendation: score?.recommendation || 'HOLD'
                };
            }

            await loadRedditData();
        } catch (error) {
            console.error('Errore nel caricamento:', error);
            // In caso di errore completo, mostra dati vuoti
            analysisData = {
                symbol,
                name: getCompanyName(symbol),
                price: 'N/A',
                change: '0.00',
                changePercent: '0.00',
                score: 70,
                valuation: {
                    pe: '--',
                    pb: '--',
                    ps: '--',
                    marketCap: '--',
                    dividend: '--',
                },
                indicators: {
                    rsi: '--',
                    macd: '--',
                    sma20: '--',
                    sma50: '--',
                },
                forecast: {
                    nextWeek: '--',
                    nextMonth: '--',
                    nextQuarter: '--',
                },
                recommendation: 'HOLD'
            };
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
        const companies = {
            'AAPL': 'Apple Inc.',
            'MSFT': 'Microsoft Corporation',
            'GOOGL': 'Alphabet Inc.',
            'AMZN': 'Amazon.com Inc.',
            'TSLA': 'Tesla Inc.',
            'META': 'Meta Platforms Inc.',
            'NVDA': 'NVIDIA Corporation',
            'JPM': 'JPMorgan Chase & Co.',
        };
        return companies[sym] || sym;
    }

    function getScoreColor(score) {
        if (score >= 80) return '#00cc00';
        if (score >= 60) return '#ff7f00';
        return '#ff4444';
    }

    function getRecommendationColor(rec) {
        if (rec === 'BUY' || rec === 'STRONG_BUY') return '#00cc00';
        if (rec === 'HOLD') return '#ff7f00';
        return '#ff4444';
    }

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
        <div class="loading">
            <div class="spinner"></div>
            <p>Caricamento analisi per {symbol}...</p>
        </div>
    {:else if analysisData}
        <div class="header">
            <div class="header-left">
                <h1>{analysisData.symbol}</h1>
                <h2>{analysisData.name}</h2>
            </div>
            <div class="header-right">
                <div class="price">
                    <span class="price-value">${analysisData.price}</span>
                    <span class="price-change" class:positive={parseFloat(analysisData.change) >= 0} class:negative={parseFloat(analysisData.change) < 0}>
                        {parseFloat(analysisData.change) >= 0 ? '+' : ''}{analysisData.change}%
                    </span>
                </div>
                <div class="recommendation" style="background: {getRecommendationColor(analysisData.recommendation)}20; color: {getRecommendationColor(analysisData.recommendation)}; border-color: {getRecommendationColor(analysisData.recommendation)}">
                    {analysisData.recommendation}
                </div>
            </div>
        </div>

        <div class="score-section">
            <div class="score-card">
                <div class="score-circle" style="background: conic-gradient({getScoreColor(analysisData.score)} {analysisData.score * 3.6}deg, #333 0deg)">
                    <div class="score-inner">
                        <span class="score-value">{analysisData.score}</span>
                        <span class="score-label">Score</span>
                    </div>
                </div>
                <h3>Punteggio di Trading</h3>
                <p>Basato su analisi tecnica e fondamentale</p>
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
                        <div class="data-row">
                            <span>Prezzo Attuale</span>
                            <span class="value">${analysisData.price}</span>
                        </div>
                        <div class="data-row">
                            <span>Variazione</span>
                            <span class="value" class:positive={parseFloat(analysisData.change) >= 0} class:negative={parseFloat(analysisData.change) < 0}>
                                {parseFloat(analysisData.change) >= 0 ? '+' : ''}{analysisData.change}%
                            </span>
                        </div>
                        <div class="data-row">
                            <span>Market Cap</span>
                            <span class="value">${analysisData.valuation.marketCap}</span>
                        </div>
                        <div class="data-row">
                            <span>Dividendo</span>
                            <span class="value">{analysisData.valuation.dividend}%</span>
                        </div>
                    </div>
                    <div class="card chart-card">
                        <h3>Grafico Prezzo</h3>
                        <div class="candlestick-chart">
                            {#each candlestickData as candle}
                                <div class="candle-wrapper">
                                    <div class="wick" style="height: {Math.abs(candle.high - candle.low) * 4}px;"></div>
                                    <div class="candle" class:bullish={candle.close > candle.open} class:bearish={candle.close < candle.open} style="height: {Math.abs(candle.close - candle.open) * 5}px;"></div>
                                </div>
                            {/each}
                        </div>
                        <div class="timeframe-buttons">
                            <button class="tf-btn" class:active={selectedPeriod === '5d'} on:click={() => changePeriod('5d')}>5D</button>
                            <button class="tf-btn" class:active={selectedPeriod === '1mo'} on:click={() => changePeriod('1mo')}>1M</button>
                            <button class="tf-btn" class:active={selectedPeriod === '3mo'} on:click={() => changePeriod('3mo')}>3M</button>
                            <button class="tf-btn" class:active={selectedPeriod === '1y'} on:click={() => changePeriod('1y')}>1A</button>
                            <button class="tf-btn" class:active={selectedPeriod === '2y'} on:click={() => changePeriod('2y')}>2A</button>
                        </div>
                    </div>
                </div>
            {:else if activeTab === 'indicators'}
                <div class="indicators-grid">
                    <div class="card">
                        <h3>Indicatori Tecnici</h3>
                        {#if analysisLoading}
                            <div class="loading-small">Caricamento...</div>
                        {:else}
                            <div class="data-row"><span>RSI (14)</span><span class="value">{indicatorsData?.rsi?.toFixed(2) || analysisData.indicators.rsi}</span></div>
                            <div class="data-row"><span>MACD</span><span class="value">{indicatorsData?.macd?.toFixed(2) || analysisData.indicators.macd}</span></div>
                            <div class="data-row"><span>SMA 20</span><span class="value">${indicatorsData?.sma_20?.toFixed(2) || analysisData.indicators.sma20}</span></div>
                            <div class="data-row"><span>SMA 50</span><span class="value">${indicatorsData?.sma_50?.toFixed(2) || analysisData.indicators.sma50}</span></div>
                            <div class="data-row"><span>ATR</span><span class="value">{indicatorsData?.atr?.toFixed(2) || '--'}</span></div>
                        {/if}
                    </div>
                    {#if scoreData}
                        <div class="card">
                            <h3>Score Breakdown</h3>
                            <div class="data-row"><span>Technical</span><span class="value" style="color: {getScoreColor(scoreData.technical_score)}">{scoreData.technical_score}</span></div>
                            <div class="data-row"><span>Valuation</span><span class="value" style="color: {getScoreColor(scoreData.valuation_score)}">{scoreData.valuation_score}</span></div>
                            <div class="data-row"><span>Sentiment</span><span class="value" style="color: {getScoreColor(scoreData.sentiment_score)}">{scoreData.sentiment_score}</span></div>
                            <div class="data-row"><span>Confidence</span><span class="value">{scoreData.confidence}%</span></div>
                        </div>
                    {/if}
                </div>
            {:else if activeTab === 'valuation'}
                <div class="valuation-grid">
                    <div class="card">
                        <h3>Metriche di Valutazione</h3>
                        {#if analysisLoading}
                            <div class="loading-small">Caricamento...</div>
                        {:else}
                            <div class="data-row"><span>P/E Ratio</span><span class="value">{valuationData?.pe_ratio?.toFixed(2) || analysisData.valuation.pe}</span></div>
                            <div class="data-row"><span>P/B Ratio</span><span class="value">{valuationData?.pb_ratio?.toFixed(2) || analysisData.valuation.pb}</span></div>
                            <div class="data-row"><span>P/S Ratio</span><span class="value">{valuationData?.ps_ratio?.toFixed(2) || analysisData.valuation.ps}</span></div>
                            <div class="data-row"><span>Market Cap</span><span class="value">${valuationData?.market_cap?.toFixed(0) || analysisData.valuation.marketCap}B</span></div>
                            <div class="data-row"><span>ROE</span><span class="value">{valuationData?.roe?.toFixed(2) || '--'}%</span></div>
                        {/if}
                    </div>
                </div>
            {:else if activeTab === 'forecast'}
                <div class="forecast-grid">
                    <div class="card forecast-card">
                        <h3>Previsioni AI</h3>
                        {#if analysisLoading}
                            <div class="loading-small">Caricamento...</div>
                        {:else if forecastData && forecastData.expected_return}
                            <div class="forecast-item"><span>Trend</span><span class="forecast-value" class:positive={forecastData.trend_direction === 'UP'}>{forecastData.trend_direction}</span></div>
                            <div class="forecast-item"><span>Expected Return</span><span class="forecast-value" class:positive={forecastData.expected_return >= 0}>{forecastData.expected_return >= 0 ? '+' : ''}{forecastData.expected_return.toFixed(2)}%</span></div>
                            <div class="forecast-item"><span>Risk Score</span><span class="forecast-value">{forecastData.risk_score?.toFixed(2) || '--'}</span></div>
                        {:else}
                            <div class="forecast-item"><span>Settimana</span><span class="forecast-value" class:positive={parseFloat(analysisData.forecast.nextWeek) >= 0}>{parseFloat(analysisData.forecast.nextWeek) >= 0 ? '+' : ''}{analysisData.forecast.nextWeek}%</span></div>
                            <div class="forecast-item"><span>Mese</span><span class="forecast-value" class:positive={parseFloat(analysisData.forecast.nextMonth) >= 0}>{parseFloat(analysisData.forecast.nextMonth) >= 0 ? '+' : ''}{analysisData.forecast.nextMonth}%</span></div>
                        {/if}
                    </div>
                </div>
            {:else if activeTab === 'reddit'}
                <div class="reddit-grid">
                    <div class="card">
                        <h3>Sentiment Reddit ({symbol})</h3>
                        {#if redditLoading}
                            <div class="loading-small">Caricamento...</div>
                        {:else if redditData}
                            <div class="reddit-sentiment-score" class:bullish={redditData.sentiment_label === 'BULLISH'} class:bearish={redditData.sentiment_label === 'BEARISH'}>
                                {redditData.sentiment_label}
                            </div>
                            <div class="reddit-stats">
                                <div class="stat"><span class="stat-value">{redditData.mentions_count}</span><span class="stat-label">Menzioni</span></div>
                                <div class="stat"><span class="stat-value">{redditData.average_sentiment}</span><span class="stat-label">Score</span></div>
                            </div>
                        {:else}
                            <p class="no-data">Dati non disponibili</p>
                        {/if}
                    </div>
                    <div class="card">
                        <h3>Trending su WSB</h3>
                        {#if trendingData.length > 0}
                            <div class="trending-list">
                                {#each trendingData as item}
                                    <div class="trending-item">
                                        <span class="ticker">{item.ticker}</span>
                                        <span class="mentions">{item.mentions} menzioni</span>
                                        <span class="sentiment" class:positive={item.avg_sentiment > 0} class:negative={item.avg_sentiment < 0}>
                                            {item.avg_sentiment > 0 ? '+' : ''}{item.avg_sentiment}
                                        </span>
                                    </div>
                                {/each}
                            </div>
                        {:else}
                            <p class="no-data">Trending non disponibile</p>
                        {/if}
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
    .data-row { display: flex; justify-content: space-between; padding: 0.75rem 0; border-bottom: 1px solid #2a2a2a; }
    .data-row:last-child { border-bottom: none; }
    .data-row span:first-child { color: #888; }
    .value { font-weight: 600; color: #fff; }
    .value.positive { color: #00cc00; }
    .value.negative { color: #ff4444; }
    .overview-grid, .indicators-grid, .valuation-grid, .forecast-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 1.5rem; }
    .chart-card { min-height: 300px; }
    .candlestick-chart { height: 180px; background: #0a0a0a; border-radius: 8px; display: flex; align-items: flex-end; justify-content: center; gap: 3px; padding: 10px; margin-bottom: 1rem; overflow: hidden; }
    .candle-wrapper { width: 10px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; position: relative; }
    .wick { width: 1px; background: #888; position: absolute; bottom: 50%; }
    .candle { width: 8px; border-radius: 1px; position: relative; z-index: 1; }
    .candle.bullish { background: #00cc00; }
    .candle.bearish { background: #ff4444; }
    .timeframe-buttons { display: flex; gap: 0.5rem; }
    .tf-btn { padding: 0.5rem 1rem; background: transparent; border: 1px solid #333; border-radius: 4px; color: #888; cursor: pointer; font-size: 0.85rem; }
    .tf-btn:hover, .tf-btn.active { border-color: #ff7f00; color: #ff7f00; }
    .forecast-card .forecast-item { display: flex; justify-content: space-between; padding: 1rem 0; border-bottom: 1px solid #2a2a2a; }
    .forecast-card .forecast-item:last-child { border-bottom: none; }
    .forecast-value { font-weight: 600; }
    .forecast-value.positive { color: #00cc00; }
    .forecast-value.negative { color: #ff4444; }
    .reddit-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 1.5rem; }
    .loading-small { color: #888; text-align: center; padding: 2rem; }
    .no-data { color: #666; text-align: center; font-style: italic; }
    .reddit-sentiment-score { font-size: 2rem; font-weight: bold; text-align: center; padding: 1.5rem; border-radius: 12px; margin-bottom: 1.5rem; background: #2a2a2a; color: #888; }
    .reddit-sentiment-score.bullish { background: rgba(0, 204, 0, 0.15); color: #00cc00; }
    .reddit-sentiment-score.bearish { background: rgba(255, 68, 68, 0.15); color: #ff4444; }
    .reddit-stats { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; }
    .reddit-stats .stat { text-align: center; }
    .reddit-stats .stat-value { display: block; font-size: 1.5rem; font-weight: bold; color: #fff; }
    .reddit-stats .stat-label { font-size: 0.85rem; color: #888; }
    .trending-list { display: flex; flex-direction: column; gap: 0.75rem; }
    .trending-item { display: flex; align-items: center; justify-content: space-between; padding: 0.75rem 1rem; background: #0a0a0a; border-radius: 8px; border: 1px solid #2a2a2a; }
    .trending-item .ticker { font-weight: bold; color: #ff7f00; font-size: 1.1rem; }
    .trending-item .mentions { color: #888; font-size: 0.9rem; }
    .trending-item .sentiment { font-weight: 600; min-width: 50px; text-align: right; }
    .trending-item .sentiment.positive { color: #00cc00; }
    .trending-item .sentiment.negative { color: #ff4444; }
</style>
