# SRINI'S COURT — Final Multi-Round Build

A free-to-deploy multiplayer character-guessing game built with Python and Streamlit.

## Gameplay rules retained

- Character values: King 2,000; Queen 1,000; Minister 800; Soldier 700; Postman 600; Milkman 500; Workman 400; Servant 300; Police 100; Thief 0.
- The host selects the player count and exactly that many characters.
- Characters are shuffled and privately assigned at the start of every round.
- The highest character starts and must identify the next lower character.
- Correct identification advances the turn to the identified player.
- Incorrect identification exchanges the two players' characters; the guessed player takes the next turn.
- The final/lowest character correctly identified completes the round.
- Final score is based on the character held at the end of the round, minus 5 points for each timeout penalty. Correct guesses do not accumulate points.
- Every active player has 90 seconds. At zero, a one-time 5-point deduction is applied for that turn; guessing remains open.

## Changes in this build

- Removed stickers and all prediction features from the interface.
- Fixed the guess sequence: players holding characters already passed in the round are not offered as valid targets. For example, once Queen becomes active, the King player is no longer a selectable target.
- Added **START NEXT ROUND**. The host can start another round in the same court without asking players to leave.
- Each new round reshuffles the selected characters and resets all current-round scores and timeout deductions to zero.
- Each completed round is saved separately in **ROUND HISTORY**. Scores are never accumulated across rounds.
- Retains the colourful royal interface, player profiles, chat, reactions, live notifications, timer and sound effects.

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

## Deploy with GitHub and Streamlit Community Cloud

1. Extract the ZIP.
2. Upload `app.py`, `requirements.txt`, and `README.md` to the root of your existing GitHub repository.
3. Commit the changes.
4. In Streamlit Community Cloud, select the repository and its actual branch.
5. Set the main file path to `app.py` and deploy.

## Important notes

- This build passed Python syntax compilation and ZIP integrity checks. A full multi-device browser test still needs to be performed after deployment.
- Streamlit Community Cloud may reset local SQLite storage after restarts or redeployments. UptimeRobot cannot guarantee durable database storage.
- Browser audio may require an initial user interaction before sound effects can play.
- The court has a 3D-inspired CSS layout; it is not a headset-based VR experience.
