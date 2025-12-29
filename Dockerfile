# RTT v2 - Reddit to Telegram bot con WebUI
FROM python:3.11-slim

# Imposta directory di lavoro
WORKDIR /app

# Copia requirements e installa dipendenze
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia il codice
COPY app/ ./app/

# Crea directory data
RUN mkdir -p /app/data

# Esponi porta WebUI
EXPOSE 1131

# Comando per eseguire il bot con uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "1131"]
