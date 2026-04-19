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
    let supportResistance = null;
    let volumeAnalysis = null;
    let newsSentiment = null;
    let analysisLoading = false;
    let selectedChartType = 'candlestick';

    // AI Chat State
    let aiMessages = [];
    let aiLoading = false;
    let aiInput = '';
    let aiStreamedResponse = '';

    $: symbol = $page.params.symbol;

    onMount(async () => {
        await Promise.all([loadChartData(), loadAnalysis()]);
        // Trigger automatic initial analysis
        await startAiAnalysis("Effettua un'analisi rapida della situazione attuale.");
    });

    async function startAiAnalysis(prompt) {
        if (aiLoading) return;
        
        aiLoading = true;
        aiStreamedResponse = '';
        aiMessages = [...aiMessages, { role: 'user', content: prompt }];
        
        try {
            const response = await fetch('/api/v1/chat/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: prompt,
                    symbol: symbol,
                    history: aiMessages.slice(-5, -1)
                })
            });

            if (!response.ok) throw new Error('Errore connessione AI');

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                aiStreamedResponse += decoder.decode(value, { stream: true });
            }
            
            aiMessages = [...aiMessages, { role: 'assistant', content: aiStreamedResponse }];
            aiStreamedResponse = '';
        } catch (error) {
            aiMessages = [...aiMessages, { role: 'assistant', content: 'Impossibile connettersi all\'agente locale. Verifica che Ollama sia attivo.' }];
        } finally {
            aiLoading = false;
        }
    }

    async function handleAiSubmit() {
        if (!aiInput.trim()) return;
        const msg = aiInput;
        aiInput = '';
        await startAiAnalysis(msg);
    }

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
            supportResistance = completeAnalysis.support_resistance;
            volumeAnalysis = completeAnalysis.volume_analysis;
            newsSentiment = completeAnalysis.news_sentiment;
            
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
    function getRecommendationColor(rec) { 
        if (rec === 'BUY' || rec === 'STRONG_BUY' || rec === 'BULLISH' || rec === 'BULLISH') return '#00cc00'; 
        if (rec === 'HOLD' || rec === 'NEUTRAL') return '#ff7f00'; 
        if (rec === 'SELL' || rec === 'STRONG_SELL' || rec === 'BEARISH' || rec === 'BEARISH') return '#ff4444';
        return '#888';
    }
    function getSentimentColor(sentiment) { if (sentiment > 0.1) return '#00cc00'; if (sentiment < -0.1) return '#ff4444'; return '#888'; }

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

        <!-- RIGA 1: SCORE + MINI TILE SEZIONI -->
        <div class="dashboard-summary-row">
            <div class="score-card mini">
                <div class="score-circle-small" style="background: conic-gradient({getScoreColor(analysisData.score)} {analysisData.score * 3.6}deg, #333 0deg)">
                    <div class="score-inner-small"><span class="score-value-small">{analysisData.score}</span></div>
                </div>
                <span class="score-label-small">PRO Score</span>
            </div>

            <div class="summary-tiles-container">
                <button class="nav-tile" class:active={activeTab === 'overview'} on:click={() => activeTab = 'overview'}>
                    <span class="tile-label">Panoramica</span>
                    <span class="tile-value">${analysisData.price}</span>
                </button>
                <button class="nav-tile" class:active={activeTab === 'indicators'} on:click={() => activeTab = 'indicators'}>
                    <span class="tile-label">Indicatori</span>
                    <span class="tile-value" style="color: {getRecommendationColor(indicatorsData?.rsi_signal === 'neutral' ? 'HOLD' : (indicatorsData?.rsi_signal === 'oversold' ? 'BUY' : 'SELL'))}">
                        {indicatorsData?.rsi?.toFixed(0) || '--'} RSI
                    </span>
                </button>
                <button class="nav-tile" class:active={activeTab === 'smart-money'} on:click={() => activeTab = 'smart-money'}>
                    <span class="tile-label">Smart Money</span>
                    <span class="tile-value" style="color: {getRecommendationColor(volumeAnalysis?.signal)}">{volumeAnalysis?.signal || '--'}</span>
                </button>
                <button class="nav-tile" class:active={activeTab === 'valuation'} on:click={() => activeTab = 'valuation'}>
                    <span class="tile-label">Valutazione</span>
                    <span class="tile-value">{valuationData?.pe_ratio?.toFixed(1) || '--'} P/E</span>
                </button>
                <button class="nav-tile" class:active={activeTab === 'forecast'} on:click={() => activeTab = 'forecast'}>
                    <span class="tile-label">Previsioni</span>
                    <span class="tile-value" style="color: {getSentimentColor(forecastData?.expected_return)}">{forecastData?.expected_return?.toFixed(1) || '--'}%</span>
                </button>
                <button class="nav-tile" class:active={activeTab === 'news'} on:click={() => activeTab = 'news'}>
                    <span class="tile-label">News</span>
                    <span class="tile-value" style="color: {getSentimentColor(newsSentiment?.average_sentiment)}">{newsSentiment?.sentiment_label || '--'}</span>
                </button>
                <button class="nav-tile" class:active={activeTab === 'reddit'} on:click={() => activeTab = 'reddit'}>
                    <span class="tile-label">Reddit</span>
                    <span class="tile-value" style="color: {getSentimentColor(redditData?.sentiment_score)}">{redditData?.mention_count || '0'} Menz.</span>
                </button>
            </div>
        </div>

        <!-- CONTENUTO DETTAGLIATO (Grafici, Indicatori, ecc.) -->
        <div class="tab-content mb-8">
            {#if activeTab === 'overview'}
                <div class="overview-grid">
                    <div class="left-column">
                        <div class="card mb-4">
                            <h3>Dati di Mercato</h3>
                            <div class="data-row"><span>Prezzo Attuale</span><span class="value">${analysisData.price}</span></div>
                            <div class="data-row"><span>Variazione</span><span class="value" class:positive={parseFloat(analysisData.change) >= 0} class:negative={parseFloat(analysisData.change) < 0}>{parseFloat(analysisData.change) >= 0 ? '+' : ''}{analysisData.change}%</span></div>
                            <div class="data-row"><span>Market Cap</span><span class="value">${analysisData.valuation.marketCap}</span></div>
                            <div class="data-row"><span>Dividendo</span><span class="value">{analysisData.valuation.dividend}%</span></div>
                        </div>

                        {#if supportResistance}
                            <div class="card">
                                <h3>Livelli Chiave (S/R)</h3>
                                <div class="data-row"><span class="label-sr resistance">Resistenza</span><span class="value resistance">${supportResistance.resistance.toFixed(2)}</span></div>
                                <div class="data-row"><span class="label-sr pivot">Pivot Point</span><span class="value pivot">${supportResistance.pivot.toFixed(2)}</span></div>
                                <div class="data-row"><span class="label-sr support">Supporto</span><span class="value support">${supportResistance.support.toFixed(2)}</span></div>
                                
                                {#if supportResistance.all_resistances.length > 1}
                                    <div class="sr-list mt-4">
                                        <p class="text-xs text-gray-500 mb-1">Altre Resistenze</p>
                                        <div class="flex gap-2">
                                            {#each supportResistance.all_resistances.slice(1) as r}
                                                <span class="sr-tag resistance">${r.toFixed(2)}</span>
                                            {/each}
                                        </div>
                                    </div>
                                {/if}
                            </div>
                        {/if}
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

            {:else if activeTab === 'indicators'}
                {#if indicatorsData}
                    <div class="indicators-grid">
                        <div class="card">
                            <h3>Indicatori Tecnici</h3>
                            <div class="data-row"><span>RSI (14)</span><span class="value" style="color: {indicatorsData.rsi_signal === 'oversold' ? '#00cc00' : indicatorsData.rsi_signal === 'overbought' ? '#ff4444' : '#fff'}">{indicatorsData.rsi?.toFixed(2)} ({indicatorsData.rsi_signal})</span></div>
                            <div class="data-row"><span>MACD</span><span class="value">{indicatorsData.macd?.toFixed(2)}</span></div>
                            <div class="data-row"><span>MACD Signal</span><span class="value">{indicatorsData.macd_signal?.toFixed(2)}</span></div>
                            <div class="data-row"><span>SMA 20</span><span class="value">${indicatorsData.sma_20?.toFixed(2)}</span></div>
                            <div class="data-row"><span>SMA 50</span><span class="value">${indicatorsData.sma_50?.toFixed(2)}</span></div>
                            <div class="data-row"><span>SMA 200</span><span class="value">${indicatorsData.sma_200?.toFixed(2)}</span></div>
                            <div class="data-row"><span>ATR</span><span class="value">{indicatorsData.atr?.toFixed(4)}</span></div>
                        </div>
                    </div>
                {/if}

            {:else if activeTab === 'smart-money'}
                {#if volumeAnalysis}
                    <div class="volume-analysis">
                        <div class="card mb-4" style="border-left: 4px solid {getRecommendationColor(volumeAnalysis.signal)}">
                            <div class="flex justify-between items-center">
                                <h3>Flusso Smart Money</h3>
                                <div class="status-badge" style="background: {getRecommendationColor(volumeAnalysis.signal)}20; color: {getRecommendationColor(volumeAnalysis.signal)}">
                                    {volumeAnalysis.signal}
                                </div>
                            </div>
                            <p class="description">{volumeAnalysis.description}</p>
                        </div>

                        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <!-- MFI Card -->
                            <div class="card" title="Conosciuto anche come l'RSI ponderato per i volumi. Valori > 80 (Ipercomprato), < 20 (Ipervenduto).">
                                <div class="flex justify-between items-center mb-2">
                                    <div class="flex items-center gap-2">
                                        <h4>Money Flow Index (MFI)</h4>
                                        <span class="info-icon">ⓘ</span>
                                    </div>
                                    <div class="value-highlight">{volumeAnalysis.mfi?.toFixed(2) || '--'}</div>
                                </div>
                                
                                <!-- Visual Indicator for MFI -->
                                <div class="mfi-range-container">
                                    <div class="mfi-range-bar">
                                        <div class="mfi-marker" style="left: {volumeAnalysis.mfi}%"></div>
                                        <div class="zone zone-oversold"></div>
                                        <div class="zone zone-overbought"></div>
                                    </div>
                                    <div class="flex justify-between text-xs text-gray-500 mt-1">
                                        <span>0</span><span>20</span><span>50</span><span>80</span><span>100</span>
                                    </div>
                                </div>

                                {#if volumeAnalysis.mfi_history && volumeAnalysis.mfi_history.length > 0}
                                    <div class="sparkline-container mt-4">
                                        <p class="text-xs text-gray-500 mb-1">Trend Recente (20g)</p>
                                        <svg viewBox="0 0 200 40" class="sparkline">
                                            <polyline
                                                fill="none"
                                                stroke="#ff7f00"
                                                stroke-width="2"
                                                points="{volumeAnalysis.mfi_history.map((v, i) => `${(i * 200) / (volumeAnalysis.mfi_history.length - 1)},${40 - (v * 40) / 100}`).join(' ')}"
                                            />
                                        </svg>
                                    </div>
                                {/if}
                            </div>

                            <!-- OBV Card -->
                            <div class="card" title="On-Balance Volume: conferma il trend se sale col prezzo. Divergenze indicano debolezza.">
                                <div class="flex justify-between items-center mb-2">
                                    <div class="flex items-center gap-2">
                                        <h4>On-Balance Volume (OBV)</h4>
                                        <span class="info-icon">ⓘ</span>
                                    </div>
                                    <div class="value-highlight">{volumeAnalysis.obv?.toLocaleString() || '--'}</div>
                                </div>

                                {#if volumeAnalysis.obv_history && volumeAnalysis.obv_history.length > 1}
                                    {@const last = volumeAnalysis.obv_history[volumeAnalysis.obv_history.length - 1]}
                                    {@const first = volumeAnalysis.obv_history[0]}
                                    {@const isUp = last >= first}
                                    {@const validValues = volumeAnalysis.obv_history.filter(v => v !== null)}
                                    {@const min = Math.min(...validValues)}
                                    {@const max = Math.max(...validValues)}
                                    {@const range = max - min || 1}
                                    
                                    <div class="trend-indicator" style="color: {isUp ? '#00cc00' : '#ff4444'}">
                                        <span class="arrow">{isUp ? '▲' : '▼'}</span>
                                        <span>Trend Recente: {isUp ? 'Accumulazione' : 'Distribuzione'}</span>
                                    </div>

                                    <div class="sparkline-container mt-4">
                                        <p class="text-xs text-gray-500 mb-1">Trend Recente (20g)</p>
                                        <svg viewBox="0 0 200 40" class="sparkline">
                                            <polyline
                                                fill="none"
                                                stroke={isUp ? '#00cc00' : '#ff4444'}
                                                stroke-width="2"
                                                points="{volumeAnalysis.obv_history.map((v, i) => `${(i * 200) / (volumeAnalysis.obv_history.length - 1)},${40 - ((v - min) * 40) / range}`).join(' ')}"
                                            />
                                        </svg>
                                    </div>
                                {/if}
                            </div>
                        </div>
                    </div>
                {/if}

            {:else if activeTab === 'valuation'}
                {#if valuationData}
                    <div class="valuation-grid">
                        <div class="card">
                            <h3>Analisi Fondamentale</h3>
                            <div class="data-row"><span>P/E Ratio</span><span class="value">{valuationData.pe_ratio?.toFixed(2) || '--'}</span></div>
                            <div class="data-row"><span>P/B Ratio</span><span class="value">{valuationData.pb_ratio?.toFixed(2) || '--'}</span></div>
                            <div class="data-row"><span>P/S Ratio</span><span class="value">{valuationData.ps_ratio?.toFixed(2) || '--'}</span></div>
                            <div class="data-row"><span>ROE</span><span class="value">{valuationData.roe ? (valuationData.roe * 100).toFixed(2) + '%' : '--'}</span></div>
                            <div class="data-row"><span>Profit Margin</span><span class="value">{valuationData.profit_margin ? (valuationData.profit_margin * 100).toFixed(2) + '%' : '--'}</span></div>
                            <div class="data-row"><span>Revenue Growth</span><span class="value">{valuationData.revenue_growth ? (valuationData.revenue_growth * 100).toFixed(2) + '%' : '--'}</span></div>
                        </div>
                    </div>
                {/if}

            {:else if activeTab === 'forecast'}
                {#if forecastData}
                    <div class="forecast-section">
                        <div class="card mb-4">
                            <h3>Previsioni (Modello: {forecastData.model})</h3>
                            <div class="data-row"><span>Trend Atteso</span><span class="value" style="color: {getSentimentColor(forecastData.expected_return)}">{forecastData.trend_direction}</span></div>
                            <div class="data-row"><span>Rendimento Atteso (30g)</span><span class="value" style="color: {getSentimentColor(forecastData.expected_return)}">{forecastData.expected_return.toFixed(2)}%</span></div>
                            <div class="data-row"><span>Rischio (Score)</span><span class="value">{forecastData.risk_score.toFixed(2)}</span></div>
                        </div>
                    </div>
                {/if}

            {:else if activeTab === 'news'}
                {#if newsSentiment}
                    <div class="news-section">
                        <div class="card mb-4 flex justify-between items-center">
                            <div>
                                <h3>Sentiment Notizie</h3>
                                <p>Media calcolata su {newsSentiment.news_count} articoli recenti</p>
                            </div>
                            <div class="sentiment-gauge">
                                <div class="sentiment-label" style="color: {getSentimentColor(newsSentiment.average_sentiment)}">
                                    {newsSentiment.sentiment_label}
                                </div>
                                <div class="sentiment-value">{(newsSentiment.average_sentiment * 100).toFixed(1)}%</div>
                            </div>
                        </div>

                        <div class="news-list">
                            {#each newsSentiment.news_items as item}
                                <a href={item.link} target="_blank" class="news-card">
                                    <div class="news-header">
                                        <span class="news-publisher">{item.publisher}</span>
                                        <span class="news-date">{item.published_at ? new Date(item.published_at).toLocaleDateString() : 'Data N/A'}</span>
                                    </div>
                                    <h4>{item.title}</h4>
                                    <div class="news-footer">
                                        <span class="news-sentiment" style="color: {getSentimentColor(item.sentiment)}">
                                            {item.sentiment > 0.1 ? 'Bullish' : item.sentiment < -0.1 ? 'Bearish' : 'Neutral'}
                                        </span>
                                    </div>
                                </a>
                            {/each}
                        </div>
                    </div>
                {/if}

            {:else if activeTab === 'reddit'}
                <div class="reddit-section">
                    {#if redditLoading}
                        <p>Caricamento dati Reddit...</p>
                    {:else if redditData}
                        <div class="card mb-4">
                            <h3>Sentiment Reddit</h3>
                            <div class="data-row"><span>Menzioni Totali</span><span class="value">{redditData.mention_count}</span></div>
                            <div class="data-row"><span>Sentiment Medio</span><span class="value" style="color: {getSentimentColor(redditData.sentiment_score)}">{redditData.sentiment_score.toFixed(2)}</span></div>
                            <div class="data-row"><span>Label</span><span class="value">{redditData.sentiment_label}</span></div>
                        </div>
                    {/if}
                </div>
            {/if}
        </div>

        <!-- RIGA 3: ASK PRO AI ASSISTANT (Sotto i dati) -->
        <div class="ai-full-row mb-6">
            <div class="card ai-analyst-card wide">
                <div class="flex justify-between items-center mb-2">
                    <div class="flex items-center gap-2">
                        <span class="ai-badge">PRO AI</span>
                        <h3>IntelliTrade</h3>
                    </div>
                    <div class="status-dot-ai" class:pulsing={aiLoading}></div>
                </div>
                
                <div class="ai-chat-content-wide">
                    {#if aiMessages.length === 0 && !aiLoading}
                        <p class="text-gray-400">Inizializzazione analisi...</p>
                    {:else}
                        <div class="ai-history-horizontal">
                            {#each aiMessages as msg}
                                <div class="ai-bubble" class:user={msg.role === 'user'}>
                                    <span class="role-tag">{msg.role === 'user' ? 'Tu' : 'IntelliTrade'}:</span>
                                    <p>{msg.content}</p>
                                </div>
                                {/each}
                                {#if aiStreamedResponse}
                                <div class="ai-bubble assistant streamed">
                                    <span class="role-tag">IntelliTrade:</span>
                                    <p>{aiStreamedResponse}</p>
                                </div>
                                {/if}
                        </div>
                    {/if}
                </div>

                <form class="ai-input-form-inline" on:submit|preventDefault={handleAiSubmit}>
                    <input type="text" placeholder="Fai una domanda specifica su {symbol}..." bind:value={aiInput} disabled={aiLoading} />
                    <button type="submit" disabled={aiLoading || !aiInput.trim()}>
                        {aiLoading ? 'Analizzando...' : 'Invia'}
                    </button>
                </form>
            </div>
        </div>
    {/if}
</div>

<style>
    .analysis-page { padding: 2rem; max-width: 1600px; margin: 0 auto; }
    .loading { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 400px; color: #888; }
    .spinner { width: 50px; height: 50px; border: 3px solid #333; border-top-color: #ff7f00; border-radius: 50%; animation: spin 1s linear infinite; margin-bottom: 1rem; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 1rem; }
    .header-left h1 { font-size: 2.5rem; margin: 0; color: #ff7f00; }
    .header-left h2 { font-size: 1.2rem; color: #888; margin: 0.5rem 0 0; font-weight: normal; }
    .header-right { text-align: right; }
    .price-value { font-size: 2rem; font-weight: bold; color: #fff; }
    .price-change { display: block; font-size: 1rem; margin-top: 0.25rem; }
    .price-change.positive { color: #00cc00; }
    .price-change.negative { color: #ff4444; }
    .recommendation { display: inline-block; padding: 0.5rem 1.5rem; border-radius: 8px; font-weight: bold; border: 2px solid; margin-top: 0.5rem; }
    
    /* Dashboard Row 1: Tiles */
    .dashboard-summary-row { display: flex; gap: 1rem; margin-bottom: 1.5rem; overflow-x: auto; padding-bottom: 0.5rem; }
    .score-card.mini { background: #1a1a1a; border-radius: 12px; padding: 1rem; display: flex; flex-direction: column; align-items: center; border: 1px solid #2a2a2a; min-width: 120px; }
    .score-circle-small { width: 60px; height: 60px; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin-bottom: 0.5rem; }
    .score-inner-small { width: 50px; height: 50px; background: #1a1a1a; border-radius: 50%; display: flex; align-items: center; justify-content: center; }
    .score-value-small { font-size: 1.2rem; font-weight: bold; color: #fff; }
    .score-label-small { font-size: 0.75rem; color: #888; text-transform: uppercase; }

    .summary-tiles-container { display: flex; gap: 0.75rem; flex: 1; }
    .nav-tile { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 12px; padding: 1rem; display: flex; flex-direction: column; justify-content: center; align-items: flex-start; cursor: pointer; transition: all 0.3s; min-width: 140px; flex: 1; }
    .nav-tile:hover { border-color: #ff7f00; transform: translateY(-2px); }
    .nav-tile.active { border-color: #ff7f00; background: rgba(255, 127, 0, 0.05); box-shadow: 0 4px 15px rgba(255, 127, 0, 0.1); }
    .tile-label { font-size: 0.75rem; color: #888; margin-bottom: 0.25rem; text-transform: uppercase; }
    .tile-value { font-size: 1.1rem; font-weight: bold; color: #fff; }

    /* Dashboard Row 2: AI Wide */
    .ai-analyst-card.wide { border-left: 4px solid #ff7f00; background: #1a1a1a; padding: 1.25rem; }
    .ai-badge { background: #ff7f00; color: white; font-size: 0.7rem; font-weight: bold; padding: 2px 6px; border-radius: 4px; }
    .ai-chat-content-wide { background: #0c0c0c; border-radius: 8px; padding: 1rem; margin-bottom: 1rem; min-height: 80px; max-height: 250px; overflow-y: auto; }
    .ai-history-horizontal { display: flex; flex-direction: column; gap: 0.75rem; }
    .ai-bubble { font-size: 0.95rem; line-height: 1.5; color: #ddd; }
    .ai-bubble.user { color: #ff7f00; }
    .role-tag { font-weight: bold; margin-right: 0.5rem; text-transform: uppercase; font-size: 0.75rem; }
    .ai-input-form-inline { display: flex; gap: 0.5rem; }
    .ai-input-form-inline input { flex: 1; background: #111; border: 1px solid #333; color: #fff; padding: 0.6rem 1rem; border-radius: 6px; outline: none; }
    .ai-input-form-inline button { background: #ff7f00; color: white; border: none; padding: 0 1.5rem; border-radius: 6px; cursor: pointer; font-weight: bold; }
    .status-dot-ai { width: 10px; height: 10px; border-radius: 50%; background: #333; }
    .status-dot-ai.pulsing { background: #ff7f00; animation: pulse 1.5s infinite; }
    @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.3; } 100% { opacity: 1; } }

    .card { background: #1a1a1a; border-radius: 12px; padding: 1.5rem; border: 1px solid #2a2a2a; }
    .card h3 { margin: 0; color: #ff7f00; font-size: 1.1rem; }
    .chart-card { min-height: 300px; flex: 1; }
    .chart-controls { display: flex; justify-content: space-between; align-items: center; margin-top: 1rem; }
    .timeframe-buttons, .chart-type-buttons { display: flex; gap: 0.5rem; }
    .tf-btn { padding: 0.5rem 1rem; background: transparent; border: 1px solid #333; border-radius: 4px; color: #888; cursor: pointer; font-size: 0.85rem; }
    .tf-btn:hover, .tf-btn.active { border-color: #ff7f00; color: #ff7f00; }
    
    .overview-grid { display: flex; gap: 1.5rem; flex-wrap: wrap; }
    .left-column { display: flex; flex-direction: column; gap: 1.5rem; width: 350px; }
    .data-row { display: flex; justify-content: space-between; padding: 0.75rem 0; border-bottom: 1px solid #222; }
    .data-row:last-child { border-bottom: none; }
    .value { font-weight: bold; }
    .value.positive { color: #00cc00; }
    .value.negative { color: #ff4444; }
    
    .label-sr { font-weight: bold; padding: 2px 6px; border-radius: 4px; font-size: 0.8rem; }
    .resistance { color: #ff4444; }
    .support { color: #00cc00; }
    .pivot { color: #ff7f00; }
    .sr-tag { background: #222; padding: 4px 8px; border-radius: 4px; font-size: 0.8rem; }
    
    .mb-6 { margin-bottom: 1.5rem; }
    .mb-8 { margin-bottom: 2rem; }
    .flex { display: flex; }
    .justify-between { justify-content: space-between; }
    .items-center { align-items: center; }
    .gap-2 { gap: 0.5rem; }
    .indicators-grid { display: grid; grid-template-columns: 1fr; gap: 1.5rem; }
    .info-icon { background: #333; color: #ff7f00; border-radius: 50%; width: 18px; height: 18px; display: inline-flex; align-items: center; justify-content: center; font-size: 12px; cursor: help; }

    /* Smart Money Visuals */
    .value-highlight { font-size: 1.5rem; font-weight: bold; color: #ff7f00; }
    .mfi-range-container { margin: 1rem 0; }
    .mfi-range-bar { height: 8px; background: #333; border-radius: 4px; position: relative; overflow: hidden; }
    .mfi-marker { position: absolute; width: 4px; height: 100%; background: #fff; z-index: 10; transition: left 0.5s ease; }
    .zone { position: absolute; height: 100%; top: 0; }
    .zone-oversold { left: 0; width: 20%; background: rgba(0, 204, 0, 0.2); }
    .zone-overbought { left: 80%; width: 20%; background: rgba(255, 68, 68, 0.2); }
    .sparkline { width: 100%; height: 40px; }
    .trend-indicator { display: flex; align-items: center; gap: 0.5rem; font-size: 0.9rem; font-weight: bold; margin-bottom: 0.5rem; }
</style>
