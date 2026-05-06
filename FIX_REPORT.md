# Fixes applied

## Safe fixes completed
- Added `schema.sql` as a single database source of truth.
- Rewrote `init_db.py` to rebuild the database and seed demo data.
- Rewrote `seed_data.py` with realistic demo entities aligned to the product workflow:
  - demo users and profiles
  - facilities / gyms
  - activities
  - time slots
  - bookings
  - missions
  - points ledger
  - tiers and rewards
  - chat memory and AI logs
- Added new tables for a navigable product demo:
  - `time_slots`
  - `bookings`
  - `tiers`
  - `point_transactions`
- Centralized DB access in `utils/db.py`.
- Registered auth blueprint in `app.py`.
- Fixed user auth to use `location_type` and canonical values.
- Added gym auth DB support (`email`, `password`) in schema and runtime guard.
- Rewrote `gym/activities.py` to use the real `activities` schema plus `gym_activities`.
- Fixed `/ai/recommend` so it can use `user_id` and load a real profile.
- Fixed `/ai/chat` logging and GPS checks.
- Removed import-time crash and secret logging from `services/openai_service.py`.
- Moved weather key loading to environment variables and added safe fallback.
- Removed committed `.env`, added `.env.example` and `.gitignore`.
- Added `requirements.txt`.

## Navigable UI added
- Added a multi-page UI:
  - `/` dashboard
  - `/onboarding`
  - `/discover`
  - `/assistant`
  - `/rewards`
  - `/business`
  - `/setup`
- Added CTA-based demo actions with forms instead of manual requests:
  - complete mission
  - book slot
  - ask Movi AI
- Added a setup page to show the internal endpoints and the external services that will be needed.

## Workflow validation
- Added `workflow_check.py`.
- Generated `WORKFLOW_CHECK.md`.
- The validation now checks:
  - seed completeness
  - slot integrity
  - booking integrity
  - profile completeness
  - AI recommendation output for demo users

## Important note
I could rebuild the SQLite database locally with `init_db.py` and run the workflow checks, but I could not run the Flask server end-to-end in this environment because Flask is not installed in the container runtime.
