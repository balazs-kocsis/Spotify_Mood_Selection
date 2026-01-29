This repository implements a small Flask web app that maps seven moods to Spotify playlists and offers an inline miniplayer (Web Playback SDK) with an embed fallback.

Getting started
- Python venv: create and use the `env` venv inside `Spotify_Mood_Selection`. See `README.md` for commands.
- Environment variables: set `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_REDIRECT_URI`, and `FLASK_SECRET_KEY`. See `.env.example`.

Important files and responsibilities
- `app.py`: Flask entrypoint. Routes:
  - `/` serves `templates/index.html`.
  - `/login` redirects to Spotify authorize URL (uses `spotify_client.get_authorize_url()`).
  - `/callback` exchanges code for tokens and stores them in the session.
  - `/api/moods?mood=...` returns the mapped playlist URI for a mood.
  - `/api/token` returns a valid access token (refreshes server-side when expired).
- `spotify_client.py`: Encapsulates Spotify OAuth token exchange, refresh, simple search and play call helpers. Keep credentials server-side only.
- `templates/index.html` + `static/js/*` + `static/css/*`: Frontend UI containing the 7 mood smilies and miniplayer glue. `static/js/player.js` contains the minimal Web Playback SDK integration.

Design notes the agent should keep in mind
- OAuth flow: follow Authorization Code flow. Tokens are stored in Flask session here; avoid exposing `SPOTIFY_CLIENT_SECRET` anywhere in the frontend.
- Playback: the app attempts Web Playback SDK first (requires token and Spotify Premium user). If no token / player available, it falls back to an `open.spotify.com/embed` iframe.
- Playlist IDs are placeholders in `app.py` (`MOOD_PLAYLISTS`). Use the Search endpoint (`/api/search`) or manual copy from open.spotify.com to fill in real playlist IDs.

Patterns and conventions
- Keep backend responsibilities small: token exchange/refresh, proxying search if needed, and returning tokens to the frontend via `/api/token` only when authenticated.
- Frontend expects token JSON `{ access_token: '...' }` from `/api/token`. `static/js/player.js` then initializes the Web Playback SDK with that token.
- Use `<button>` elements for smilies (accessible, keyboard-focusable). The UI adds `aria-label` attributes; preserve them when modifying `templates/index.html`.

Developer workflows
- Install deps: `pip install -r requirements.txt` (use venv).
- Start dev server: `python app.py` (listens on `localhost:5000` by default).
- For testing Web Playback SDK over HTTPS in dev, use `ngrok http 5000` and set `SPOTIFY_REDIRECT_URI` to the `https://` ngrok URL.

When editing or extending
- If adding new OAuth scopes, update `SCOPES` in `spotify_client.py` and redeploy the app in the Spotify Developer Dashboard (redirect URI must match exactly).
- For reliable playback control prefer using the Web API `PUT /v1/me/player/play?device_id=...` as implemented in `static/js/player.js`.
- If adding persistent user accounts, replace session storage with a DB-backed token store and rotate refresh tokens securely.

Quick troubleshooting hints
- "invalid_grant" on token exchange: confirm `SPOTIFY_REDIRECT_URI` matches the exact URI in the Spotify dashboard (including trailing slash).
- Playback not starting: ensure user has Spotify Premium and the token includes `streaming` scope; check browser console for CORS or blocked mixed-content messages.
- Token refresh failures: inspect `spotify_client.refresh_access_token()` response — expired/invalid refresh token requires re-login.

Ask for clarification if any of the placeholder playlist URIs should be pre-populated with specific public playlist IDs and I will update `app.py` and the UI accordingly.
