# Moodify — Spotify by Mood

Local Flask app that maps 7 moods to Spotify playlists and provides an inline miniplayer (Web Playback SDK) or fallback embed.

Setup (macOS):

```bash
cd Spotify_Mood_Selection
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with:

```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=http://localhost:5000/callback
FLASK_SECRET_KEY=change-me
```

Run:

```bash
source env/bin/activate
python app.py
```

Open http://localhost:5000 and click "Login with Spotify". After login, click a mood to play.
