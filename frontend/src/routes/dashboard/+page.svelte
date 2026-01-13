<script>
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { user, auth } from "$lib/stores/auth.js";
    import { getTrendingTickers, getMarketSentiment } from "$lib/api/reddit.js";

    let ticker = "";
    let recentTickers = [];
    let searchHistory = [];
    let trendingData = [];
    let marketSentiment = null;
    let loading = false;
    let rankingsLoading = true;

    onMount(() => {
        if (!$auth.isAuthenticated) {
            goto("/login");
            return;
        }

        // Load recent tickers
        const stored = localStorage.getItem('search_history');
        if (stored) {
            searchHistory = JSON.parse(stored);
        }
        recentTickers = searchHistory;

        loadRankings();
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

        <!-- Daily Rankings Section -->
        <section class="rankings-section card">
            <div class="rankings-header">
                <h2>📊 Today's Top Movers</h2>
                <span class="source">📱 WallStreetBets</span>
            </div>

            {#if rankingsLoading}
                <div class="loading">
                    <div class="spinner"></div>
                    <p>Caricamento classifiche...</p>
                </div>
            {:else if trendingData.length > 0}
                <div class="rankings-list">
                    {#each trendingData as item, i}
                        <div class="ranking-item" onclick={() => quickSearch(item.ticker)}>
                            <span class="rank">#{i + 1}</span>
                            <span class="ticker">{item.ticker}</span>
                            <span class="mentions">{item.mentions} menzioni</span>
                            <span class="sentiment" class:positive={item.avg_sentiment > 0} class:negative={item.avg_sentiment < 0}>
                                {item.avg_sentiment > 0 ? '+' : ''}{item.avg_sentiment}
                            </span>
                        </div>
                    {/each}
                </div>
            {:else}
                <div class="no-data">
                    <p>Dati non disponibili</p>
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
</style>
