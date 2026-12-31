# SRINI'S COURT — Complete 5-Round Build

A multiplayer character-guessing game built with Python and Streamlit.

## Core rules retained

- Host selects 2–10 players and exactly that many unique characters from the ten-character list.
- Roles are shuffled and privately assigned once per round.
- The highest character starts and must find the next lower character in the selected order.
- Correct identification advances the turn to the identified player.
- Wrong identification swaps the two players' roles; the guessed player takes the next turn.
- A player can only guess among characters that have not already been passed.
- Each active turn lasts 90 seconds. At zero, the active player receives one −5 timeout deduction for that turn; guessing remains open.
- Round score is the final character value held, less timeout deductions.

## Added systems

- One room code for exactly five rounds, with cumulative totals and individual round history.
- 130 medium/difficult private puzzles: number series, arithmetic, word riddles, Tamil riddles and memory-sequence questions. No Easy puzzles.
- Puzzle timing: Medium 20 seconds; Difficult 30 seconds.
- Each active player may use one puzzle per turn, up to five puzzle uses per player per round. Puzzle questions do not repeat within a round.
- A solved puzzle limits the active player's guess to a randomly selected shortlist containing the correct target holder and rounded-up half of the players. An incorrect/expired puzzle gives no shortlist; the full eligible list becomes available.
- Only the active player sees the puzzle question. Other players see only that a private puzzle is in progress.
- A King who correctly identifies the Queen unlocks one **Swap All Cards** reward. The King can use it once at any time that round. It redistributes every other player’s role while keeping the current active player’s character card and turn unchanged.
- Public target character display, player profile photos, live notifications, automatic sound cues and chat.
- High-contrast light interface with dark, readable text. No stickers panel or prediction feature.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Free deployment

1. Upload `app.py`, `requirements.txt` and this README to your GitHub repository.
2. Deploy the repository through Streamlit Community Cloud with `app.py` as the main file.
3. All players join the same room code.

## Important technical notes

- The app uses SQLite in the app's local filesystem. Streamlit Community Cloud local storage can be reset on restart/redeploy; a fully durable shared database requires a persistent database service. UptimeRobot does not make local SQLite persistent.
- Browser audio may require one user interaction before autoplay is permitted.
- Live multiplayer behaviour still needs a real multi-device test after deployment.
- The court layout is CSS-based and mobile-friendly; it is not headset-based VR.
