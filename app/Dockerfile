FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501 5000

# Script pour lancer l'API en arrière-plan et Streamlit en premier plan
CMD ["sh", "-c", "python vulnerable_api.py & streamlit run app.py --server.address=0.0.0.0"]