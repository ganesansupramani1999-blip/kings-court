# SRINI'S COURT — Streamlit multiplayer game

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Upload `app.py` and `requirements.txt` to the root of your GitHub repository.
2. Select the branch that actually exists (normally `main`).
3. Set Main file path to `app.py`.
4. Deploy and share the app URL with players.

## Included in this version
- SRINI'S COURT branding with a royal black-and-gold interface.
- Automatic refresh every 2 seconds so players see joins, turns, score changes and swaps without manually refreshing.
- Public Court Chronicle logs joins, game start, correct guesses, points awarded and player-to-player character exchanges (e.g. “Kavin and Bala exchanged characters”).
- Secret character identities are not revealed in the public chronicle.
- Existing character selection, role assignment, guessing, score and game-ending rules are retained.

## Free hosting note
The code and dependencies are free. Streamlit Community Cloud is a free hosting option with resource and uptime limits. Automatic refresh checks for changes; it does not prevent the host from sleeping or restarting. This app uses local SQLite storage, which may be lost after a host restart or redeployment. This is a free prototype, not guaranteed always-on production hosting.


### Live Court Chat
- All players in a room can chat in the lobby and during the game.
- The chat refreshes with the game screen.
- Chat history is deleted when the game is completed, and a new game starts with an empty chat.
- On Streamlit Community Cloud, SQLite data is temporary and may be lost if the app restarts or redeploys.
