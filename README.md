# Spotify AI Review System

An MVP that compares a general AI music review with a taste-profile-guided review.

## Features in this starter version
- Demo listening profile (works without Spotify credentials)
- Spotify OAuth integration for top artists, top tracks and recently played tracks
- Lightweight taste-profile construction
- Standard vs personalized LLM review generation
- Simple user evaluation sliders

## 1. Requirements
- Python 3.10+
- Spotify Developer account and an app (for live Spotify data)
- OpenAI API key (for AI review generation)

## 2. Setup (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and add your API credentials.

## 3. Spotify setup
In the Spotify Developer Dashboard:
1. Create an application.
2. Copy its Client ID and Client Secret into `.env`.
3. Add `http://127.0.0.1:8501` as a Redirect URI in the app settings.
4. Keep the required scopes in the code: `user-top-read user-read-recently-played`.

Spotify developer-mode access and API availability can depend on your developer account and app settings.

## 4. Run

```powershell
streamlit run app.py
```

The app opens in your browser. Leave **Use demo data** on to test the interface without Spotify authentication. Turn it off after adding Spotify credentials.

## 5. Current limitations
- The taste profile is deliberately simple and transparent; it is not yet a trained recommendation model.
- Spotify listening history is not the same as explicit song ratings.
- Reviews are generated from track/artist names and profile context; the model does not listen to the audio.
- Evaluation is currently session-only. Persistent CSV/database logging is a next milestone.
- Do not commit `.env`, API keys, or `.spotify_cache` to GitHub.

## Next milestones
1. Persist evaluations to CSV/SQLite.
2. Improve the taste profile with genre, recency and repeated-listening signals where available.
3. Add a review-quality evaluation rubric: relevance, personalization, consistency and factual grounding.
4. Add a polished dashboard and project documentation.
