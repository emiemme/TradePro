import { writable } from 'svelte/store';

// Stores per l'autenticazione
export const auth = writable({
    token: null,
    isAuthenticated: false
});

export const user = writable(null);

// Funzione per impostare l'autenticazione
export function setAuth(token, userData) {
    localStorage.setItem('auth_token', token);
    localStorage.setItem('user', JSON.stringify(userData));
    auth.set({ token, isAuthenticated: true });
}

// Funzione per impostare l'utente
export function setUser(userData) {
    localStorage.setItem('user', JSON.stringify(userData));
    user.set(userData);
}

// Funzione di logout
export function logout() {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
    auth.set({ token: null, isAuthenticated: false });
    user.set(null);
}

// Inizializza lo stato da localStorage
export function initAuth() {
    const token = localStorage.getItem('auth_token');
    const userData = localStorage.getItem('user');

    if (token) {
        auth.set({ token, isAuthenticated: true });
    }

    if (userData) {
        try {
            user.set(JSON.parse(userData));
        } catch (e) {
            console.error('Errore nel parsing dei dati utente', e);
        }
    }
}
