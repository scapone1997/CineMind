FROM python:3.11-slim

# Installa SWI-Prolog per pyswip
RUN apt-get update && apt-get install -y swi-prolog && rm -rf /var/lib/apt/lists/*

# Crea directory di lavoro
WORKDIR /app

# Copia solo i file necessari
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copia solo la directory src
COPY src ./src

RUN python -m compileall -b src && \
    find src -type f -name "*.py" -delete

# Avvio del programma interattivo
CMD ["python", "src/main.pyc"]
