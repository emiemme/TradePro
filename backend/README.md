# Financial Analysis API Backend

Backend API per analisi finanziarie avanzate costruito con FastAPI, che fornisce dati di mercato, indicatori tecnici, valutazioni fondamentali, scoring e previsioni.

## 🚀 Caratteristiche

- **Dati di mercato**: Download dati OHLCV da Yahoo Finance
- **Indicatori tecnici**: RSI, MACD, Bollinger Bands, medie mobili, e altro
- **Valutazione fondamentale**: P/E, ROE, margini, DCF analysis
- **Sistema di scoring**: Buffett Score, scoring tecnico combinato
- **Previsioni**: Modelli ML per forecasting dei prezzi
- **API REST**: Endpoints ben documentati con FastAPI
- **Grafici**: Dati strutturati per dashboard interattive

## 📋 Prerequisiti

- Python 3.11+
- pip (package installer)

## 🛠️ Installazione

1. **Clona il repository** (se applicabile) o naviga nella cartella backend

2. **Crea un virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # o
   venv\\Scripts\\activate   # Windows
   ```

3. **Installa le dipendenze**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configura l'ambiente** (opzionale):
   ```bash
   cp .env.example .env
   # Modifica .env secondo le tue esigenze
   ```

## 🚀 Avvio

Avvia il server di sviluppo:

```bash
uvicorn app.main:app --reload
```

L'API sarà disponibile su:
- **http://localhost:7500** - Root endpoint
- **http://localhost:7500/docs** - Documentazione interattiva Swagger UI
- **http://localhost:7500/redoc** - Documentazione alternativa

## 📖 API Endpoints

### Health Check
- `GET /api/v1/health/` - Stato del servizio e risorse di sistema
- `GET /api/v1/health/ping` - Ping semplice

### Analisi Completa
- `POST /api/v1/analysis/{symbol}` - Analisi completa di un simbolo
  - Parametri query: period, include_forecast, forecast_days, forecast_model

### Analisi Specializzate
- `GET /api/v1/analysis/{symbol}/indicators` - Solo indicatori tecnici
- `GET /api/v1/analysis/{symbol}/valuation` - Solo valutazione fondamentale
- `GET /api/v1/analysis/{symbol}/score` - Solo scoring
- `GET /api/v1/analysis/{symbol}/forecast` - Solo previsioni

### Dati per Grafici
- `GET /api/v1/charts/{symbol}` - Dati OHLCV + indicatori per grafici
- `GET /api/v1/charts/{symbol}/candlestick` - Dati candlestick
- `GET /api/v1/charts/{symbol}/indicators/{indicator_name}` - Dati singolo indicatore

## 💡 Esempi di Utilizzo

### Analisi completa di Apple
```bash
curl -X POST "http://localhost:7500/api/v1/analysis/AAPL" \
  -H "accept: application/json"
```

### Dati per grafici con indicatori
```bash
curl "http://localhost:7500/api/v1/charts/MSFT?include_indicators=true&period=1y"
```

### Previsioni a 60 giorni
```bash
curl "http://localhost:7500/api/v1/analysis/TSLA/forecast?days=60&model=trend"
```

## 🏗️ Architettura

```
backend/
├── app/
│   ├── main.py              # FastAPI app principale
│   ├── core/
│   │   ├── config.py        # Configurazioni
│   │   └── logging.py       # Logging centralizzato
│   ├── models/
│   │   ├── schemas.py       # Pydantic models
│   │   └── enums.py         # Enumerazioni
│   ├── services/
│   │   ├── market_data.py   # Download dati di mercato
│   │   ├── indicators.py    # Indicatori tecnici
│   │   ├── valuation.py     # Valutazione fondamentale
│   │   ├── scoring.py       # Sistemi di scoring
│   │   └── forecasting.py   # Previsioni ML
│   └── api/v1/
│       ├── router.py        # Router principale
│       └── endpoints/       # Endpoint API
├── requirements.txt         # Dipendenze Python
├── .env.example            # Configurazione esempio
└── README.md
```

## 🔧 Configurazione

Modifica le impostazioni in `app/core/config.py` o usa variabili d'ambiente:

- `DEBUG`: Abilita/disabilita modalità debug
- `DEFAULT_START_DATE`: Data di inizio predefinita per i dati
- `FORECAST_DAYS`: Giorni di default per le previsioni
- `BACKEND_CORS_ORIGINS`: URL consentite per CORS

## 📊 Modelli di Scoring

### Buffett Score (60% peso)
Basato sui criteri di Warren Buffett:
- ROE > 15%
- Debt to Equity < 1
- P/E ratio ragionevole
- Eccellenti margini profitto

### Technical Score (40% peso)
Basato su indicatori tecnici:
- RSI positioning
- MACD signals
- Moving averages crossover
- Bollinger Bands
- Volatility (ATR)

## 🔮 Modelli di Forecasting

1. **Trend Linear** (default): Regressione lineare sui prezzi recenti
2. **Linear Regression**: ML con features tecniche
3. **Random Forest**: Ensemble learning per previsioni

## 🚨 Errori Comuni

- **Symbol not found**: Verifica che il simbolo sia corretto (es. 'AAPL' non 'apple')
- **Insufficient data**: Alcuni simboli hanno dati limitati
- **Forecast failed**: Necessari almeno 30 giorni di dati storici

## 🔒 Sicurezza

- CORS configurato per frontend locali
- Validazione input con Pydantic
- Logging completo per debugging
- Rate limiting non implementato (da aggiungere in produzione)

## 🚀 Deployment

Per deployment in produzione:

1. Rimuovi `--reload` da uvicorn
2. Configura un reverse proxy (nginx)
3. Aggiungi HTTPS
4. Configura logging su file
5. Aggiungi autenticazione se necessario
6. Usa Docker per containerizzazione

## 📈 Roadmap Futura

- [ ] Autenticazione utente
- [ ] Database per cache dati
- [ ] WebSocket per aggiornamenti real-time
- [ ] Più modelli di ML per forecasting
- [ ] Analisi multi-asset
- [ ] Report PDF esportabili
- [ ] Integrazione con broker API

## 🤝 Contributi

1. Fork del progetto
2. Crea un branch per la feature (`git checkout -b feature/nuova-feature`)
3. Commit delle modifiche (`git commit -am 'Aggiunge nuova feature'`)
4. Push del branch (`git push origin feature/nuova-feature`)
5. Apri una Pull Request

## 📄 Licenza

Questo progetto è distribuito sotto licenza MIT. Vedi il file `LICENSE` per dettagli.

## 📞 Supporto

Per problemi o domande:
1. Controlla i log dell'applicazione
2. Verifica la documentazione API su `/docs`
3. Apri una issue su GitHub

---

**Nota**: Questa API è per scopi educativi e di ricerca. Non costituisce consiglio finanziario. Utilizza a tuo rischio.
