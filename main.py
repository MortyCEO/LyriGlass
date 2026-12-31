
import sys
import asyncio
import qasync

from PySide6 import QtWidgets, QtCore

import media_detector
import lyrics_engine
import interface


async def load_song():
    print("Cerco una sessione...")

    session = await media_detector.get_session()

    if session is None:
        return None

    media_data = await media_detector.get_media_info(session)

    if media_data is None:
        return None

    print("Dati musicali:", media_data)

    track, artist, album, duration = media_data

    params = lyrics_engine.set_params(track, artist, album, duration)
    timestamps, texts = lyrics_engine.get_lyrics(params)

    if not timestamps or not texts:
        print("Lyrics sincronizzate non trovate.")
        return None

    return timestamps, texts, session, track, artist, album


def get_current_lines(timestamps, texts, current_time):
    if not timestamps or not texts:
        return ["", "", "", ""]

    current_index = -1

    for i in range(len(timestamps)):
        if timestamps[i] <= current_time:
            current_index = i
        else:
            break

    if current_index == -1:
        return [
            "",
            texts[0],
            texts[1] if len(texts) > 1 else "",
            texts[2] if len(texts) > 2 else ""
        ]

    previous_index = current_index - 1
    next_index = current_index + 1
    after_next_index = current_index + 2

    previous = texts[previous_index] if previous_index >= 0 else ""
    current = texts[current_index]
    next_line = texts[next_index] if next_index < len(texts) else ""
    after_next = texts[after_next_index] if after_next_index < len(texts) else ""

    return [previous, current, next_line, after_next]


async def main():
    widget = interface.LyricViewer()
    widget.show()

    song_data = await load_song()

    timestamps = []
    texts = []
    session = None
    current_track = None

    if song_data is not None:
        timestamps, texts, session, track, artist, album = song_data
        current_track = (track, artist, album)

    async def update():
        if session is None:
            return

        current_time = await media_detector.get_current_time(session)
        current_lines = get_current_lines(timestamps, texts, current_time)

        widget.update_lyrics(current_lines)

    lyrics_timer = QtCore.QTimer()
    lyrics_timer.timeout.connect(
        lambda: asyncio.create_task(update())
    )
    lyrics_timer.start(100)

    async def check_song():
        nonlocal timestamps, texts, session, current_track

        new_session = await media_detector.get_session()

        if new_session is None:
            timestamps = []
            texts = []
            session = None
            current_track = None

            widget.update_lyrics(["", "", "", ""])
            return

        media_data = await media_detector.get_media_info(new_session)

        if media_data is None:
            return

        track, artist, album, duration = media_data
        new_track = (track, artist, album)

        if not track or not artist:
            return
        if new_track == current_track:
            return

        print("Cambio canzone rilevato:", new_track)

        new_song_data = await load_song()

        if new_song_data is None:
            return

        timestamps, texts, session, track, artist, album = new_song_data
        current_track = (track, artist, album)

        widget.update_lyrics(["", "", "", ""])

        print("Nuove lyrics caricate!")

    song_timer = QtCore.QTimer()
    song_timer.timeout.connect(
        lambda: asyncio.create_task(check_song())
    )
    song_timer.start(1000)

    quit_event = asyncio.Event()
    app.aboutToQuit.connect(quit_event.set)
    await quit_event.wait()


app = QtWidgets.QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)

loop = qasync.QEventLoop(app)
asyncio.set_event_loop(loop)

with loop:
    loop.run_until_complete(main())
