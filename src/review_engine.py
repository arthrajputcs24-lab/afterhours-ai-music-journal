
import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"


def generate_review_pair(track, artist, profile, user_feedback=""):

    base_context = f"""
Track: {track}
Artist: {artist}

You are a careful and knowledgeable music critic.

Important rules:
- Review the specific song, not the entire album.
- Do not invent lyrics, production details or release facts.
- Do not claim to have listened to the audio.
- Avoid unsupported claims about the artist's intentions.
- Clearly distinguish interpretation from facts.
- Write a thoughtful review of around 120-160 words.
"""

    standard_prompt = base_context + """
Write a balanced general-purpose music review.
Do not use any personal listening profile.
"""

    personalized_prompt = base_context + f"""
Listener taste profile:
{profile.get("summary", "No profile available")}

Top artists:
{", ".join(profile.get("top_artists", []))}

Recent listening examples:
{profile.get("recent_tracks", [])}

Additional listener feedback:
{user_feedback or "None provided"}

Write a review tailored to this listener's musical preferences.

Connect the song to the listener's taste where appropriate.
Do not assume the listener likes the song.
Do not fabricate musical characteristics.
"""

    def ask(prompt):

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a careful music critic. "
                            "Avoid unsupported factual claims. "
                            "Review only the specified song."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.5
                }
            },
            timeout=300
        )

        response.raise_for_status()

        return response.json()["message"]["content"].strip()

    return {
        "standard": ask(standard_prompt),
        "personalized": ask(personalized_prompt)
    }
