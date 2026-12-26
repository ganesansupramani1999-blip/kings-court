# SRINI'S COURT — Colourful multiplayer game

A free-to-code Streamlit/Python project that preserves the original secret-character game rules and adds a progressively expandable social/entertainment layer.

## Included in this build (working features)

- Original game engine: host creates a room, selects exactly the chosen number of unique characters, players join by code, roles are shuffled at game start, and each player sees only their own secret role.
- Original scoring and turn rules are unchanged: correct identification awards the active player the points of their current character; the identified player becomes active; a wrong guess exchanges the two characters and the guessed player becomes active; identifying the final selected character completes the game.
- Automatic refresh every 2 seconds, sticky live court alert, toast notification and collapsed match history.
- Player profile studio: public nickname, avatar, profile accent colour and status.
- Player cards with avatar, points, host/current-turn markers and approximate online presence.
- Shared emoji reaction arena, wave and group cheer.
- Sound cue (short generated fanfare tone; playback depends on browser/device audio settings).
- Shared sticker wall (temporary per room/game).
- Friendly winner predictions, hidden until the game finishes; predictions never affect scores or gameplay.
- Quick chat messages and live room chat. Chat history is deleted when the game completes and is cleared again when a new game is started.
- Shared social activity pulse, visual scoreboard and end-game celebration.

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
2. Select the branch that actually exists (normally `main`).
3. Set Main file path to `app.py`.
4. Deploy and share the app URL.

## Important hosting limitations

This build uses SQLite on the app's local filesystem. Streamlit Community Cloud can restart or recycle an app, and local SQLite data may be lost. The free hosting tier is not a guarantee of always-on availability or durable multiplayer storage. Uptime monitoring does not guarantee that the app stays awake. For reliable public multiplayer, the storage/realtime layer will eventually need a durable free-tier-compatible host or a self-hosted server. Do not use this prototype for sensitive personal information.

## Feature rollout approach

See `FEATURE_ROADMAP.md` for the complete 60-item catalogue and staged rollout. The roadmap deliberately distinguishes features that are working in this build from features planned for later releases. Some ideas (voice chat, true freehand shared canvas, advanced highlight video, persistent cross-game Hall of Fame) require additional implementation and/or hosting capabilities and are not claimed as completed here.

## Safety and privacy notes

- Secret roles are not rendered in other players' profile cards or the public activity feed.
- Predictions are entertainment only and do not change the result.
- Chat, reactions and sticker-wall entries are temporary room content; chat and the temporary social wall are cleared when the game completes.
- Public nicknames should not contain private or sensitive information.


### Phase 2 social features
The Phase 2 build includes animated floating emoji reactions, targeted player waves, per-message emoji reactions, live typing indicators, and a six-cue shared soundboard. Sound cue announcements sync through the room database; because browsers block autoplay, each player taps “PLAY LATEST CUE HERE” to hear the cue locally. These features are social-only and do not change character assignment, turns, scoring, or win conditions.
