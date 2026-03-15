# Trading App - Analisi Finanziaria Avanzata

Una applicazione web completa per l'analisi finanziaria avanzata che combina dati di mercato, indicatori tecnici, valutazioni fondamentali, sentiment analysis da Reddit e previsioni ML.

## 🌟 Caratteristiche Principali

- **📊 Analisi Completa**: Indicatori tecnici, valutazione fondamentale, scoring e previsioni
- **💬 Sentiment Analysis**: Analisi del sentiment da Reddit (r/wallstreetbets)
- **🎯 Dashboard Interattiva**: Interfaccia moderna con grafici e dashboard
- **🔐 Autenticazione**: Sistema di registrazione e login con JWT
- **📱 Responsive**: Design adattivo per desktop e mobile
- **⚡ API REST**: Backend FastAPI con documentazione automatica

## 🛠️ Tecnologie Utilizzate

### Backend
- **FastAPI**: Framework web moderno e veloce per Python
- **PostgreSQL**: Database relazionale per dati utente
- **SQLAlchemy**: ORM per gestione database
- **Pandas & NumPy**: Analisi dati finanziari
- **Scikit-learn**: Modelli di machine learning per previsioni
- **Yahoo Finance**: Dati di mercato in tempo reale
- **Plotly**: Generazione grafici interattivi

### Frontend
- **SvelteKit**: Framework full-stack per Svelte
- **TypeScript**: Tipizzazione statica per JavaScript
- **Tailwind CSS**: Framework CSS utility-first
- **Vite**: Build tool veloce per sviluppo moderno

## 📋 Prerequisiti

Prima di iniziare, assicurati di avere installato:

- **Python 3.11+**
- **Node.js 18+** e **npm**
- **PostgreSQL 13+**
- **Git**

### Installazione PostgreSQL

#### Ubuntu/Debian:
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### macOS (con Homebrew):
```bash
brew install postgresql
brew services start postgresql
```

#### Windows:
Scarica e installa PostgreSQL da [postgresql.org](https://www.postgresql.org/download/windows/)

## 🚀 Installazione e Setup

### 1. Clona il Repository

```bash
git clone <repository-url>
cd trading-app
```

### 2. Setup Backend

```bash
# Naviga nella cartella backend
cd backend

# Crea virtual environment
python -m venv venv

# Attiva virtual environment
source venv/bin/activate  # Linux/Mac
# o su Windows: venv\Scripts\activate

# Installa dipendenze
pip install -r requirements.txt
```

### 3. Configurazione Database

```bash
# Accedi a PostgreSQL come superuser
sudo -u postgres psql

# Crea database e utente
CREATE DATABASE trading_app;
CREATE USER trading_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE trading_app TO trading_user;
\q
```

### 4. Configurazione Ambiente

```bash
# Copia il file di configurazione
cp .env.example .env

# Modifica .env con i tuoi valori
nano .env
```

**Contenuto tipico del file .env:**
```env
# Database
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=trading_app
DATABASE_USER=trading_user
DATABASE_PASSWORD=your_secure_password

# JWT
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# API
DEBUG=True
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### 5. Inizializzazione Database

```bash
# Assicurati che il virtual environment sia attivo
source venv/bin/activate

# Avvia il server una volta per inizializzare il DB
python -c "from app.services.database import db_service; import asyncio; asyncio.run(db_service.init_db())"
```

### 6. Setup Frontend

```bash
# Torna alla root del progetto
cd ..

# Naviga nella cartella frontend
cd frontend

# Installa dipendenze
npm install
```

## 🎯 Avvio dell'Applicazione

### Avvio Completo (Backend + Frontend)

#### Terminale 1 - Backend:
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 7500
```

#### Terminale 2 - Frontend:
```bash
cd frontend
npm run dev
```

### Accesso all'Applicazione

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:7500
- **Documentazione API**: http://localhost:7500/docs
- **Documentazione API Alternativa**: http://localhost:7500/redoc

## 🔧 Build per Produzione

### Backend

```bash
cd backend
source venv/bin/activate

# Build (se necessario)
# Il backend è pronto per produzione con uvicorn

# Avvio produzione
uvicorn app.main:app --host 0.0.0.0 --port 7500 --workers 4
```

### Frontend

```bash
cd frontend

# Build produzione
npm run build

# Preview build locale
npm run preview

# I file buildati saranno in frontend/build/
```

## 📊 API Endpoints Principali

### Autenticazione
- `POST /api/v1/auth/register` - Registrazione utente
- `POST /api/v1/auth/login` - Login utente
- `GET /api/v1/auth/me` - Informazioni utente corrente

### Analisi Finanziaria
- `POST /api/v1/analysis/{symbol}` - Analisi completa (es: AAPL, MSFT, TSLA)
- `GET /api/v1/analysis/{symbol}/indicators` - Solo indicatori tecnici
- `GET /api/v1/analysis/{symbol}/valuation` - Solo valutazione fondamentale
- `GET /api/v1/analysis/{symbol}/score` - Solo scoring
- `GET /api/v1/analysis/{symbol}/forecast` - Previsioni ML

### Dati per Grafici
- `GET /api/v1/charts/{symbol}` - Dati OHLCV + indicatori
- `GET /api/v1/charts/{symbol}/candlestick` - Dati candlestick
- `GET /api/v1/charts/{symbol}/indicators/{indicator}` - Singolo indicatore

### Sentiment Analysis
- `GET /api/v1/reddit/daily-thread` - Thread giornaliero r/wallstreetbets
- `GET /api/v1/reddit/trending` - Ticker più discussi
- `GET /api/v1/reddit/sentiment/{symbol}` - Sentiment per simbolo
- `GET /api/v1/reddit/market-sentiment` - Sentiment di mercato generale

### Health Check
- `GET /api/v1/health/` - Stato completo del sistema
- `GET /api/v1/health/ping` - Ping semplice

## 🏗️ Struttura del Progetto

```
trading-app/
├── backend/
│   ├── app/
│   │   ├── main.py              # Applicazione FastAPI principale
│   │   ├── core/
│   │   │   ├── config.py        # Configurazioni e settings
│   │   │   └── logging.py       # Sistema di logging
│   │   ├── models/
│   │   │   ├── schemas.py       # Modelli Pydantic
│   │   │   └── enums.py         # Enumerazioni
│   │   ├── services/
│   │   │   ├── database.py      # Gestione database PostgreSQL
│   │   │   ├── market_data.py   # Download dati Yahoo Finance
│   │   │   ├── indicators.py    # Indicatori tecnici
│   │   │   ├── valuation.py     # Valutazione fondamentale
│   │   │   ├── scoring.py       # Sistemi di scoring
│   │   │   ├── forecasting.py   # Modelli ML per previsioni
│   │   │   └── reddit.py        # Sentiment analysis Reddit
│   │   └── api/v1/
│   │       ├── router.py        # Router principale API
│   │       └── endpoints/       # Endpoint specifici
│   ├── requirements.txt         # Dipendenze Python
│   ├── .env.example            # Template configurazione
│   └── README.md               # Documentazione backend
├── frontend/
│   ├── src/
│   │   ├── lib/
│   │   │   ├── api/            # Client API per backend
│   │   │   ├── stores/         # Svelte stores (stato globale)
│   │   │   ├── components/     # Componenti riutilizzabili
│   │   │   └── assets/         # Immagini, icone, ecc.
│   │   ├── routes/             # Pagine SvelteKit
│   │   └── app.html           # Template HTML base
│   ├── static/                 # File statici
│   ├── package.json           # Dipendenze Node.js
│   ├── svelte.config.js       # Configurazione SvelteKit
│   ├── vite.config.ts         # Configurazione Vite
│   ├── tsconfig.json          # Configurazione TypeScript
│   └── README.md              # Documentazione frontend
├── README.md                   # Questa documentazione
└── .gitignore
```

## 🔧 Configurazione Avanzata

## 🔧 Configurazione Avanzata

### Variabili d'Ambiente Backend

Queste variabili sono necessarie per il corretto funzionamento del backend. Devono essere inserite in un file `.env` nella directory `backend/` per lo sviluppo locale, o configurate come environment variables nel tuo ambiente di produzione (es. Portainer, Heroku, etc.).

| Variabile                   | Esempio                                           | Descrizione                                                                                                |
| --------------------------- | ------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `DATABASE_HOST`             | `localhost` (o `db` in Docker)                    | L'host del database PostgreSQL.                                                                            |
| `DATABASE_PORT`             | `5432`                                            | La porta su cui il database PostgreSQL è in ascolto.                                                       |
| `DATABASE_NAME`             | `trading_app`                                     | Il nome del database da utilizzare.                                                                        |
| `DATABASE_USER`             | `trading_user`                                    | Il nome utente per accedere al database.                                                                   |
| `DATABASE_PASSWORD`         | `your_secure_password`                            | La password per l'utente del database. **(Richiesta)**                                                     |
| `SECRET_KEY`                | `your-super-secret-key-for-jwt`                   | Una chiave segreta lunga e casuale per la firma dei token JWT. **(Richiesta)**                            |
| `ALGORITHM`                 | `HS256`                                           | L'algoritmo utilizzato per la firma dei token JWT.                                                         |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` (24 ore)                                   | La durata di validità di un token di accesso, in minuti.                                                   |
| `DEBUG`                     | `True` / `False`                                  | Abilita o disabilita la modalità debug di FastAPI. Impostare a `False` in produzione.                      |
| `BACKEND_CORS_ORIGINS`      | `http://localhost:5173,http://your-frontend-domain.com` | Una lista di URL (separati da virgola) autorizzati a fare richieste al backend (CORS). **(Richiesta)** |
| `DEFAULT_START_DATE`        | `2020-01-01`                                      | Data di default per l'inizio del download dei dati storici, se non specificata.                            |
| `FORECAST_DAYS`             | `30`                                              | Il numero di giorni di default per cui generare le previsioni.                                             |

### Configurazione Database

Il database viene inizializzato automaticamente al primo avvio. Le tabelle create:

- `users`: Utenti registrati con autenticazione JWT
- Indici ottimizzati per performance

## 🚨 Troubleshooting

### Problemi Comuni

#### 1. Errore connessione database
```
sqlalchemy.exc.OperationalError: (psycopg2.OperationalError) FATAL: password authentication failed
```
**Soluzione**: Verifica credenziali in `.env` e che PostgreSQL sia in esecuzione.

#### 2. Errore "Symbol not found"
```
Symbol 'XYZ' not found or insufficient data
```
**Soluzione**: Verifica che il simbolo sia corretto (es: 'AAPL', 'MSFT'). Alcuni simboli potrebbero non avere dati sufficienti.

#### 3. Errore Reddit API (403)
```
Reddit API returned status 403
```
**Soluzione**: L'applicazione usa dati demo quando l'API Reddit non è disponibile. Questo è normale e non influisce sulla funzionalità.

#### 4. Errore dipendenze frontend
```bash
npm ERR! code ENOTFOUND
```
**Soluzione**: Assicurati che Node.js e npm siano installati correttamente.

#### 5. Porta già in uso
```
Error: [Errno 48] Address already in use
```
**Soluzione**: Cambia porta nel comando uvicorn o termina il processo che usa la porta 7500.

### Log di Debug

Per debug avanzato:

```bash
# Backend con log dettagliati
uvicorn app.main:app --reload --log-level debug

# Frontend con log Vite
npm run dev -- --logLevel info
```

### Reset Database

Per ricominciare da zero:

```bash
# Connettiti a PostgreSQL
sudo -u postgres psql

# Elimina e ricrea database
DROP DATABASE IF EXISTS trading_app;
CREATE DATABASE trading_app;
GRANT ALL PRIVILEGES ON DATABASE trading_app TO trading_user;
\q

# Riavvia l'applicazione per ricreare le tabelle
```

## 🚀 Deployment

### Docker (Consigliato)

```dockerfile
# Dockerfile per backend
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 7500

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7500"]
```

```dockerfile
# Dockerfile per frontend
FROM node:18-alpine

WORKDIR /app
COPY package*.json .
RUN npm ci

COPY . .
RUN npm run build

EXPOSE 3000
CMD ["npm", "run", "preview", "--", "--host", "0.0.0.0", "--port", "3000"]
```

### Server Produzione

1. **Configura reverse proxy** (nginx/apache)
2. **Abilita HTTPS** con Let's Encrypt
3. **Configura firewall** (solo porte necessarie)
4. **Setup monitoring** e log rotation
5. **Backup database** regolare

## 📈 Roadmap

- [ ] Autenticazione OAuth (Google, GitHub)
- [ ] Notifiche real-time con WebSocket
- [ ] Portfolio management
- [ ] Trading simulato
- [ ] Integrazione broker API
- [ ] Report PDF esportabili
- [ ] Mobile app (React Native)
- [ ] Analisi multi-asset avanzata

## 🤝 Contributi

1. Fork del progetto
2. Crea un branch feature (`git checkout -b feature/nuova-feature`)
3. Commit delle modifiche (`git commit -am 'Aggiunge nuova feature'`)
4. Push del branch (`git push origin feature/nuova-feature`)
5. Apri una Pull Request

## 📄 Licenza

Questo progetto è distribuito sotto licenza MIT. Vedi il file `LICENSE` per dettagli.

## ⚠️ Disclaimer

Questa applicazione è solo per scopi educativi e di ricerca. Non costituisce consiglio finanziario o raccomandazione di investimento. Tutti i dati sono forniti "così come sono" senza garanzia di accuratezza. Utilizza a tuo rischio.
