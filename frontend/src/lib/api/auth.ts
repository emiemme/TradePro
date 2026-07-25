import { apiFetch } from './config';

export interface User {
    id: number;
    name: string;
    email: string;
    role: string;
    is_active: boolean;
    created_at: string;
}

export interface LoginResponse {
    access_token: string;
    token_type: string;
    user: User;
}

export async function login(email: string, password: string): Promise<LoginResponse> {
    return apiFetch<LoginResponse>('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
    });
}

export async function register(name: string, email: string, password: string): Promise<LoginResponse> {
    return apiFetch<LoginResponse>('/auth/register', {
        method: 'POST',
        body: JSON.stringify({ name, email, password }),
    });
}

export async function getMe(token: string): Promise<User> {
    return apiFetch<User>('/auth/me', {
        headers: {
            'Authorization': `Bearer ${token}`,
        },
    });
}

export function logout(): void {
    if (typeof localStorage !== 'undefined') {
        localStorage.removeItem('auth_token');
        localStorage.removeItem('user');
    }
}
