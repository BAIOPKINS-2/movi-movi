# Live integration map

## Stato reale del progetto

### Già collegato nel codice
- `SECRET_KEY` → usato in `app.py`
- `MOVITAE_DB_PATH` → usato in `utils/db.py`
- `OPENAI_API_KEY` / `OPENAI_MODEL` → usati in `services/openai_service.py`
- `OPENWEATHER_API_KEY` → usato in `services/weather_service.py`

### Preparato nel file `.env.example` ma non ancora implementato in runtime
- `STRIPE_SECRET_KEY`
- `STRIPE_PUBLISHABLE_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `STRIPE_CONNECT_CLIENT_ID`
- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `DATABASE_URL`
- `APPLE_TEAM_ID`
- `APPLE_KEY_ID`
- `APPLE_PRIVATE_KEY`
- `APPLE_BUNDLE_ID`
- `POSTHOG_KEY`
- `POSTHOG_HOST`

## Dove inserire le chiavi

1. Duplica `.env.example` in `.env`
2. Compila solo le chiavi che stai davvero usando
3. Riavvia l'app Flask

Esempio minimo per la demo:

```env
SECRET_KEY=una-chiave-lunga-e-casuale
MOVITAE_DB_PATH=/percorso/assoluto/o/relativo/movitae.db
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4.1-mini
OPENWEATHER_API_KEY=...
```

## Dove vengono lette

- `app.py` → legge `SECRET_KEY`
- `utils/db.py` → legge `MOVITAE_DB_PATH`
- `services/openai_service.py` → legge `OPENAI_API_KEY`, `OPENAI_MODEL`
- `services/weather_service.py` → legge `OPENWEATHER_API_KEY`

## Nuove API interne aggiunte per collegare client e business

### Cliente
- `GET /api/user/settings?user_id=1`
- `POST /api/user/settings`

### Business
- `GET /api/business/overview`
- `GET /api/business/overview?gym_id=1`

## Esempio payload impostazioni utente

```json
{
  "user_id": 1,
  "name": "Giulia Rossi",
  "energy_level": "medium",
  "stress_level": "low",
  "goal": "movement",
  "available_time": 35,
  "location_type": "outdoor",
  "preferred_intensity": "medium",
  "preferred_duration": 30,
  "preferred_activity_type": "movement"
}
```

## Stato funzionale

- lato cliente: onboarding, dashboard, discover, coach, booking, rewards, settings
- lato business: vista business con lettura booking e inventory demo
- collegamento tra i due lati: la prenotazione cliente alimenta le tabelle condivise (`bookings`, `time_slots`, `gyms`) lette anche dalla vista business

## Cosa manca per il go-live reale
- pagamenti Stripe reali
- auth/token production-ready
- database Postgres/Supabase al posto di SQLite
- servizi Apple / HealthKit / APNs
- analytics PostHog
