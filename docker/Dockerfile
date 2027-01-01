# Image de l'API. A construire depuis la racine du projet :
#   docker build -f docker/Dockerfile -t prix-voiture-api:1.0 .
FROM python:3.11-slim
WORKDIR /app

# 1. Les bibliothèques d'abord : cette couche reste en cache tant que
#    requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Le code de l'API, et le dossier model/ s'il a été exporté.
#    Avec Compose, le modèle vient du Registry : model/ n'est pas nécessaire
COPY api/ ./

# 3. Afficher les messages tout de suite dans docker logs
ENV PYTHONUNBUFFERED=1
# 4. Par défaut, charger le modèle contenu dans l'image
ENV MODEL_URI=model
EXPOSE 8000

# 0.0.0.0 : joignable depuis l'extérieur du conteneur
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
