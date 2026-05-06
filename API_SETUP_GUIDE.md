# API setup guide

_Last updated for this demo build: 2026-04-20_

## 1. APIs / services to connect first

### OpenAI API
Use this for the conversational Movi AI fallback / assistant.

Environment variables:
- `OPENAI_API_KEY`
- `OPENAI_MODEL`

Current code path:
- `services/openai_service.py`

Recommended start:
- model: `gpt-4.1-mini`
- keep a deterministic fallback when the key is missing

---

### Weather provider
For the current Python/web prototype, the easiest option is OpenWeather.

Environment variables:
- `OPENWEATHER_API_KEY`

Current code path:
- `services/weather_service.py`

Production iOS alternative:
- WeatherKit

---

### Apple developer services (iOS production)
Needed when you move from the web demo to the native iPhone app:
- Sign in with Apple
- HealthKit
- APNs
- WeatherKit
- TestFlight distribution

Environment variables / secrets typically needed on backend:
- `APPLE_TEAM_ID`
- `APPLE_KEY_ID`
- `APPLE_PRIVATE_KEY`
- `APPLE_BUNDLE_ID`

---

### Stripe / Stripe Connect
Needed for real bookings, partner payouts, and Gym Shield logic.

Environment variables:
- `STRIPE_SECRET_KEY`
- `STRIPE_PUBLISHABLE_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `STRIPE_CONNECT_CLIENT_ID`

Recommended setup:
1. Create platform account
2. Enable Connect
3. Create webhook endpoint
4. Store connected account IDs for partner facilities
5. Compute discount server-side only

---

## 2. Recommended backend platform for deploy

### Supabase + Postgres
Use this instead of SQLite in production.

Environment variables:
- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `DATABASE_URL`

What to move first:
- users / profiles
- gyms
- activities
- slots
- bookings
- points ledger

---

## 3. Optional but useful

### PostHog
Use for:
- onboarding funnel
- AI open rate
- mission completion rate
- booking conversion
- reward unlock rate

Environment variables:
- `POSTHOG_KEY`
- `POSTHOG_HOST`

---

## 4. Internal API surface already present

### Auth
- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/gym/register`
- `POST /auth/gym/login`

### AI
- `POST /ai/recommend`
- `POST /ai/chat`

### Info / health
- `GET /health`
- `GET /api/info`

### Demo UI
- `GET /`
- `GET /onboarding`
- `GET /discover`
- `GET /assistant`
- `GET /rewards`
- `GET /business`
- `GET /setup`

---

## 5. Practical order to configure

1. `OPENAI_API_KEY`
2. `OPENWEATHER_API_KEY`
3. `SECRET_KEY`
4. move DB to Postgres / Supabase
5. `STRIPE_*`
6. Apple production services
7. analytics

---

## 6. Notes
- Keep AI, rewards, booking and discounts server-side.
- Do not expose privileged keys to the client.
- Move the current SQLite demo to Postgres before deploy.
