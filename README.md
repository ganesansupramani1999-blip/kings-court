# SRINI'S COURT — Visual multiplayer game

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Upload `app.py` and `requirements.txt` to the root of your GitHub repository.
2. Select the branch that exists (normally `main`).
3. Set Main file path to `app.py`.
4. Deploy and share the app URL.

## What's included
- Royal black-and-gold interface with character icons and compact controls.
- Visual player profile cards with avatars/initials, names, score, host marker, and current-turn marker. Other players' secret roles are never shown.
- Sticky Live Court Notification at the top for correct guesses, wrong guesses/character swaps, new joins, and game start. A short toast also appears once per new event in each player's browser session.
- Current active player is highlighted on the player cards.
- Character selection tiles, secret-role card, and visual scoreboard.
- Live chat for all players in the room; chat history is deleted when the game finishes and starts empty for a new game.
- Automatic page refresh every 2 seconds.
- Match history is collapsed by default; the latest update remains visible at the top.

## Free hosting note
The code and dependencies are free. Streamlit Community Cloud is a free hosting option with resource and uptime limits. Automatic refresh does not prevent the host from sleeping or restarting. This app uses local SQLite storage, which may be lost after a host restart or redeployment. This is a free prototype, not guaranteed always-on production hosting.
