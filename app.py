import os
import time
from flask import Flask, session, redirect, request, url_for, render_template, jsonify
from dotenv import load_dotenv
import spotify_client
import requests

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-secret')

# Curated public playlist URIs (change any ID to your preferred playlist)
MOOD_PLAYLISTS = {
    "Happy": "spotify:playlist:37i9dQZF1DX3rxVfibe1L0",     # Mood Booster
    "Calm": "spotify:playlist:37i9dQZF1DX4sWSpwq3LiO",      # Peaceful Piano
    "Energetic": "spotify:playlist:37i9dQZF1DX76Wlfdnj7AP", # Beast Mode
    "Sad": "spotify:playlist:37i9dQZF1DX7qK8ma5wgG1",       # Sad Songs (alternate)
    "Romantic": "spotify:playlist:37i9dQZF1DX50QitC6Oqtn",  # Love Songs
    "Focused": "spotify:playlist:37i9dQZF1DXbITWG1ZJKYt",   # Lo-Fi Beats
    "Chill": "spotify:playlist:37i9dQZF1DX4WYpdgoIcn6",     # Chill Hits
}

@app.route('/')
def index():
    return render_template('index.html', logged_in=('access_token' in session))

@app.route('/login')
def login():
    return redirect(spotify_client.get_authorize_url())

@app.route('/callback')
def callback():
    code = request.args.get('code')
    if not code:
        return 'Missing code', 400
    token_data = spotify_client.exchange_code_for_token(code)
    if not token_data:
        return 'Token exchange failed', 500
    session['access_token'] = token_data['access_token']
    session['refresh_token'] = token_data.get('refresh_token')
    session['expires_at'] = int(time.time()) + token_data.get('expires_in', 3600)
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/api/moods')
def api_moods():
    mood = request.args.get('mood')
    if not mood or mood not in MOOD_PLAYLISTS:
        return jsonify({'error': 'invalid mood'}), 400
    uri = MOOD_PLAYLISTS[mood]
    # Quick server-side check: if this is a playlist URI, verify embed URL is reachable
    try:
        if isinstance(uri, str) and uri.startswith('spotify:playlist:'):
            pid = uri.split(':')[-1]
            embed_url = f'https://open.spotify.com/embed/playlist/{pid}'
            head = requests.head(embed_url, timeout=5)
            if head.status_code != 200:
                return jsonify({'error': 'playlist_unavailable', 'message': 'playlist embed returned status ' + str(head.status_code)}), 502
    except Exception as e:
        return jsonify({'error': 'check_failed', 'message': str(e)}), 502
    return jsonify({'mood': mood, 'playlist_uri': uri})

@app.route('/api/token')
def api_token():
    # Returns a usable access token for frontend playback. Server will refresh if expired.
    if 'access_token' not in session:
        return jsonify({'error': 'not_authenticated'}), 401
    expires_at = session.get('expires_at', 0)
    if time.time() > expires_at - 60:
        # refresh
        refreshed = spotify_client.refresh_access_token(session.get('refresh_token'))
        if not refreshed:
            return jsonify({'error': 'refresh_failed'}), 500
        session['access_token'] = refreshed['access_token']
        session['expires_at'] = int(time.time()) + refreshed.get('expires_in', 3600)
    return jsonify({'access_token': session['access_token']})

@app.route('/api/search')
def api_search():
    q = request.args.get('q')
    if not q:
        return jsonify({'error': 'missing query'}), 400
    token = session.get('access_token')
    if not token:
        return jsonify({'error': 'not_authenticated'}), 401
    results = spotify_client.search_playlists(q, token)
    return jsonify(results)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
