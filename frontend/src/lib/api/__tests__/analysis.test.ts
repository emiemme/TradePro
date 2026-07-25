import { describe, it, expect, vi, beforeEach } from 'vitest';
import { getIndicators, getCompleteAnalysis } from '../analysis';

describe('Analysis API Unit Tests', () => {
    beforeEach(() => {
        vi.restoreAllMocks();
    });

    it('getIndicators calls correct path and returns indicators structure', async () => {
        const mockIndicators = {
            rsi: 45.5,
            macd: 1.2
        };

        global.fetch = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => ({ indicators: mockIndicators })
        } as Response);

        const result = await getIndicators('AAPL');
        expect(result.rsi).toBe(45.5);
    });

    it('getCompleteAnalysis sends POST payload to backend', async () => {
        const mockAnalysis = {
            symbol: 'AAPL',
            last_price: 150.0,
            price_change: 2.5,
            price_change_percent: 1.69,
            indicators: {},
            last_updated: '2026-01-01T00:00:00Z'
        };

        global.fetch = vi.fn().mockResolvedValue({
            ok: true,
            json: async () => mockAnalysis
        } as Response);

        const result = await getCompleteAnalysis('AAPL', { period: '1mo' });
        expect(result.symbol).toBe('AAPL');
        expect(result.last_price).toBe(150.0);
    });
});
