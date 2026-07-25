<script lang="ts">
    import { createEventDispatcher } from 'svelte';

    export let loading: boolean = false;
    export let error: string | null = null;
    export let isEmpty: boolean = false;
    export let title: string = '';

    const dispatch = createEventDispatcher<{ retry: void }>();

    function handleRetry() {
        dispatch('retry');
    }
</script>

<div class="relative w-full rounded-xl bg-slate-900/60 border border-slate-800 p-4 min-h-[300px] flex flex-col justify-center">
    {#if title}
        <h3 class="text-sm font-semibold text-slate-400 mb-3 uppercase tracking-wider">{title}</h3>
    {/if}

    {#if loading}
        <div class="absolute inset-0 z-10 bg-slate-950/80 backdrop-blur-sm rounded-xl flex flex-col items-center justify-center gap-3">
            <div class="w-8 h-8 border-3 border-orange-500 border-t-transparent rounded-full animate-spin"></div>
            <span class="text-xs font-medium text-slate-400">Caricamento grafici...</span>
        </div>
    {/if}

    {#if error}
        <div class="flex flex-col items-center justify-center p-6 text-center gap-3 my-auto">
            <div class="w-12 h-12 rounded-full bg-red-950/50 border border-red-800/50 flex items-center justify-center text-red-400">
                <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
            </div>
            <p class="text-sm text-slate-300 font-medium">{error}</p>
            <button
                on:click={handleRetry}
                class="px-4 py-1.5 text-xs font-semibold bg-orange-600 hover:bg-orange-500 text-white rounded-lg transition-colors shadow-lg"
            >
                Riprova
            </button>
        </div>
    {:else if isEmpty}
        <div class="flex flex-col items-center justify-center p-6 text-center gap-2 my-auto text-slate-500">
            <svg class="w-10 h-10 stroke-current opacity-60" fill="none" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 19v-6a2 2 0 012-2h2a2 2 0 012 2v6m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            <p class="text-sm font-medium">Nessun dato disponibile per questa visualizzazione</p>
        </div>
    {:else}
        <slot />
    {/if}
</div>
