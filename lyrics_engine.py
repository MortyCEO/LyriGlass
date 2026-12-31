import requests

url = "https://lrclib.net/api/get"

def set_params(track, artist, album, duration):
    params = {
        "track_name": track,
        "artist_name": artist,
        "album_name": album,
        "duration": duration
    }
    return params

def get_lyrics(params):
    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()

    lyrics = data.get("syncedLyrics")

    if not lyrics:
        print("Nessuna lyrics sincronizzata trovata.")
        return [], []

    timestamps = []
    texts = []

    lines = lyrics.splitlines()

    for line in lines:
        if line:
            timestamp, text = line.split("]", 1)

            timestamp = timestamp[1:]
            timestamp_parts = timestamp.split(":")

            timestamp_seconds = (
                float(timestamp_parts[0]) * 60 +
                float(timestamp_parts[1])
            )

            timestamps.append(timestamp_seconds)
            texts.append(text.strip())

    return timestamps, texts