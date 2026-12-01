def build_taste_profile(data):
    artists = data.get("top_artists", [])
    tracks = data.get("top_tracks", [])
    recent = data.get("recent_tracks", [])

    track_examples = [
        f'{track["name"]} by {track["artist"]}'
        for track in tracks[:8]
    ]

    summary_parts = []
    if artists:
        summary_parts.append("Your frequent artists include " + ", ".join(artists[:5]) + ".")
    if track_examples:
        summary_parts.append("Your top-track examples include " + "; ".join(track_examples[:4]) + ".")
    if not summary_parts:
        summary_parts.append("There is not enough listening data to infer a strong taste profile yet.")

    signals = []
    if artists:
        signals.append("Artist affinity from your top-artist list")
    if tracks:
        signals.append("Track affinity from your top tracks")
    if recent:
        signals.append("Recent listening context")
    if not signals:
        signals.append("Insufficient listening signals")

    return {
        "summary": " ".join(summary_parts),
        "top_artists": artists,
        "top_tracks": tracks,
        "recent_tracks": recent,
        "signals": signals,
    }
