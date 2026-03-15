# Usa un'immagine Node.js ufficiale come base
FROM node:22-alpine

WORKDIR /app

# Installa Git e OpenSSH per il caso in cui sia necessario clonare in futuro
RUN apk add --no-cache git openssh-client

# Copia i file di progetto e installa le dipendenze
COPY package.json package-lock.json* ./
RUN npm ci

# Il codice verrà montato tramite volume in docker-compose,
# quindi non copiamo nulla qui.
COPY . .

# Opzionale: aggiungi i binari di node al PATH per essere sicuri
ENV PATH /app/node_modules/.bin:$PATH


EXPOSE 5173
# Il comando per avviare l'applicazione in modalità sviluppo
CMD ["npm", "run", "dev", "--", "--host"]
