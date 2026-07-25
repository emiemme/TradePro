import { addToast } from '$lib/stores/toast';

/**
 * Restituisce la base URL per le API REST.
 * In ambiente browser (CSR), restituisce la rotta relativa '/api/v1' gestita dal proxy Vite.
 * In ambiente server (SSR), restituisce l'URL assoluto del backend (es. http://localhost:7500/api/v1).
 */
export function getApiBase(): string {
    if (typeof window !== 'undefined') {
        return '/api/v1';
    }
    const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://localhost:7500';
    return `${backendUrl}/api/v1`;
}

/**
 * Helper per chiamate HTTP fetch tipizzate con intercettore di errori e notifiche Toast.
 */
export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
    const baseUrl = getApiBase();
    const cleanPath = path.startsWith('/') ? path : `/${path}`;
    const url = `${baseUrl}${cleanPath}`;

    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });

        if (!response.ok) {
            let errorMessage = `Errore HTTP ${response.status}`;
            try {
                const errorData = await response.json();
                if (errorData.detail) {
                    errorMessage = typeof errorData.detail === 'string' 
                        ? errorData.detail 
                        : JSON.stringify(errorData.detail);
                }
            } catch {
                // Fallback a messaggio status di default
            }
            
            addToast(errorMessage, 'error');
            throw new Error(errorMessage);
        }

        return await response.json();
    } catch (err: any) {
        if (err.message && !err.message.startsWith('Errore HTTP')) {
            const networkError = 'Connessione al server fallita. Verifica la tua rete.';
            addToast(networkError, 'error');
        }
        throw err;
    }
}
