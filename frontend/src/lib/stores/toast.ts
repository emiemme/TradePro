import { writable } from 'svelte/store';

export interface ToastMessage {
    id: string;
    message: string;
    type: 'error' | 'warning' | 'info' | 'success';
    timeout?: number;
}

export const toasts = writable<ToastMessage[]>([]);

export function addToast(message: string, type: 'error' | 'warning' | 'info' | 'success' = 'info', timeout = 4000) {
    const id = Math.random().toString(36).substring(2, 9);
    const newToast: ToastMessage = { id, message, type, timeout };

    toasts.update((current) => [...current, newToast]);

    if (timeout > 0) {
        setTimeout(() => {
            removeToast(id);
        }, timeout);
    }
}

export function removeToast(id: string) {
    toasts.update((current) => current.filter((t) => t.id !== id));
}
