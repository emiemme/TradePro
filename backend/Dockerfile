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

# Copia prima solo requirements per sfruttare il layer cache di Docker:
# il layer pip viene ricostruito solo se requirements.txt cambia
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copia il codice sorgente
COPY . ./

EXPOSE 7500
# Il --reload è ideale per lo sviluppo
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7500", "--reload"]
