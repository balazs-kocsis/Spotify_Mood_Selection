// Minimal Web Playback SDK glue. Exposes playOnDevice(context_uri) and togglePlay().
(function () {
  let player = null;
  let deviceId = null;
  let isPlaying = false;

  function loadSDK(cb) {
    if (window.Spotify) return cb();
    const tag = document.createElement('script');
    tag.src = 'https://sdk.scdn.co/spotify-player.js';
    tag.onload = cb;
    document.head.appendChild(tag);
  }

  async function initPlayer() {
    loadSDK(() => {
      window.onSpotifyWebPlaybackSDKReady = () => {
        const token = window.MOODIFY_TOKEN;
        if (!token) return;
        player = new Spotify.Player({
          name: 'Moodify Web Player',
          getOAuthToken: cb => cb(token)
        });

        player.addListener('ready', ({ device_id }) => {
          deviceId = device_id;
          document.getElementById('player-status').textContent = 'Player ready (device id: ' + device_id + ')';
        });

        player.addListener('player_state_changed', state => {
          try {
            isPlaying = !!state && !state.paused;
            let nowText = '';
            if (state && state.track_window && state.track_window.current_track) {
              const t = state.track_window.current_track;
              const artists = Array.isArray(t.artists) ? t.artists.map(a => a.name).join(', ') : '';
              nowText = (t.name || '') + (artists ? ' — ' + artists : '');
            }
            const nowEl = document.getElementById('now-playing');
            if (nowEl) nowEl.textContent = nowText;
          } catch (err) {
            console.warn('Error processing player_state_changed', err);
          }
        });

        player.connect();
      };
    });
  }

  window.playOnDevice = async function (context_uri) {
    if (!context_uri) return;
    if (!window.MOODIFY_TOKEN) {
      alert('Please login to Spotify for inline playback, or use the embed fallback.');
      return;
    }
    if (!deviceId) {
      await initPlayer();
      // give player a moment to become ready
      await new Promise(r => setTimeout(r, 1200));
    }
    // Call Web API to start playback on device
    const token = window.MOODIFY_TOKEN;
    const url = 'https://api.spotify.com/v1/me/player/play' + (deviceId ? '?device_id=' + deviceId : '');
    const body = { context_uri };
    const resp = await fetch(url, {
      method: 'PUT',
      headers: { 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    if (resp.status === 204) {
      document.getElementById('player-status').textContent = 'Playing on your Spotify account.';
    } else {
      const txt = await resp.text();
      document.getElementById('player-status').textContent = 'Playback API response: ' + resp.status + ' ' + txt;
    }
  };

  window.togglePlay = async function () {
    if (!window.MOODIFY_TOKEN) return;
    if (!deviceId) return;
    const token = window.MOODIFY_TOKEN;
    // Get current playback state
    const stateResp = await fetch('https://api.spotify.com/v1/me/player', { headers: { 'Authorization': 'Bearer ' + token } });
    if (stateResp.status === 204) return;
    const state = await stateResp.json();
    if (state && state.is_playing) {
      await fetch('https://api.spotify.com/v1/me/player/pause?device_id=' + deviceId, { method: 'PUT', headers: { 'Authorization': 'Bearer ' + token } });
    } else {
      await fetch('https://api.spotify.com/v1/me/player/play?device_id=' + deviceId, { method: 'PUT', headers: { 'Authorization': 'Bearer ' + token } });
    }
  };

})();
