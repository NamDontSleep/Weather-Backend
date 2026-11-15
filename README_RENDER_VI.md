# Weather AI Backend - Render Free

## Deploy
1. Upload the contents of this folder to a new GitHub repository (do not upload `.env`).
2. In Render choose New + > Blueprint and connect that repository. Render reads `render.yaml`.
3. Enter `GROQ_API_KEY` when prompted. Keep it private. `GROQ_MODEL` is already set to `openai/gpt-oss-20b`.
4. Choose the Free plan and create the service.
5. When deploy succeeds, open `https://<service-name>.onrender.com/health`. Expected JSON includes `"status":"ok"` and `"groq_configured":true`.

## Android
Set `AI_BASE_URL=https://<service-name>.onrender.com/` in the Android project's `local.properties`, then sync/rebuild/reinstall. Keep the trailing slash. The app calls `POST /api/chat`.

## Notes
- This package contains only the FastAPI backend, not the Android app.
- Never commit `.env` or put `GROQ_API_KEY` in Android or APK.
- This starter does not enable `APP_CLIENT_TOKEN`; add authentication/rate limiting before exposing a public production API.
- Render Free sleeps after 15 minutes without inbound traffic; the first request after sleep may take about a minute.
