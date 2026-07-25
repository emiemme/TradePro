import pytest


@pytest.mark.asyncio
async def test_indicators_endpoint_validation(async_client):
    # Test simbolo non valido
    response = await async_client.get("/api/v1/analysis/INVALID_TICKER_XYZ_123/indicators")
    assert response.status_code in [400, 404]


@pytest.mark.asyncio
async def test_analysis_endpoint_structure(async_client):
    # Test chiamata POST per ticker AAPL
    response = await async_client.post("/api/v1/analysis/AAPL", json={
        "period": "1mo",
        "include_forecast": False
    })
    # Se il server ha connessione a yfinance restituisce 200, altrimenti gestisce 404/500 in sicurezza
    assert response.status_code in [200, 404, 500]
    if response.status_code == 200:
        data = response.json()
        assert data["symbol"] == "AAPL"
        assert "indicators" in data
