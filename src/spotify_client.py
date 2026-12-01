import os
import time
import spotipy
from spotipy.oauth2 import SpotifyOAuth


class SpotifyClient:
    SCOPES = "user-top-read user-read-recently-played"

    def __init__(self):
        self.client_id = os.getenv("SPOTIFY_CLIENT_ID")
        self.client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
        self.redirect_uri = os.getenv(
            "SPOTIFY_REDIRECT_URI",
            "http://127.0.0.1:8501"
        )
        self.auth = None

        if self.is_configured():
            self.auth = SpotifyOAuth(
                client_id=self.client_id,
                client_secret=self.client_secret,
                redirect_uri=self.redirect_uri,
                scope=self.SCOPES,
                open_browser=False,
                cache_path=None,
                show_dialog=True
            )

    def is_configured(self):
        return bool(self.client_id and self.client_secret)

    def get_authorization_url(self, state):
        if not self.auth:
            raise RuntimeError("Spotify credentials are missing.")
        return self.auth.get_authorize_url(state=state)

    def authenticate(self, code):
        if not self.auth:
            raise RuntimeError("Spotify credentials are missing.")
        return self.auth.get_access_token(
            code,
            as_dict=True,
            check_cache=False
        )

    def get_listening_data(self, token):
        if not self.auth:
            raise RuntimeError("Spotify credentials are missing.")

        if token.get("expires_at", 0) < time.time() + 60:
            token = self.auth.refresh_access_token(token["refresh_token"])

        spotify = spotipy.Spotify(auth=token["access_token"])
        current_user = spotify.current_user()
        artists = spotify.current_user_top_artists(
            limit=10,
            time_range="medium_term"
        )
        tracks = spotify.current_user_top_tracks(
            limit=20,
            time_range="medium_term"
        )
        recent = spotify.current_user_recently_played(limit=20)

        data = {
            "spotify_user_id": current_user.get("id", ""),
            "display_name": current_user.get("display_name") or current_user.get("id", "Spotify user"),
            "top_artists": [a["name"] for a in artists.get("items", [])],
            "top_tracks": [
                {"name": t["name"], "artist": t["artists"][0]["name"]}
                for t in tracks.get("items", []) if t.get("artists")
            ],
            "recent_tracks": [
                {"name": item["track"]["name"], "artist": item["track"]["artists"][0]["name"]}
                for item in recent.get("items", [])
                if item.get("track", {}).get("artists")
            ]
        }
        return data, token
