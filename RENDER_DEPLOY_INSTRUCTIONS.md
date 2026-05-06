# Deploy su Render

Questa cartella è pronta per Render.

## Impostazioni Render

- Environment: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn wsgi:app --bind 0.0.0.0:$PORT`
- Python version: `3.12.7`

## Variabili ambiente

Inserisci su Render > Environment:

- `OPENAI_API_KEY`
- `OPENAI_MODEL=gpt-4.1-mini`
- `OPENWEATHER_API_KEY` se vuoi usare il meteo reale
- `GOOGLE_MAPS_API_KEY` se vuoi usare Google Maps reale
- `SECRET_KEY` con un valore casuale

## Nota importante

Non caricare mai `.env` su GitHub o Render. Usa solo le Environment Variables di Render.
