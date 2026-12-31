import asyncio

from winsdk.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager
)

async def get_session():
    manager = await GlobalSystemMediaTransportControlsSessionManager.request_async()
    session = manager.get_current_session()

    return session

async def get_media_info(session):
    if session is None:
        print("No Session Found")
        return

    media_info = await session.try_get_media_properties_async()
    timeline = session.get_timeline_properties()

    track = media_info.title
    artist = media_info.artist
    album = media_info.album_title
    duration = timeline.end_time.total_seconds()

    return track, artist, album, duration

async def get_current_time(session):
    if session is None:
        print("No Session Found")
        return
 
    timeline = session.get_timeline_properties()
    current_time = timeline.position.total_seconds()

    return current_time