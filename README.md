# EmoGo — Android Experience Sampling (Expo Router + FastAPI + MongoDB)

**Course:** Psychoinformatics & Neuroinformatics — Week 12, Multimodal Data. Starts from the instructor's `expo-router-mwe.zip` with a complete EmoGo implementation.

## What is included

- `frontend/` Android-ready Expo SDK 58 + Expo Router app
  - mood 1–5 with note (POST `/api/sentiments`)
  - optional one-second camera vlog (POST `/api/vlogs`)
  - reviewed foreground GPS and opt-in background tracking (POST `/api/gps`)
  - optional reminders at 09:00, 14:00 and 20:00
  - consent language and progress dashboard
- `backend/` FastAPI, MongoDB Atlas + GridFS for video bytes, `/docs`, `/health`, `/export`, CSV and JSON exports
- `tests/` backend integration tests using an in-memory mock MongoDB
- `render.yaml` Render Blueprint (free web service, prompts for secret)

## Important: source code is not a live deployment

No real Expo APK/build link, Render public web URL, or populated MongoDB database exists merely because this ZIP was generated. These require the account holder to connect a real Atlas cluster, deploy the backend, and sign the Expo build. **Do not hand in placeholder links.**

## Fastest setup — actual public service

### A. MongoDB Atlas

1. At <https://cloud.mongodb.com>, create a free Atlas cluster and a database user with a strong password.
2. Under Network Access, allow connections from your Render service. Render's free tier uses non-static outbound IPs; for a classroom project, if you must temporarily allow `0.0.0.0/0`, use a unique strong DB password and later restrict/revoke this access.
3. Copy the SRV connection string `mongodb+srv://...` (replace password and percent-encode special characters). **Never commit it or paste it into the public app.** Database is selected by `MONGODB_DB=emogo`.
4. MongoDB free tier capacity is limited; use short, small test clips.

### B. Backend — Render

1. Unzip and upload the *uncompressed* repository content (`backend`, `frontend`, `render.yaml`) to a GitHub repo; avoid uploading a ZIP alone.
2. Render Dashboard > New > Blueprint > your repository, apply `render.yaml`, then enter secret `MONGODB_URI` when prompted. Or New > Web Service, root directory **backend**, Python, build `pip install -r requirements.txt`, start `uvicorn main:app --host 0.0.0.0 --port $PORT`, environment variable `MONGODB_URI` from Atlas and optional `MONGODB_DB=emogo`.
3. Open `https://YOUR-SERVICE.onrender.com/health`, require `{"ok":true,"database":"connected"}`. Open `/export` and `/docs`.

### C. Android Expo preview APK

1. Inside `frontend`, copy `.env.example` to `.env`, set `EXPO_PUBLIC_API_URL=https://YOUR-SERVICE.onrender.com` (this is public API hostname, **not** MongoDB URI).
2. Install dependencies with `npm install && npx expo install --fix` and verify with `npx expo-doctor` (SDK 58/Node 20+).
3. Sign into Expo via `npx eas-cli login`; run `npx eas-cli build:configure` if prompted.
4. Run `npx eas-cli build -p android --profile preview` and follow Android signing prompts (choose Expo-generated keystore if offered). `eas.json` sets `android.buildType=apk`.
5. Submit the actual Expo build details URL (`https://expo.dev/accounts/.../projects/.../builds/...`). Do not substitute Expo Go preview link.

### D. Real data collection / acceptance

- Install APK and allow only the permissions needed. Submit at least 3 consented **mood** records, at least 3 **one-second vlog** records, and at least 3 **GPS** records.
- To meet **`Tlast - T1st > 12 hours`**, record one set in the morning and another set more than 12 hours later, with at least one additional entry in between. The server saves real UTC timestamps and `/api/stats` calculates each stream's actual time span; it will not pass at exactly 12h.
- Check `/api/stats` shows `all_met:true`. Check `/export` shows PASS for all three. Verify CSV/JSON downloads and that vlog video links work.
- Do **not** invent timestamps, upload someone else's footage, or collect sensitive home/work GPS. The TA-facing export is public. Use harmless classroom demonstration content only.

## Assignment deliverables

1. Real Android preview APK build URL on `expo.dev`.
2. Real backend data export page URL `https://YOUR-SERVICE.onrender.com/export` after data is collected.
3. The entire `EmoGo_Complete` source zip (front + back).

## Local tests

```
python -m pip install -r backend/requirements-dev.txt
python -m pytest -q tests
```

No MongoDB cloud connection is required for the test suite; it uses `mongomock`. For integration use a real Atlas cluster.

## API index

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Database health check |
| POST | `/api/sentiments` | Save mood score, note; server UTC timestamp |
| POST | `/api/gps` | Save lat/lng and permission-initiated source |
| POST | `/api/vlogs` | Multipart video upload, binary stored in GridFS |
| GET | `/api/vlogs/{id}/video` | Download uploaded video |
| GET | `/api/{sentiments,gps,vlogs}` | JSON record list |
| GET | `/api/stats` | Count, span, pass/fail for each type |
| GET | `/export` | HTML dashboard |
| GET | `/export/{kind}.csv` | CSV download |
| GET | `/export/{kind}.json` | JSON download |
| GET | `/docs` | Interactive FastAPI documentation |

## Privacy and limitations

- This is a **public classroom demonstration**, not a privacy-hardened production app. MongoDB credentials live **only** on Render.
- Uploaded GPS, notes and videos are publicly discoverable via the export URLs. Use consented/non-sensitive demonstration data.
- On Android, the OS may suspend optional background GPS; collection at exactly three times/day is **not guaranteed**. User-initiated records are reliable when connected.
- Vlog records are roughly one second via stop recording timer; exact duration varies with camera driver.
- No user authentication; do not deploy for real human-subjects research without consent, access control, encryption and institutional approval.
