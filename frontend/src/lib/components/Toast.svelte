<script lang="ts">
    import { toasts, removeToast } from '$lib/stores/toast';
</script>

{#if $toasts.length > 0}
    <div class="fixed bottom-5 right-5 z-50 flex flex-col gap-2 max-w-md w-full px-4 pointer-events-none">
        {#each $toasts as toast (toast.id)}
            <div
                class="pointer-events-auto flex items-center justify-between p-4 rounded-lg shadow-lg border text-sm font-medium transition-all duration-300 transform translate-y-0
                {toast.type === 'error' ? 'bg-red-950/90 border-red-800 text-red-200' : ''}
                {toast.type === 'warning' ? 'bg-amber-950/90 border-amber-800 text-amber-200' : ''}
                {toast.type === 'success' ? 'bg-emerald-950/90 border-emerald-800 text-emerald-200' : ''}
                {toast.type === 'info' ? 'bg-slate-900/90 border-slate-700 text-slate-200' : ''}"
            >
                <div class="flex items-center gap-3">
                    {#if toast.type === 'error'}
                        <svg class="w-5 h-5 text-red-400 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    {:else if toast.type === 'warning'}
                        <svg class="w-5 h-5 text-amber-400 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                        </svg>
                    {:else if toast.type === 'success'}
                        <svg class="w-5 h-5 text-emerald-400 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                        </svg>
                    {:else}
                        <svg class="w-5 h-5 text-blue-400 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                    {/if}
                    <span>{toast.message}</span>
                </div>
                <button
                    on:click={() => removeToast(toast.id)}
                    class="ml-4 text-slate-400 hover:text-white transition-colors focus:outline-none"
                    aria-label="Chiudi"
                >
                    ✕
                </button>
            </div>
        {/each}
    </div>
{/if}
