<script>
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { user, auth } from "$lib/stores/auth.js";

    let sections = [];

    onMount(() => {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("visible");
                    }
                });
            },
            { threshold: 0.2 }
        );
        sections.forEach((section) => observer.observe(section));
    });

    function goToSearch() {
        if ($auth.isAuthenticated) {
            goto("/dashboard");
        } else {
            goto("/login");
        }
    }
</script>

<section class="section heroSection" bind:this={sections[0]}>
    <div class="hero-content">
        <h1>TradePro</h1>
        <p class="tagline">Il tuo assistente per il trading intelligente</p>
        <p class="description">Analisi avanzate, grafici in tempo reale e previsioni basate su AI per prendere decisioni vincenti.</p>
        <button class="cta-btn" onclick={goToSearch}>Inizia a Tradeare</button>
    </div>
</section>

<section class="section featuresSection" bind:this={sections[1]}>
    <h2>Perché TradePro?</h2>
    <div class="features-grid">
        <div class="feature-card">
            <div class="icon">📊</div>
            <h3>Analisi Avanzate</h3>
            <p>Indicatori tecnici e metriche di valutazione per ogni azione.</p>
        </div>
        <div class="feature-card">
            <div class="icon">🤖</div>
            <h3>AI Predittiva</h3>
            <p>Previsioni generate da algoritmi di machine learning.</p>
        </div>
        <div class="feature-card">
            <div class="icon">⚡</div>
            <h3>Dati in Tempo Reale</h3>
            <p>Informazioni sempre aggiornate sui mercati azionari.</p>
        </div>
        <div class="feature-card">
            <div class="icon">📱</div>
            <h3>Accesso ovunque</h3>
            <p>Interfaccia responsive per trading da qualsiasi dispositivo.</p>
        </div>
    </div>
</section>

<section class="section howItWorksSection" bind:this={sections[2]}>
    <h2>Come Funziona</h2>
    <div class="steps">
        <div class="step">
            <div class="step-number">1</div>
            <h3>Cerca il Ticker</h3>
            <p>Inserisci il simbolo dell'azione che vuoi analizzare.</p>
        </div>
        <div class="step">
            <div class="step-number">2</div>
            <h3>Analizza i Dati</h3>
            <p>Visualizza grafici, indicatori e punteggi di valutazione.</p>
        </div>
        <div class="step">
            <div class="step-number">3</div>
            <h3>Prendi Decisioni</h3>
            <p>Usa le nostre analisi per investire in modo intelligente.</p>
        </div>
    </div>
</section>

<section class="section statsSection" bind:this={sections[3]}>
    <h2>I Nostri Numeri</h2>
    <div class="stats-grid">
        <div class="stat">
            <span class="stat-number">500+</span>
            <span class="stat-label">Azioni Tracciate</span>
        </div>
        <div class="stat">
            <span class="stat-number">50K+</span>
            <span class="stat-label">Utenti Attivi</span>
        </div>
        <div class="stat">
            <span class="stat-number">98%</span>
            <span class="stat-label">Precisione Previsioni</span>
        </div>
    </div>
</section>

<section class="section ctaSection" bind:this={sections[4]}>
    <h2>Pronto a Iniziare?</h2>
    <p>Unisciti a migliaia di trader che utilizzano TradePro ogni giorno.</p>
    <button class="cta-btn secondary" onclick={() => goto('/register')}>Crea Account Gratis</button>
</section>

<style>
    :global(body) {
        margin: 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
        background: #0a0a0a;
        color: #fff;
    }

    .section {
        padding: 5rem 2rem;
        opacity: 0;
        transform: translateY(30px);
        transition: all 0.8s ease-out;
    }

    .section.visible {
        opacity: 1;
        transform: translateY(0);
    }

    .heroSection {
        min-height: 100vh;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 50%, #0a0a0a 100%);
        text-align: center;
        padding-top: 100px;
    }

    .hero-content {
        max-width: 800px;
    }

    .heroSection h1 {
        font-size: 4rem;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, #ff7f00 0%, #ff9500 50%, #ff7f00 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .tagline {
        font-size: 1.5rem;
        color: #aaa;
        margin-bottom: 1.5rem;
    }

    .description {
        font-size: 1.1rem;
        color: #888;
        margin-bottom: 2.5rem;
        line-height: 1.6;
    }

    .cta-btn {
        padding: 1rem 2.5rem;
        font-size: 1.2rem;
        background: linear-gradient(135deg, #ff7f00 0%, #e66f00 100%);
        border: none;
        border-radius: 8px;
        color: white;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 600;
    }

    .cta-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(255, 127, 0, 0.3);
    }

    .cta-btn.secondary {
        background: transparent;
        border: 2px solid #ff7f00;
        color: #ff7f00;
    }

    .cta-btn.secondary:hover {
        background: #ff7f00;
        color: #fff;
    }

    .featuresSection {
        background: #111;
    }

    .featuresSection h2 {
        text-align: center;
        font-size: 2.5rem;
        margin-bottom: 3rem;
        color: #fff;
    }

    .features-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 2rem;
        max-width: 1200px;
        margin: 0 auto;
    }

    .feature-card {
        background: #1a1a1a;
        padding: 2rem;
        border-radius: 12px;
        text-align: center;
        transition: all 0.3s ease;
        border: 1px solid #2a2a2a;
    }

    .feature-card:hover {
        transform: translateY(-5px);
        border-color: #ff7f00;
        box-shadow: 0 10px 30px rgba(255, 127, 0, 0.1);
    }

    .feature-card .icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }

    .feature-card h3 {
        color: #ff7f00;
        margin-bottom: 1rem;
    }

    .feature-card p {
        color: #888;
        line-height: 1.6;
    }

    .howItWorksSection {
        background: #0a0a0a;
    }

    .howItWorksSection h2 {
        text-align: center;
        font-size: 2.5rem;
        margin-bottom: 3rem;
    }

    .steps {
        display: flex;
        justify-content: center;
        gap: 3rem;
        max-width: 1000px;
        margin: 0 auto;
        flex-wrap: wrap;
    }

    .step {
        text-align: center;
        flex: 1;
        min-width: 200px;
    }

    .step-number {
        width: 60px;
        height: 60px;
        background: linear-gradient(135deg, #ff7f00 0%, #e66f00 100%);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        font-weight: bold;
        margin: 0 auto 1.5rem;
    }

    .step h3 {
        color: #ff7f00;
        margin-bottom: 0.5rem;
    }

    .step p {
        color: #888;
    }

    .statsSection {
        background: #111;
    }

    .statsSection h2 {
        text-align: center;
        font-size: 2.5rem;
        margin-bottom: 3rem;
    }

    .stats-grid {
        display: flex;
        justify-content: center;
        gap: 4rem;
        flex-wrap: wrap;
    }

    .stat {
        text-align: center;
    }

    .stat-number {
        display: block;
        font-size: 3rem;
        font-weight: bold;
        color: #ff7f00;
    }

    .stat-label {
        color: #888;
        font-size: 1rem;
    }

    .ctaSection {
        background: linear-gradient(135deg, #1a1a1a 0%, #0a0a0a 100%);
        text-align: center;
    }

    .ctaSection h2 {
        font-size: 2.5rem;
        margin-bottom: 1rem;
    }

    .ctaSection p {
        color: #888;
        margin-bottom: 2rem;
        font-size: 1.2rem;
    }

    @media (max-width: 768px) {
        .heroSection h1 {
            font-size: 2.5rem;
        }

        .tagline {
            font-size: 1.2rem;
        }

        .steps {
            flex-direction: column;
            align-items: center;
        }

        .stats-grid {
            gap: 2rem;
        }
    }
</style>
