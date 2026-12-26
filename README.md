# SRINI'S COURT — Visual Upgrade

A free-to-code Streamlit/Python multiplayer secret-character game. The original character values, random role shuffle, correct-guess scoring, wrong-guess character exchange, and turn hand-off are preserved.

## Visual and interaction upgrades in this build

- Brighter cream, gold and warm royal palette with responsive player cards and animated active-player highlighting.
- Perspective court-stage arrangement for all players (a 3D-inspired visual court; not a headset-based VR application).
- Direct player selection for guessing; no extra “show players” step.
- Turn clock: 60 seconds when the active character is King or Queen; 20 seconds for every other character. A submitted guess immediately moves the turn and starts the next clock.
- Profile studio supports nickname, avatar, colour, status and an optional uploaded profile photo. The profile is stored with the room's player identity and is reused when the same player name rejoins that room.
- Automatic event cue generation for game start, correct guess, wrong guess and victory. Each connected app detects the shared event and attempts local playback; browser autoplay restrictions may prevent sound until the user has interacted with the page.
- Live refresh every second, sticky event banner, animated player cards, reaction arena, targeted waves, chat reactions, typing indicator, sticker wall, chat, scoreboard and winner celebration.
- Chat and temporary room interactions are cleared at game completion and at the start of a new game.

## Timer behaviour

The timer is a visible decision clock. When it reaches zero, the app displays a time-up notice but does not invent a penalty, transfer a turn, or change a character. That avoids silently changing the game's established turn rules. A submitted guess immediately changes the active player and starts a fresh timer.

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

1. Extract this ZIP.
2. Upload `app.py`, `requirements.txt`, and `README.md` to the root of the existing GitHub repository (replace the old versions).
3. Commit the changes.
4. In Streamlit Community Cloud, select the repository's actual branch (usually `main`) and set Main file path to `app.py`.
5. Deploy. The existing Streamlit app URL normally remains the same when redeploying the same app.

## Hosting limitations

This build uses SQLite on the app's local filesystem. Streamlit Community Cloud can restart or recycle an app, and local SQLite data may be lost. A free uptime monitor does not guarantee always-on hosting or durable storage. For reliable public multiplayer with persistent data, a durable database/realtime service or a self-hosted server is needed.

## Browser sound limitation

The app sends game-event cues automatically to every connected session and attempts to synthesize the sound locally. Modern browsers restrict autoplay audio. Therefore, sound can play automatically after the player has interacted with the page, but no Streamlit-only implementation can guarantee forced audio playback on every device/browser without user permission. There are no separate soundboard controls in this build.

## Important scope note

The court stage is a 3D-inspired perspective layout, not full WebXR/VR headset support. The app remains a responsive web game. This package implements the visual/timer/profile/audio changes listed above; it does not claim that every item in the earlier 60-feature wish list is implemented.
