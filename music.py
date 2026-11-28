"""
YouTube Music & Custom Boss Playlist Manager for Jarvis AI (jague-AI)
Supports playing any requested song on YouTube, playing custom Boss playlists,
and adding new favorite songs to my_playlist.json via voice commands.
"""

import os
import json
import random
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLAYLIST_PATH = os.path.join(BASE_DIR, "my_playlist.json")


def load_boss_playlist():
    """Loads the Boss's personal favorite songs playlist"""
    if os.path.exists(PLAYLIST_PATH):
        try:
            with open(PLAYLIST_PATH, "r") as f:
                return json.load(f)
        except Exception:
            pass

    # Default starter playlist
    default_playlist = {
        "playlist_url": "",
        "songs": [
            "Iron Man AC DC Back in Black",
            "Kesariya Brahmastra",
            "Lofi Hip Hop Radio Beats to Relax",
            "Unstoppable Sia",
            "Believer Imagine Dragons"
        ]
    }
    save_boss_playlist(default_playlist)
    return default_playlist


def save_boss_playlist(data):
    """Saves playlist to my_playlist.json"""
    with open(PLAYLIST_PATH, "w") as f:
        json.dump(data, f, indent=2)


def add_song_to_playlist(song_name):
    """Adds a new song to the Boss's playlist"""
    playlist_data = load_boss_playlist()
    clean_name = song_name.strip().title()

    if clean_name and clean_name not in playlist_data["songs"]:
        playlist_data["songs"].append(clean_name)
        save_boss_playlist(playlist_data)
        return f"Added '{clean_name}' to your personal playlist, Boss."
    return f"'{clean_name}' is already in your playlist, Boss."


def play_song(command):
    """
    Handles playing music commands:
    - 'play my music' / 'play my songs' / 'play my playlist' -> plays from Boss playlist
    - 'add [song] to my playlist' -> adds song to playlist
    - 'play [song name]' -> plays requested song on YouTube
    """
    raw_cmd = command.lower().strip()

    # 1. Add song to playlist command
    if "add" in raw_cmd and ("my playlist" in raw_cmd or "my songs" in raw_cmd or "my music" in raw_cmd):
        song_to_add = (
            raw_cmd.replace("add", "")
            .replace("to my playlist", "")
            .replace("to my songs", "")
            .replace("to my music", "")
            .replace("playlist", "")
            .strip()
        )
        if song_to_add:
            return add_song_to_playlist(song_to_add)

    # 2. Play Boss Personal Playlist
    if any(phrase in raw_cmd for phrase in [
        "play my music", "play my song", "play my songs",
        "play my playlist", "play boss playlist", "start my music",
        "play my favorite music", "play my favorite songs"
    ]):
        playlist_data = load_boss_playlist()

        # If custom YouTube playlist URL is set, open it
        if playlist_data.get("playlist_url"):
            webbrowser.open(playlist_data["playlist_url"])
            return "Opening your custom YouTube playlist, Boss."

        # Otherwise pick a random song from Boss's favorite songs list
        songs_list = playlist_data.get("songs", [])
        if songs_list:
            chosen_song = random.choice(songs_list)
            try:
                import pywhatkit
                print(f"Playing Boss Song: {chosen_song}")
                pywhatkit.playonyt(chosen_song)
                return f"Playing your favorite track: {chosen_song}, Boss."
            except Exception:
                webbrowser.open(f"https://www.youtube.com/results?search_query={chosen_song}")
                return f"Opening YouTube for {chosen_song}, Boss."

    # 3. Play Specific Song Requested by User
    clean_song = (
        raw_cmd.replace("play", "")
        .replace("song", "")
        .replace("music", "")
        .replace("on youtube", "")
        .strip()
    )

    if not clean_song:
        return "Which song would you like me to play, Boss?"

    try:
        import pywhatkit
        print(f"Playing: {clean_song}")
        pywhatkit.playonyt(clean_song)
        return f"Playing {clean_song} on YouTube, Boss."
    except Exception:
        webbrowser.open(f"https://www.youtube.com/results?search_query={clean_song}")
        return f"Opening YouTube for {clean_song}, Boss."


if __name__ == "__main__":
    print(play_song("play my music"))