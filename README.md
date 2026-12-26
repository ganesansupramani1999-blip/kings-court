# SRINI'S COURT — Dark Royal Interactive Build

A free-to-deploy Streamlit/Python multiplayer secret-character game. The established character values, random role shuffle, correct-guess scoring, wrong-guess character exchange and turn hand-off are retained.

## Included in this build

- Dark royal purple/black interface with high-contrast gold text, clear labels, compact icons and responsive player cards.
- Animated entrance cards, active-turn glow, sticky live event banner, suspense timer, floating reactions and animated court effects.
- Correct guess: gold celebration with falling flower/petal effects. Incorrect guess: red alert and character-exchange warning. Low time: red flashing timer; timeout: red notification and warning sound.
- 60 seconds for King/Queen and 20 seconds for every other character. When the clock expires, the active player loses 5 points once for that turn. The player may still guess in overtime; submitting a guess immediately ends that turn and starts the next player's timer. Timeout does not change roles or transfer the turn.
- Shared event sound cues for game start, correct/incorrect guesses, victory, timeout, chat messages, reactions and stickers. Every connected session attempts to play the matching cue locally; no separate soundboard or manual play buttons.
- Profile nickname, avatar, accent, status and optional photo. Profile is retained against the player's room identity, so rejoining the same room using the same player name restores the profile.
- Live player court, chat, message reactions, typing presence, sticker wall, scoreboard and winner celebration.

## Timeout rule

The 5-point deduction is applied once per turn when the initial timer expires. The active player remains allowed to make a guess; the timer is shown as overtime. No role swap or turn hand-off occurs merely because the timer reaches zero.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy

Extract the ZIP and upload `app.py`, `requirements.txt`, and `README.md` to the root of the existing GitHub repository. Commit, then check Streamlit Community Cloud uses the actual repository branch (usually `main`) and main file path `app.py`.

## Important limitations

- Sounds are generated locally from shared event records. Modern browsers may block autoplay until a user has interacted with the page; the app cannot override browser permission settings.
- The court is a perspective/3D-inspired web layout, not a full VR/WebXR headset application.
- Profiles persist while the same SQLite database and room/player records remain available. Streamlit Community Cloud local files can be lost after restarts/redeployments; UptimeRobot does not guarantee durable storage.
