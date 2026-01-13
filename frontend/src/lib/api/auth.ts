const API_BASE = 'http://localhost:8080/api/v1/auth';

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
    const response = await fetch(`${API_BASE}/login`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Login fallito');
    }

    return response.json();
}

export async function register(name: string, email: string, password: string): Promise<LoginResponse> {
    const response = await fetch(`${API_BASE}/register`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name, email, password }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Registrazione fallita');
    }

    return response.json();
}

export async function getMe(token: string): Promise<User> {
    const response = await fetch(`${API_BASE}/me`, {
        headers: {
            'Authorization': `Bearer ${token}`,
        },
    });

    if (!response.ok) {
        throw new Error('Sessione non valida');
    }

    return response.json();
}

export function logout(): void {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
}
