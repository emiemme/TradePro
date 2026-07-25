import { describe, it, expect, vi, beforeEach } from 'vitest';
import { login, logout } from '../auth';

describe('Auth API Unit Tests', () => {
    beforeEach(() => {
        vi.restoreAllMocks();
    });

    it('login sends request and returns user token payload', async () => {
        const mockResponse = {
            access_token: 'fake_jwt_token',
            token_type: 'bearer',
            user: {
                id: 1,
                name: 'Test User',
                email: 'test@example.com',
                role: 'user',
                is_active: true,
                created_at: '2026-01-01T00:00:00Z'
            }
        };

        global.fetch = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => mockResponse
        } as Response);

        const result = await login('test@example.com', 'password123');
        expect(result.access_token).toBe('fake_jwt_token');
        expect(result.user.email).toBe('test@example.com');
    });

    it('logout clears local storage items', () => {
        const removeItemSpy = vi.spyOn(Storage.prototype, 'removeItem');
        logout();
        expect(removeItemSpy).toHaveBeenCalledWith('auth_token');
        expect(removeItemSpy).toHaveBeenCalledWith('user');
    });
});
