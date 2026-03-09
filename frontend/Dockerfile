# Fase 1: Build dell'applicazione SvelteKit
FROM node:18-alpine AS builder

WORKDIR /app

# Copia i file di progetto e installa le dipendenze
COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Specifica l'URL del backend come argomento di build
ARG PUBLIC_API_URL=/api
ENV PUBLIC_API_URL=${PUBLIC_API_URL}

# Build dell'applicazione per produzione
RUN npm run build

# Fase 2: Servi l'applicazione con Nginx
FROM nginx:stable-alpine

# Copia i file buildati dalla fase precedente
COPY --from=builder /app/build /usr/share/nginx/html

# Copia la configurazione di Nginx
# (Assumiamo una configurazione di default che serve i file statici)
# Per SvelteKit con routing, potresti aver bisogno di una configurazione custom
# che reindirizza tutte le richieste a index.html.
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
