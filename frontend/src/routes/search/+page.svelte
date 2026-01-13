<script>
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { auth } from "$lib/stores/auth.js";

    let ticker = "";
    let recentTickers = [];
    let loading = false;
    let searchHistory = [];

    onMount(() => {
        // Carica i ticker recenti da localStorage
        const stored = localStorage.getItem('search_history');
        if (stored) {
            searchHistory = JSON.parse(stored);
        }
        recentTickers = searchHistory;
    });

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
</script>

<div class="search-page">
    <div class="search-container">
        <h1>Cerca un'Azione</h1>
        <p class="subtitle">Inserisci il ticker per vedere analisi e grafici</p>

        <form onsubmit={handleSearch} class="search-form">
            <div class="input-wrapper">
                <span class="search-icon">🔍</span>
                <input
                    type="text"
                    bind:value={ticker}
                    placeholder="Es. AAPL, MSFT, GOOGL..."
                    class="ticker-input"
                    autofocus
                />
            </div>
            <button type="submit" class="search-btn" disabled={!ticker.trim() || loading}>
                {loading ? 'Cercando...' : 'Cerca'}
            </button>
        </form>

        {#if recentTickers.length > 0}
            <div class="recent-section">
                <h3>📌 Ticker Recenti</h3>
                <div class="recent-grid">
                    {#each recentTickers as symbol}
                        <div class="recent-item">
                            <button onclick={() => quickSearch(symbol)} class="recent-btn">
                                <span class="ticker-symbol">{symbol}</span>
                            </button>
                            <button onclick={() => removeFromHistory(symbol)} class="remove-btn" title="Rimuovi">
                                ✕
                            </button>
                        </div>
                    {/each}
                </div>
            </div>
        {/if}
    </div>

    <div class="popular-section">
        <h3>📈 Azioni Popolari</h3>
        <div class="popular-grid">
            <button onclick={() => { ticker = 'AAPL'; quickSearch('AAPL'); }} class="popular-btn">Apple (AAPL)</button>
            <button onclick={() => { ticker = 'MSFT'; quickSearch('MSFT'); }} class="popular-btn">Microsoft (MSFT)</button>
            <button onclick={() => { ticker = 'GOOGL'; quickSearch('GOOGL'); }} class="popular-btn">Google (GOOGL)</button>
            <button onclick={() => { ticker = 'AMZN'; quickSearch('AMZN'); }} class="popular-btn">Amazon (AMZN)</button>
            <button onclick={() => { ticker = 'TSLA'; quickSearch('TSLA'); }} class="popular-btn">Tesla (TSLA)</button>
            <button onclick={() => { ticker = 'META'; quickSearch('META'); }} class="popular-btn">Meta (META)</button>
            <button onclick={() => { ticker = 'NVDA'; quickSearch('NVDA'); }} class="popular-btn">NVIDIA (NVDA)</button>
            <button onclick={() => { ticker = 'JPM'; quickSearch('JPM'); }} class="popular-btn">JPMorgan (JPM)</button>
        </div>
    </div>
</div>

<style>
    .search-page {
        min-height: calc(100vh - 160px);
        padding: 2rem;
        display: flex;
        flex-direction: column;
        align-items: center;
    }

    .search-container {
        width: 100%;
        max-width: 700px;
        text-align: center;
        margin-bottom: 3rem;
    }

    h1 {
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
        color: #fff;
    }

    .subtitle {
        color: #888;
        margin-bottom: 2rem;
        font-size: 1.1rem;
    }

    .search-form {
        display: flex;
        gap: 1rem;
        margin-bottom: 2rem;
        flex-wrap: wrap;
        justify-content: center;
    }

    .input-wrapper {
        position: relative;
        flex: 1;
        min-width: 250px;
    }

    .search-icon {
        position: absolute;
        left: 1rem;
        top: 50%;
        transform: translateY(-50%);
        font-size: 1.2rem;
    }

    .ticker-input {
        width: 100%;
        padding: 1rem 1rem 1rem 3rem;
        font-size: 1.2rem;
        border: 2px solid #333;
        border-radius: 12px;
        background: #1a1a1a;
        color: #fff;
        transition: all 0.3s ease;
        box-sizing: border-box;
    }

    .ticker-input:focus {
        outline: none;
        border-color: #ff7f00;
        box-shadow: 0 0 0 4px rgba(255, 127, 0, 0.1);
    }

    .ticker-input::placeholder {
        color: #555;
    }

    .search-btn {
        padding: 1rem 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        background: linear-gradient(135deg, #ff7f00 0%, #e66f00 100%);
        border: none;
        border-radius: 12px;
        color: white;
        cursor: pointer;
        transition: all 0.3s ease;
    }

    .search-btn:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(255, 127, 0, 0.3);
    }

    .search-btn:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }

    .recent-section {
        text-align: left;
        margin-top: 2rem;
    }

    .recent-section h3 {
        color: #aaa;
        margin-bottom: 1rem;
        font-size: 1rem;
        font-weight: 500;
    }

    .recent-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
    }

    .recent-item {
        display: flex;
        align-items: center;
        gap: 0.25rem;
    }

    .recent-btn {
        padding: 0.5rem 1rem;
        background: #1a1a1a;
        border: 1px solid #333;
        border-radius: 8px;
        color: #ff7f00;
        cursor: pointer;
        transition: all 0.3s ease;
    }

    .recent-btn:hover {
        background: #ff7f00;
        color: #fff;
        border-color: #ff7f00;
    }

    .remove-btn {
        background: none;
        border: none;
        color: #666;
        cursor: pointer;
        padding: 0.25rem;
        font-size: 0.8rem;
        transition: color 0.3s ease;
    }

    .remove-btn:hover {
        color: #ff4444;
    }

    .ticker-symbol {
        font-weight: 600;
    }

    .popular-section {
        width: 100%;
        max-width: 800px;
        text-align: center;
    }

    .popular-section h3 {
        color: #aaa;
        margin-bottom: 1.5rem;
        font-size: 1.1rem;
    }

    .popular-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        gap: 1rem;
    }

    .popular-btn {
        padding: 1rem;
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        border-radius: 12px;
        color: #fff;
        cursor: pointer;
        transition: all 0.3s ease;
        font-size: 0.9rem;
    }

    .popular-btn:hover {
        border-color: #ff7f00;
        color: #ff7f00;
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(255, 127, 0, 0.1);
    }

    @media (max-width: 768px) {
        h1 {
            font-size: 2rem;
        }

        .search-form {
            flex-direction: column;
        }

        .input-wrapper {
            min-width: 100%;
        }

        .search-btn {
            width: 100%;
        }
    }
</style>
