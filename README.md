# SRINI'S COURT — Dark Royal Final Build

A free-to-deploy Streamlit/Python multiplayer secret-character game.

## Core gameplay retained

- Character values remain King 2,000; Queen 1,000; Minister 800; Soldier 700; Postman 600; Milkman 500; Workman 400; Servant 300; Police 100; Thief 0.
- Host chooses the player count and exactly that many characters. Roles are shuffled randomly each game and remain private to each player.
- Correct identification advances the game to the identified player. It does not award immediate points.
- Incorrect identification swaps the two characters and the guessed player becomes active.
- The final/lowest character correctly identified completes the game.

## Included interaction and visual features

- Dark purple/black and royal-gold design, high-contrast labels, animated entrance/player cards, active-player glow and 3D-inspired court layout.
- 90-second timer for every active character.
- A synchronized server-time countdown is displayed to all connected players, not only the active player.
- At zero, exactly 5 points are deducted once for that turn. The active player can still guess in overtime. The timer/turn ends when a guess is submitted; timeout itself does not change roles or transfer the turn.
- Timeout and guess database writes are serialized to reduce simultaneous-device duplicate actions. Guess submissions are checked against the current active player before applying a role change.
- Correct guess flower/petal and gold celebration; incorrect guess red alert and exchange effect; low-time warning; timeout warning.
- Shared sound cues for entrance/game start, guesses, wrong guesses, timeout, messages, reactions and victory. Each connected browser attempts to play the cue locally.
- Custom nickname, avatar, colour, status and optional profile photo. Returning to the same room with the same player name reuses the player record/profile while the SQLite database remains available.
- Automatic page refresh, sticky live notifications, chat, typing indicator, message reactions, emoji arena, targeted waves, sticker wall, overall prediction and match event history.
- New live per-turn spectator predictions: every non-active player can predict whom the active player will select; predictions are revealed after the official guess and never affect game roles or points.
- Private Queen suspicion tracker for each browser session; notes are not shared and do not expose hidden roles.
- Optional Court Reflex Challenge with cosmetic-only fun badges.
- Updated Royal Guess Arena styling, animated player-card shine, dark royal panels and responsive mobile layout.
- Host can recover the same host identity by rejoining the same room with the same player name and room code, provided the room/database still exists.
- Chat/reactions/stickers are cleared at game start and chat/reactions/stickers are cleared at game completion; match event history and final scores remain.

## Install locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## GitHub / Streamlit Community Cloud

Extract this ZIP and upload `app.py`, `requirements.txt`, and `README.md` to the root of the existing GitHub repository. Commit the files. In Streamlit Community Cloud, select the repository's real branch (usually `main`) and set the main file path to `app.py`.

## Important limitations

- Browsers may block audio autoplay until the user has interacted with the page. The app cannot override browser audio permissions.
- The court is 3D-inspired CSS, not a full VR/WebXR headset experience.
- Player identity/profile restoration works for the same room and player name while the SQLite database and room records persist. Streamlit Community Cloud's local filesystem may reset on restart/redeploy; UptimeRobot does not provide durable storage.
- Reconnection is supported by rejoining with the same room code and player name. If the app's local database is lost, room/profile recovery is not possible.
- A player who is fully offline cannot see live updates or hear cues until reconnecting. Any connected client can apply the one-time timeout deduction when the shared server timer expires.
- Syntax checks do not replace real multiplayer/browser testing after deployment.

## Final scoring rule (important)

Correct guesses advance the game; they do **not** award accumulated character points. Incorrect guesses exchange the two players' characters and pass the turn to the guessed player. At game completion, each player's base final score is the point value of the character they hold after all exchanges (King 2,000; Queen 1,000; Minister 800; Soldier 700; Postman 600; Milkman 500; Workman 400; Servant 300; Police 100; Thief 0). Each timeout deducts 5 additional points from that player. The final scoreboard is hidden during play so it cannot reveal secret roles.

Timeout rules: Every active character receives 90 seconds. At zero, a single 5-point deduction is applied for that turn and the active player may still guess. A submitted guess ends that turn's timer.
