import os
import base64
import requests

SPOTIFY_TOKEN_URL = 'https://accounts.spotify.com/api/token'
SPOTIFY_AUTHORIZE_URL = 'https://accounts.spotify.com/authorize'
SPOTIFY_API_BASE = 'https://api.spotify.com/v1'

CLIENT_ID = os.environ.get('SPOTIFY_CLIENT_ID')
CLIENT_SECRET = os.environ.get('SPOTIFY_CLIENT_SECRET')
REDIRECT_URI = os.environ.get('SPOTIFY_REDIRECT_URI')

SCOPES = 'user-read-playback-state user-modify-playback-state streaming playlist-read-private'

def _basic_auth_header():
    creds = f"{CLIENT_ID}:{CLIENT_SECRET}".encode('utf-8')
    return {'Authorization': 'Basic ' + base64.b64encode(creds).decode('utf-8')}

def get_authorize_url(state=None):
    params = {
        'response_type': 'code',
        'client_id': CLIENT_ID,
        'scope': SCOPES,
        'redirect_uri': REDIRECT_URI,
    }
    if state:
        params['state'] = state
    from urllib.parse import urlencode
    return SPOTIFY_AUTHORIZE_URL + '?' + urlencode(params)

def exchange_code_for_token(code):
    data = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI,
    }
    headers = _basic_auth_header()
    resp = requests.post(SPOTIFY_TOKEN_URL, data=data, headers=headers)
    if resp.status_code != 200:
        return None
    return resp.json()

def refresh_access_token(refresh_token):
    data = {'grant_type': 'refresh_token', 'refresh_token': refresh_token}
    headers = _basic_auth_header()
    resp = requests.post(SPOTIFY_TOKEN_URL, data=data, headers=headers)
    if resp.status_code != 200:
        return None
    return resp.json()

def search_playlists(query, access_token, limit=5):
    url = f"{SPOTIFY_API_BASE}/search"
    headers = {'Authorization': f'Bearer {access_token}'}
    params = {'q': query, 'type': 'playlist', 'limit': limit}
    resp = requests.get(url, headers=headers, params=params)
    if resp.status_code != 200:
        return {'error': resp.text}
    return resp.json()

def play_on_device(device_id, context_uri, access_token, position_ms=0):
    url = f"{SPOTIFY_API_BASE}/me/player/play"
    headers = {'Authorization': f'Bearer {access_token}', 'Content-Type': 'application/json'}
    params = {}
    if device_id:
        params['device_id'] = device_id
    body = {'context_uri': context_uri}
    if position_ms:
        body['position_ms'] = position_ms
    resp = requests.put(url, headers=headers, params=params, json=body)
    return resp.status_code, resp.text
