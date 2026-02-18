<script>
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { user, auth } from "$lib/stores/auth.js";
    import { getTrendingTickers, getMarketSentiment } from "$lib/api/reddit.js";
    import { scanSP500, scanEurostoxx50 } from "$lib/api/analysis"; // Import scanEurostoxx50

    let ticker = "";
    let recentTickers = [];
    let searchHistory = [];
    let trendingData = [];
    let marketSentiment = null;
    let loading = false;
    let rankingsLoading = true;

    let recommendations = [];
    let scanning = false;
    let scanError = null;
    let selectedRecommendationFilter = 'ALL';
    let selectedMarketIndex = 'SP500'; // New state variable for market index
    let executionDate = null;

    onMount(() => {
        if (!$auth.isAuthenticated) {
            goto("/login");
            return;
        }

        const stored = localStorage.getItem('search_history');
        if (stored) {
            searchHistory = JSON.parse(stored);
        }
        recentTickers = searchHistory;

        loadRankings();
        // handleScan(); // Load recommendations on mount - REMOVED
    });

    async function loadRankings() {
        rankingsLoading = true;
        try {
            trendingData = await getTrendingTickers(15);
            marketSentiment = await getMarketSentiment();
        } catch (error) {
            console.error('Errore caricamento rankings:', error);
        } finally {
            rankingsLoading = false;
        }
    }

    async function handleScan() {
        scanning = true;
        scanError = null;
        recommendations = [];
        executionDate = null;
        try {
            let fetchedRecommendations;
            if (selectedMarketIndex === 'SP500') {
                fetchedRecommendations = await scanSP500(selectedRecommendationFilter);
            } else if (selectedMarketIndex === 'EUROSTOXX50') {
                fetchedRecommendations = await scanEurostoxx50(selectedRecommendationFilter);
            } else {
                throw new Error("Invalid market index selected.");
            }
            
            recommendations = fetchedRecommendations;
            if (recommendations.length > 0) {
                executionDate = new Date(recommendations[0].execution_date).toLocaleDateString();
            }
        } catch (error) {
            console.error(`Errore durante la scansione ${selectedMarketIndex}:`, error);
            scanError = error.message;
        } finally {
            scanning = false;
        }
    }

    function addToHistory(symbol) {
        const updated = [symbol, ...searchHistory.filter(s => s !== symbol)].slice(0, 10);
        searchHistory = updated;
        localStorage.setItem('search_history', JSON.stringify(updated));
        recentTickers = updated;
    }

    function removeFromHistory(symbol) {
        searchHistory = searchHistory.filter(s => s !== symbol);
        localStorage.setItem('search_history', JSON.stringify(searchHistory));
        recentTickers = searchHistory;
    }

    function handleSearch(e) {
        e.preventDefault();
        if (ticker.trim()) {
            const symbol = ticker.toUpperCase().trim();
            addToHistory(symbol);
            goto(`/analysis/${symbol}`);
        }
    }

    function quickSearch(symbol) {
        addToHistory(symbol);
        goto(`/analysis/${symbol}`);
    }

    function getSentimentColor(label) {
        if (label === 'BULLISH') return '#00cc00';
        if (label === 'BEARISH') return '#ff4444';
        return '#ff7f00';
    }

    function getRecommendationClass(recommendation) {
        if (recommendation === 'STRONG_BUY') return 'strong-buy';
        if (recommendation === 'BUY') return 'buy';
        if (recommendation === 'STRONG_SELL') return 'strong-sell';
        return '';
    }
</script>

<div class="dashboard">
    <header class="dashboard-header">
        <div class="welcome">
            <h1>Benvenuto, {$user?.username || 'Trader'}! 👋</h1>
            <p>Ecco cosa succede oggi sui mercati</p>
        </div>
        <div class="market-sentiment" class:bullish={marketSentiment?.overall_sentiment === 'BULLISH'} class:bearish={marketSentiment?.overall_sentiment === 'BEARISH'}>
            {#if marketSentiment}
                <span class="sentiment-label">Market Sentiment</span>
                <span class="sentiment-value" style="color: {getSentimentColor(marketSentiment.overall_sentiment)}">{marketSentiment.overall_sentiment}</span>
            {:else}
                <span class="sentiment-value">--</span>
            {/if}
        </div>
    </header>

    <div class="dashboard-grid">
        <!-- Search Section -->
        <section class="search-section card">
            <h2>🔍 Cerca Azioni</h2>
            <form onsubmit={handleSearch} class="search-form">
                <div class="input-wrapper">
                    <span class="search-icon">🔍</span>
                    <input
                        type="text"
                        bind:value={ticker}
                        placeholder="Es. AAPL, MSFT, GOOGL..."
                        class="ticker-input"
                    />
                </div>
                <button type="submit" class="search-btn" disabled={!ticker.trim()}>
                    Cerca
                </button>
            </form>

            {#if recentTickers.length > 0}
                <div class="recent-section">
                    <h4>📌 Recenti</h4>
                    <div class="recent-grid">
                        {#each recentTickers as symbol}
                            <div class="recent-item">
                                <button onclick={() => quickSearch(symbol)} class="recent-btn">
                                    {symbol}
                                </button>
                                <button onclick={() => removeFromHistory(symbol)} class="remove-btn">✕</button>
                            </div>
                        {/each}
                    </div>
                </div>
            {/if}

            <div class="popular-section">
                <h4>📈 Popolari</h4>
                <div class="popular-grid">
                    <button onclick={() => { ticker = 'AAPL'; quickSearch('AAPL'); }}>AAPL</button>
                    <button onclick={() => { ticker = 'MSFT'; quickSearch('MSFT'); }}>MSFT</button>
                    <button onclick={() => { ticker = 'GOOGL'; quickSearch('GOOGL'); }}>GOOGL</button>
                    <button onclick={() => { ticker = 'AMZN'; quickSearch('AMZN'); }}>AMZN</button>
                    <button onclick={() => { ticker = 'TSLA'; quickSearch('TSLA'); }}>TSLA</button>
                    <button onclick={() => { ticker = 'NVDA'; quickSearch('NVDA'); }}>NVDA</button>
                    <button onclick={() => { ticker = 'META'; quickSearch('META'); }}>META</button>
                    <button onclick={() => { ticker = 'JPM'; quickSearch('JPM'); }}>JPM</button>
                </div>
            </div>
        </section>

 <!-- Recommendations Section -->
        <section class="rankings-section card">
            <div class="rankings-header">
                <h2>Consigli del Giorno</h2>
                <span class="source">{selectedMarketIndex === 'SP500' ? 'S&P 500' : 'EuroSTOXX 50'}</span>
            </div>
            
            <div class="filter-controls">
                <label for="marketIndexSelect">Indice di Mercato:</label>
                <select id="marketIndexSelect" bind:value={selectedMarketIndex} disabled={scanning}>
                    <option value="SP500">S&P 500</option>
                    <option value="EUROSTOXX50">EuroSTOXX 50</option>
                </select>
            </div>

            <button onclick={handleScan} class="scan-btn" disabled={scanning}>
                {scanning ? `Scansione ${selectedMarketIndex === 'SP500' ? 'S&P 500' : 'EuroSTOXX 50'} in corso...` : `Avvia Scansione ${selectedMarketIndex === 'SP500' ? 'S&P 500' : 'EuroSTOXX 50'}`}
            </button>
            <div class="filter-controls">
                <label for="recommendationFilter">Filtra:</label>
                <select id="recommendationFilter" bind:value={selectedRecommendationFilter} disabled={scanning}>
                    <option value="ALL">Tutte le raccomandazioni</option>
                    <option value="STRONG_BUY">Solo STRONG BUY</option>
                    <option value="BUY">Solo BUY</option>
                    <option value="STRONG_SELL">Solo STRONG SELL</option>
                </select>
            </div>
            {#if executionDate}
                <p class="execution-date">Ultima esecuzione: {executionDate}</p>
            {/if}

            {#if scanning}
                <div class="loading">
                    <div class="spinner"></div>
                    <p>Scansione {selectedMarketIndex === 'SP500' ? 'S&P 500' : 'EuroSTOXX 50'} in corso... (potrebbe richiedere un minuto)</p>
                </div>
            {:else if scanError}
                <div class="no-data error">
                    <p>Si è verificato un errore: {scanError}</p>
                </div>
            {:else if recommendations.length > 0}
                <div class="rankings-list">
                    {#each recommendations as item, i}
                        <div class="ranking-item" onclick={() => quickSearch(item.symbol)}>
                            <span class="rank">#{i + 1}</span>
                            <span class="ticker">{item.symbol}</span>
                            <span class="recommendation {getRecommendationClass(item.recommendation)}">
                                {item.recommendation.replace('_', ' ')}
                            </span>
                            <span class="score">
                                Score: {item.overall_score}
                            </span>
                            <span class="confidence">
                                Conf: {item.confidence.toFixed(1)}%
                            </span>
                        </div>
                    {/each}
                </div>
            {:else}
                <div class="no-data">
                    <p>Nessuna raccomandazione trovata. Avvia una nuova scansione.</p>
                </div>
            {/if}
        </section>
    </div>

    <!-- Weekly Rankings -->
    <section class="weekly-section card">
        <h2>📅 Weekly Trends</h2>
        {#if rankingsLoading}
            <div class="loading-small">Caricamento...</div>
        {:else if trendingData.length >= 5}
            <div class="weekly-grid">
                {#each trendingData.slice(0, 6) as item, i}
                    <div class="weekly-item" onclick={() => quickSearch(item.ticker)}>
                        <span class="weekly-rank">#{i + 1}</span>
                        <span class="weekly-ticker">{item.ticker}</span>
                        <span class="weekly-score">{item.mentions}</span>
                    </div>
                {/each}
            </div>
        {:else}
            <p class="no-data">Dati settimanali non disponibili</p>
        {/if}
    </section>
</div>

<style>
    .dashboard {
        padding: 2rem;
        max-width: 1400px;
        margin: 0 auto;
    }

    .dashboard-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 2rem;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .welcome h1 {
        margin: 0;
        color: #fff;
        font-size: 2rem;
    }

    .welcome p {
        margin: 0.5rem 0 0;
        color: #888;
    }

    .market-sentiment {
        background: #1a1a1a;
        padding: 1rem 2rem;
        border-radius: 12px;
        text-align: center;
        border: 1px solid #2a2a2a;
    }

    .market-sentiment.bullish {
        border-color: #00cc00;
        background: rgba(0, 204, 0, 0.05);
    }

    .market-sentiment.bearish {
        border-color: #ff4444;
        background: rgba(255, 68, 68, 0.05);
    }

    .sentiment-label {
        display: block;
        font-size: 0.85rem;
        color: #888;
        margin-bottom: 0.25rem;
    }

    .sentiment-value {
        font-size: 1.5rem;
        font-weight: bold;
    }

    .dashboard-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 1.5rem;
        margin-bottom: 1.5rem;
    }

    @media (max-width: 900px) {
        .dashboard-grid {
            grid-template-columns: 1fr;
        }
    }

    .card {
        background: #1a1a1a;
        border-radius: 16px;
        padding: 1.5rem;
        border: 1px solid #2a2a2a;
    }

    .card h2 {
        margin: 0 0 1.5rem;
        color: #ff7f00;
        font-size: 1.3rem;
    }

    .search-form {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    .input-wrapper {
        position: relative;
        flex: 1;
    }

    .search-icon {
        position: absolute;
        left: 1rem;
        top: 50%;
        transform: translateY(-50%);
    }

    .ticker-input {
        width: 100%;
        padding: 0.85rem 1rem 0.85rem 2.5rem;
        font-size: 1rem;
        border: 1px solid #333;
        border-radius: 8px;
        background: #0a0a0a;
        color: #fff;
        box-sizing: border-box;
    }

    .ticker-input:focus {
        outline: none;
        border-color: #ff7f00;
    }

    .search-btn {
        padding: 0.85rem 1.5rem;
        background: #ff7f00;
        border: none;
        border-radius: 8px;
        color: #fff;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
    }

    .search-btn:hover:not(:disabled) {
        background: #e66f00;
    }

    .search-btn:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }

    .recent-section, .popular-section {
        margin-top: 1.5rem;
    }

    .recent-section h4, .popular-section h4 {
        margin: 0 0 1rem;
        color: #888;
        font-size: 0.9rem;
    }

    .recent-grid, .popular-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }

    .recent-item {
        display: flex;
        align-items: center;
        gap: 0.25rem;
    }

    .recent-btn {
        padding: 0.5rem 1rem;
        background: #0a0a0a;
        border: 1px solid #333;
        border-radius: 6px;
        color: #ff7f00;
        cursor: pointer;
        font-size: 0.9rem;
    }

    .recent-btn:hover {
        background: #ff7f00;
        color: #fff;
    }

    .remove-btn {
        background: none;
        border: none;
        color: #666;
        cursor: pointer;
        padding: 0.25rem;
        font-size: 0.8rem;
    }

    .remove-btn:hover {
        color: #ff4444;
    }

    .popular-grid button {
        padding: 0.5rem 1rem;
        background: #0a0a0a;
        border: 1px solid #2a2a2a;
        border-radius: 6px;
        color: #fff;
        cursor: pointer;
        font-size: 0.9rem;
        transition: all 0.3s ease;
    }

    .popular-grid button:hover {
        border-color: #ff7f00;
        color: #ff7f00;
    }

    .rankings-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }

    .rankings-header h2 {
        margin: 0;
    }

    .source {
        font-size: 0.85rem;
        color: #888;
    }

    .loading {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 2rem;
        color: #888;
    }

    .spinner {
        width: 40px;
        height: 40px;
        border: 3px solid #333;
        border-top-color: #ff7f00;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin-bottom: 1rem;
    }

    @keyframes spin {
        to { transform: rotate(360deg); }
    }

    .rankings-list {
        display: flex;
        flex-direction: column;
        gap: 0.5rem;
        max-height: 400px;
        overflow-y: auto;
    }

    .ranking-item {
        display: flex;
        align-items: center;
        padding: 0.75rem 1rem;
        background: #0a0a0a;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.3s ease;
    }

    .ranking-item:hover {
        background: #2a2a2a;
    }

    .ranking-item .rank {
        width: 30px;
        font-weight: bold;
        color: #ff7f00;
    }

    .ranking-item .ticker {
        flex: 1;
        font-weight: 600;
        color: #fff;
    }

    .ranking-item .mentions {
        color: #888;
        font-size: 0.9rem;
        margin-right: 1rem;
    }

    .ranking-item .sentiment {
        font-weight: 600;
        min-width: 40px;
        text-align: right;
    }

    .ranking-item .sentiment.positive { color: #00cc00; }
    .ranking-item .sentiment.negative { color: #ff4444; }

    .no-data {
        text-align: center;
        color: #666;
        padding: 2rem;
    }

    .weekly-section {
        margin-top: 1.5rem;
    }

    .weekly-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
        gap: 1rem;
    }

    .weekly-item {
        background: #0a0a0a;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s ease;
        border: 1px solid #2a2a2a;
    }

    .weekly-item:hover {
        border-color: #ff7f00;
    }

    .weekly-rank {
        display: block;
        font-size: 1.2rem;
        font-weight: bold;
        color: #ff7f00;
        margin-bottom: 0.5rem;
    }

    .weekly-ticker {
        display: block;
        font-size: 1.1rem;
        font-weight: 600;
        color: #fff;
        margin-bottom: 0.25rem;
    }

    .weekly-score {
        font-size: 0.85rem;
        color: #888;
    }

    .loading-small {
        text-align: center;
        color: #888;
        padding: 1rem;
    }

    .scan-btn {
        display: block;
        width: 100%;
        padding: 0.85rem 1.5rem;
        margin-bottom: 1.5rem;
        background: #ff7f00;
        border: none;
        border-radius: 8px;
        color: #fff;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: center;
    }

    .scan-btn:hover:not(:disabled) {
        background: #e66f00;
    }

    .scan-btn:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .ranking-item .recommendation {
        font-weight: 600;
        margin-right: 1rem;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-size: 0.85rem;
        text-transform: uppercase;
        color: #fff;
        width: 120px;
        text-align: center;
    }

    .ranking-item .recommendation.strong-buy {
        background-color: #009900;
    }

    .ranking-item .recommendation.buy {
        background-color: #009900;
    }

    .ranking-item .recommendation.strong-sell {
        background-color: #cc3333;
    }

    .ranking-item .score {
        color: #aaa;
        font-size: 0.9rem;
        margin-right: 1rem;
        width: 100px;
    }

    .ranking-item .confidence {
        color: #aaa;
        font-size: 0.9rem;
        width: 90px;
    }

    .no-data.error p {
        color: #ff4444;
    }

    .filter-controls {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 1rem;
        color: #fff;
    }

    .filter-controls label {
        font-size: 0.9rem;
        color: #888;
    }

    .filter-controls select {
        padding: 0.5rem 0.75rem;
        border-radius: 6px;
        border: 1px solid #333;
        background-color: #0a0a0a;
        color: #fff;
        font-size: 0.9rem;
        cursor: pointer;
        -webkit-appearance: none;
        -moz-appearance: none;
        appearance: none;
        background-image: url('data:image/svg+xml;charset=US-ASCII,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20width%3D%22292.4%22%20height%3D%22292.4%22%3E%3Cpath%20fill%3D%22%23cccccc%22%20d%3D%22M287%20169.1l-118%20118c-4.5%204.5-10.6%207-17%207s-12.5-2.5-17-7l-118-118c-4.4-4.4-6.9-10.4-6.9-16.9s2.5-12.5%206.9-17c9.3-9.3%2024.4-9.3%2033.7%200l98.3%2098.3%2098.3-98.3c9.3-9.3%2024.4-9.3%2033.7%200%204.5%204.5%207%2010.6%207%2017s-2.5%2012.5-7%2017z%22%2F%3E%3C%2Fsvg%3E');
        background-repeat: no-repeat;
        background-position: right 0.75rem center;
        background-size: 0.7rem auto;
    }

    .filter-controls select:focus {
        outline: none;
        border-color: #ff7f00;
    }

    .filter-controls select:disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }

    .checkbox-container {
        display: block;
        position: relative;
        padding-left: 25px;
        margin-bottom: 0;
        cursor: pointer;
        font-size: 0.9rem;
        user-select: none;
        color: #fff;
    }

    .checkbox-container input {
        position: absolute;
        opacity: 0;
        cursor: pointer;
        height: 0;
        width: 0;
    }

    .checkmark {
        position: absolute;
        top: 0;
        left: 0;
        height: 18px;
        width: 18px;
        background-color: #333;
        border: 1px solid #555;
        border-radius: 3px;
    }

    .checkbox-container input:checked ~ .checkmark {
        background-color: #ff7f00;
        border-color: #ff7f00;
    }

    .checkmark:after {
        content: "";
        position: absolute;
        display: none;
    }

    .checkbox-container input:checked ~ .checkmark:after {
        display: block;
    }

    .checkbox-container .checkmark:after {
        left: 6px;
        top: 2px;
        width: 5px;
        height: 10px;
        border: solid white;
        border-width: 0 2px 2px 0;
        -webkit-transform: rotate(45deg);
        -ms-transform: rotate(45deg);
        transform: rotate(45deg);
    }

    .execution-date {
        font-size: 0.85rem;
        color: #888;
        margin-top: -0.5rem;
        margin-bottom: 1rem;
        text-align: right;
    }
</style>