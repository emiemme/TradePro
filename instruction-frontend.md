Frontend Web App – SvelteKit 📈

Questo documento descrive come creare il frontend dell'applicazione di analisi finanziaria usando SvelteKit, progettato per consumare le API del backend Python (FastAPI) e visualizzare dashboard avanzate come quelle dello screenshot.

L'obiettivo è costruire un frontend:

moderno e performante

orientato a dashboard finanziarie

scalabile e manutenibile

1️⃣ Stack Tecnologico
Core

Node.js 18+

SvelteKit

TypeScript

Vite

UI & Grafici

TailwindCSS → layout e design system

Chart.js / ApexCharts → grafici finanziari

D3.js (opz.) → radar, custom chart

Stato & Utils

Svelte Stores

date-fns

zod → validazione dati

2️⃣ Creazione Progetto
npm create svelte@latest frontend
cd frontend
npm install
npm run dev

Scelte consigliate:

✔ TypeScript

✔ ESLint / Prettier

✔ TailwindCSS

3️⃣ Struttura del Progetto

L'applicazione è composta da 3 pagine principali:

Login → autenticazione utente

Home → ricerca ticker + date + sidebar ricerche recenti

Analysis → dashboard completa di analisi

src/
├── lib/
│   ├── api/
│   │   ├── client.ts
│   │   ├── auth.ts
│   │   └── analysis.ts
│   ├── components/
│   │   ├── charts/
│   │   ├── layout/
│   │   │   ├── Sidebar.svelte
│   │   │   ├── Topbar.svelte
│   │   │   └── SearchBar.svelte
│   │   └── ui/
│   ├── stores/
│   │   ├── auth.ts
│   │   ├── searches.ts
│   │   └── analysis.ts
│   ├── types/
│   └── utils/
│
├── routes/
│   ├── login/
│   │   └── +page.svelte
│   ├── +layout.svelte
│   ├── +page.svelte          # Homepage (post-login)
│   └── analysis/
│       └── [symbol]/
│           └── +page.svelte
│
└── app.css
4️⃣ Autenticazione (Login)
Store Auth
import { writable } from 'svelte/store'


export const auth = writable<{ token: string | null }>({ token: null })
API Login
import { apiFetch } from './client'


export function login(email: string, password: string) {
  return apiFetch('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password })
  })
}
Pagina Login
<script lang="ts">
  import { auth } from '$lib/stores/auth'


  async function handleLogin() {
    auth.set({ token: 'JWT_TOKEN' })
  }
</script>


<form on:submit|preventDefault={handleLogin}>
  <input placeholder="Email" />
  <input type="password" placeholder="Password" />
  <button>Login</button>
</form>
5️⃣ Homepage – Ricerca & Sidebar
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
tailwind.config.cjs
export default {
  content: ['./src/**/*.{html,js,svelte,ts}'],
  theme: { extend: {} },
  plugins: []
}
5️⃣ API Client
lib/api/client.ts
const API_URL = import.meta.env.VITE_API_URL


export async function apiFetch<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`)
  if (!res.ok) throw new Error('API Error')
  return res.json()
}
.env
VITE_API_URL=http://localhost:7500/api/v1
6️⃣ Analysis API Wrapper
lib/api/analysis.ts
import { apiFetch } from './client'


export function getAnalysis(symbol: string) {
  return apiFetch(`/analysis/${symbol}`)
}
7️⃣ Stato Globale (Stores)
stores/ticker.ts
import { writable } from 'svelte/store'


export const ticker = writable<string>('MU')
stores/analysis.ts
import { writable } from 'svelte/store'


export const analysisData = writable<any>(null)
8️⃣ Routing Dinamico
routes/analysis/[symbol]/+page.ts
import { getAnalysis } from '$lib/api/analysis'


export async function load({ params }) {
  return {
    analysis: await getAnalysis(params.symbol)
  }
}
9️⃣ Dashboard Layout
routes/analysis/[symbol]/+page.svelte
<script lang="ts">
  export let data
</script>


<h1 class="text-2xl font-bold">{data.analysis.symbol}</h1>


<div class="grid grid-cols-12 gap-4">
  <div class="col-span-8">
    <PriceChart {data} />
  </div>
  <div class="col-span-4">
    <RadarScore {data} />
  </div>
</div>
🔟 Grafici
Price Chart (Chart.js)
npm install chart.js
<script>
  import { onMount } from 'svelte'
  import Chart from 'chart.js/auto'


  onMount(() => {
    new Chart(ctx, { type: 'line', data })
  })
</script>

Grafici consigliati:

Prezzo (linear / log)

MACD

RSI

Volume

Radar score

1️⃣1️⃣ UX & Performance

Skeleton loaders

Lazy loading grafici

Debounce input ticker

Dark mode (Tailwind)

1️⃣2️⃣ Sicurezza

CORS backend

Env vars

JWT (future)

1️⃣3️⃣ Roadmap Frontend

Search ticker

Dashboard base

Indicator tabs

Valuation tables

Forecast charts

User watchlist