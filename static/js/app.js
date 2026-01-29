document.addEventListener('DOMContentLoaded', () => {
  const moodButtons = document.querySelectorAll('.mood');
  moodButtons.forEach(btn => {
    btn.addEventListener('click', async () => {
      const mood = btn.dataset.mood;
      console.log('[Moodify] clicked mood:', mood);
      const res = await fetch(`/api/moods?mood=${encodeURIComponent(mood)}`);
      const data = await res.json();
      console.log('[Moodify] /api/moods response:', data);
      if (data.error) {
        alert('Error: ' + data.error);
        return;
      }
      const playlist = data.playlist_uri;
      console.log('[Moodify] playlist uri:', playlist);
      // Try to get token and play via Web Playback SDK
      const tokenRes = await fetch('/api/token');
      if (tokenRes.status === 200) {
        const tokenData = await tokenRes.json();
        window.MOODIFY_TOKEN = tokenData.access_token;
        // let player.js handle connecting / playing when available
        if (window.playOnDevice) {
          window.playOnDevice(playlist);
        } else {
          // fallback: embed the playlist
          showEmbed(playlist);
        }
      } else {
        // not authenticated — show embed with instruction
        showEmbed(playlist);
      }
    });
  });

  const playPause = document.getElementById('play-pause');
  playPause.addEventListener('click', () => {
    if (window.togglePlay) window.togglePlay();
  });
});

function showEmbed(uri) {
  const embedArea = document.getElementById('embed-area');
  // Convert spotify:playlist:{id} -> open.spotify.com/embed/playlist/{id}
  if (!uri) {
    embedArea.textContent = 'No playlist available for this mood.';
    return;
  }
  uri = uri.trim();
  // support spotify:playlist:ID and https://open.spotify.com/playlist/ID
  let id = null;
  let m = uri.match(/spotify:playlist:([^?\s]+)/i);
  if (m) id = m[1];
  if (!id) {
    m = uri.match(/open\.spotify\.com\/playlist\/([^?\s]+)/i);
    if (m) id = m[1];
  }
  if (id) {
    embedArea.innerHTML = `<iframe src="https://open.spotify.com/embed/playlist/${id}" width="100%" height="380" frameborder="0" allowtransparency="true" allow="encrypted-media"></iframe>`;
  } else {
    embedArea.textContent = 'Unable to embed: unsupported uri';
  }
}
