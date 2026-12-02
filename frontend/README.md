# EmoGo front end

Based on the instructor's `expo-router-mwe.zip`; Expo Router + Expo SDK 58.

## Configuration

Copy `.env.example` to `.env` and replace `https://YOUR-RENDER-SERVICE.onrender.com` with your **real deployed FastAPI** HTTPS URL. Do not point to localhost when building Android APK.

```
npm install
npx expo install --fix
npx expo-doctor
npx expo start
```

> Native module versions are resolved by `npx expo install --fix` for the installed SDK. Confirm package compatibility with `expo-doctor` before building.

## APK

```
npm install -g eas-cli
npx eas-cli login
npx eas-cli build:configure
npx eas-cli build -p android --profile preview
```

The APK install link appears in the resulting Expo Build page (`expo.dev/accounts/.../projects/.../builds/...`). This needs an Expo account and cannot be created merely by packaging code.

## Safety

Exports intentionally public. Use fictional participant ID `demo` and consented/non-identifying demo data. Do not upload actual home/work coordinates or videos of others without permission.

## Behavior

- Mood: 1–5 score plus optional note, POSTed to `/api/sentiments`.
- Vlog: records ~1 second on explicit tap, allows discard, uploads via POST `/api/vlogs`.
- GPS: foreground request + review + explicit upload, with opt-in background updates and permanent notification.
- Home: collection counts/timestamps, optional three daily local notifications, link to public export.
- Server timestamps are authoritative. Don't manipulate timestamps to meet the 12-hour criterion.
