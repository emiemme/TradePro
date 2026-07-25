<script>
    import { user, auth, logout } from "$lib/stores/auth";
    import { onMount } from "svelte";
    import { goto } from "$app/navigation";
    import { page } from "$app/stores";
    import Toast from "$lib/components/Toast.svelte";

    let scrolled = false;
    let sidebarOpen = false;

    $: currentSymbol = $page.params.symbol || '';

    onMount(() => {
        window.addEventListener("scroll", () => {
            scrolled = window.scrollY > 50;
        });
    });

    function toggleSidebar() {
        sidebarOpen = !sidebarOpen;
    }

    function handleLogout() {
        logout();
        goto("/login");
    }
</script>

<nav class="navbar" class:scrolled>
    <div class="nav-left">
        <a href="/" class="logo">📈 TradePro</a>
    </div>
    <button class="menu-button" on:click={toggleSidebar}>☰</button>
    <div class="nav-right">
        {#if $user}
            <span class="welcome">Ciao, {$user.username || $user.email}</span>
            <a href="/dashboard" class="nav-link">📊 Dashboard</a>
            <a href="/search" class="nav-link">🔍 Cerca</a>
            <a href="/swing-precision" class="nav-link">🎯 Swing Precision</a>
            <button on:click={handleLogout} class="logout-btn">Logout</button>
        {:else}
            <a href="/login" class="nav-link">Login</a>
            <a href="/register" class="nav-link register">Registrati</a>
        {/if}
    </div>
</nav>

<div id="sidebar" class="sidebar" class:open={sidebarOpen}>
    <button class="close-btn" on:click={toggleSidebar}>✕</button>
    <a href="/" class="nav-link" on:click={toggleSidebar}>🏠 Home</a>
    {#if $user}
        <a href="/dashboard" class="nav-link" on:click={toggleSidebar}>📊 Dashboard</a>
        <a href="/search" class="nav-link" on:click={toggleSidebar}>🔍 Cerca Stock</a>
        <a href="/swing-precision" class="nav-link" on:click={toggleSidebar}>🎯 Swing Precision</a>
        <button on:click={() => { handleLogout(); toggleSidebar(); }} class="nav-link logout-link">🚪 Logout</button>
    {:else}
        <a href="/login" class="nav-link" on:click={toggleSidebar}>🔐 Login</a>
        <a href="/register" class="nav-link" on:click={toggleSidebar}>📝 Registrati</a>
    {/if}
</div>

<main>
    <slot />
</main>

<footer>
    <p>© 2025 TradePro. Tutti i diritti riservati.</p>
</footer>

<Toast />

{#if sidebarOpen}
    <div class="overlay" on:click={toggleSidebar}></div>
{/if}

<style>
    :global(body) {
        margin: 0;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
        background: #0a0a0a;
        color: #fff;
        min-height: 100vh;
    }

    .navbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem 2rem;
        background: rgba(20, 20, 20, 0.95);
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 1000;
        transition: all 0.3s ease;
        backdrop-filter: blur(10px);
        border-bottom: 1px solid rgba(255, 127, 0, 0.2);
    }

    .navbar.scrolled {
        box-shadow: 0 2px 20px rgba(255, 127, 0, 0.2);
    }

    .nav-left {
        display: flex;
        align-items: center;
    }

    .logo {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ff7f00;
        text-decoration: none;
        transition: color 0.3s ease;
    }

    .logo:hover {
        color: #ff9500;
    }

    .menu-button {
        display: none;
        background: none;
        border: none;
        font-size: 1.5rem;
        cursor: pointer;
        color: #fff;
    }

    .nav-right {
        display: flex;
        align-items: center;
        gap: 1.5rem;
    }

    .nav-link {
        color: #fff;
        text-decoration: none;
        font-weight: 500;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        transition: all 0.3s ease;
    }

    .nav-link:hover {
        color: #ff7f00;
        background: rgba(255, 127, 0, 0.1);
    }

    .register {
        background: #ff7f00;
        color: #fff !important;
    }

    .register:hover {
        background: #e66f00 !important;
        color: #fff !important;
    }

    .welcome {
        color: #aaa;
        font-size: 0.9rem;
    }

    .logout-btn {
        background: none;
        border: 1px solid #ff7f00;
        color: #ff7f00;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        cursor: pointer;
        transition: all 0.3s ease;
    }

    .logout-btn:hover {
        background: #ff7f00;
        color: #fff;
    }

    .sidebar {
        height: 100%;
        width: 0;
        position: fixed;
        z-index: 2000;
        top: 0;
        left: 0;
        overflow-x: hidden;
        padding-top: 80px;
        background: #1a1a1a;
        box-shadow: 4px 0 20px rgba(0, 0, 0, 0.5);
        transition: width 0.3s ease;
        display: flex;
        flex-direction: column;
    }

    .sidebar.open {
        width: 250px;
    }

    .close-btn {
        position: absolute;
        top: 1rem;
        right: 1rem;
        background: none;
        border: none;
        color: #fff;
        font-size: 1.5rem;
        cursor: pointer;
    }

    .sidebar .nav-link {
        padding: 1rem 2rem;
        margin: 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }

    .logout-link {
        background: none;
        border: none;
        cursor: pointer;
        text-align: left;
        width: 100%;
    }

    .overlay {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0, 0, 0, 0.7);
        z-index: 1500;
    }

    main {
        padding-top: 80px;
        min-height: 100vh;
    }

    footer {
        text-align: center;
        padding: 2rem;
        background: #111;
        color: #666;
        margin-top: 2rem;
    }

    @media (max-width: 768px) {
        .menu-button {
            display: block;
        }

        .nav-right {
            display: none;
        }
    }
</style>
