# Usa un'immagine Python ufficiale come base
FROM python:3.13-slim

WORKDIR /app

# Installa le dipendenze di sistema necessarie per la build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    libxml2-dev \
    libxslt-dev \
    zlib1g-dev \
    git \
    openssh-client \
    && rm -rf /var/lib/apt/lists/*


COPY . ./

# Aggiorna pip e pulisci la cache per evitare problemi con indici stantii
RUN pip install --upgrade pip
RUN pip cache purge
RUN pip install --no-cache-dir -r requirements.txt

# Il codice verrà montato tramite volume in docker-compose,
# quindi non copiamo nulla qui.

EXPOSE 7500
# Il --reload è ideale per lo sviluppo
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7500", "--reload"]
