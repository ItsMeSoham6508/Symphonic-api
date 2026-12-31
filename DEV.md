# Integrating with the Symphonic API

Start a [self-hosted instance](INSTALLATION.md) and open [Swagger UI](http://localhost:8000/docs). Expand `GET /api/songs-manager/songs`, select **Try it out**, then **Execute** to see your library and the equivalent `curl` command.

The examples use `http://localhost:8000`. If your client runs on another device, replace `localhost` with the server's hostname or IP address.

**Access control:** Symphonic is designed for self-hosted environments and does not enforce application-level authentication. Instance administrators are responsible for restricting access through appropriate network controls or external authentication mechanisms. Direct exposure to the public internet is strongly discouraged.

## List and play songs

```sh
curl http://localhost:8000/api/songs-manager/songs
```

An empty library returns `{"data":[]}`. Each song has a numeric `id`. Use that ID for playback, not `yt_id` or the server's `song_file_path`.

This browser example adds an audio player for the first song. Run it after the page body has loaded, then press play.

```js
const base = 'http://localhost:8000';

async function showPlayer() {
  const response = await fetch(`${base}/api/songs-manager/songs`);
  if (!response.ok) throw new Error(`Library request failed: ${response.status}`);

  const { data: songs } = await response.json();
  if (!songs.length) {
    document.body.append('No songs yet.');
    return;
  }

  const song = songs[0];
  const player = new Audio(`${base}/api/songs/test?song_id=${song.id}`);
  player.controls = true;
  document.body.append(song.title, player);
}

showPlayer().catch(console.error);
```

Despite its name, `GET /api/songs/test` serves the audio file. For cover art, use `GET /api/songs/image?song_id=1`. Both routes take `song_id` as a query parameter. If the song doesn't exist, they return JSON instead of a file, even with HTTP 200. Check `Content-Type` before treating a response as binary data.

## Upload MP3 files

Send `multipart/form-data` with the field name `file`. For multiple uploads, repeat **the same field name**. Let `curl` or the browser set the multipart boundary.

```sh
curl -F 'file=@track.mp3' http://localhost:8000/api/upload/upload-single

curl -F 'file=@first.mp3' -F 'file=@second.mp3' \
  http://localhost:8000/api/upload/upload-multiple
```

A single upload returns its result under `data`. A batch returns an object keyed by filename, with each file's result under its own `data` key.

## Create a playlist and add a song

This Python example uses `requests`. It checks for a song before creating a playlist, then uses the IDs returned by the API.

```python
import requests

base = 'http://localhost:8000/api/songs-manager'


def request(method, path, **kwargs):
    response = requests.request(method, base + path, timeout=15, **kwargs)
    response.raise_for_status()
    return response.json()['data']


songs = request('GET', '/songs')
if not songs:
    raise SystemExit('Upload a song first.')

playlist = request('POST', '/playlist', json={
    'playlist_name': 'Favorites',
    'description': 'Tracks to revisit',
})
request('POST', '/playsong-association', json={
    'playlist_id': playlist['id'],
    'song_id': songs[0]['id'],
})
print(request('GET', f"/songs-list/{playlist['id']}"))
```

## Troubleshooting requests

- **400:** Check `detail` for the reason an upload was rejected.
- **422:** Check `detail` for missing fields, invalid types, or a parameter sent in the wrong place.
- **500:** Check the server logs. The API's generic exception handler returns an `ERROR` field. Avoid displaying raw server errors to users.

## API reference

Use the documentation served by your instance for the full route list and request schemas, including the `/api/ytdlp` endpoints.

| Resource | Use it to |
| --- | --- |
| [Swagger UI](http://localhost:8000/docs) | Send requests against your running instance. Write and delete operations affect real data. |
| [ReDoc](http://localhost:8000/redoc) | Browse endpoints and data models. |
| [OpenAPI schema](http://localhost:8000/openapi.json) | Import the API into a client tool or generate a client library. |
