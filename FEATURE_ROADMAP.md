# SRINI'S COURT — 60-feature roadmap

The original character, shuffle, guess, exchange and scoring rules are fixed. Features below are presentation/social features only unless explicitly labelled otherwise. A feature is not called implemented until it is present and tested in the app.

Legend:
- **Working in this build** — available in the current ZIP.
- **Next phases** — planned additions, not yet implemented.
- **Needs infrastructure / browser support** — requires a later technical decision or additional hosting capability.

## Phase 1 — Social foundation (working in this build)

1. Sticky live game notifications and toast alerts.
2. Visual player cards with avatars, score and active-turn highlight.
3. Public profile studio: nickname, avatar, colour and status.
4. Online/idle indicator based on recent app activity.
5. Shared emoji reaction arena.
6. Room-wide wave and group cheer reactions.
7. Sound cue with generated fanfare tone.
8. Shared sticker wall.
9. Friendly winner predictions, hidden until game completion.
10. Quick chat messages.
11. Live court activity pulse.
12. Visual scoreboard and end-game celebration.

## Phase 2 — More live social interactions

13. Direct message reactions (react to a specific chat bubble).
14. Floating emoji animations visible to all players.
15. Targeted wave on a selected player profile.
16. Animated typing indicator.
17. One-tap quick message presets with configurable packs.
18. Profile peek panel with public stats and badges.
19. Player mood/expression selector.
20. Player status chips and AFK controls.
21. Shared soundboard with several sound choices.
22. Room-wide celebration trigger with cooldown.
23. Reaction combo animations.
24. Chat spotlight for highly reacted messages.

## Phase 3 — Royal arena visuals

25. Animated player entrance when someone joins.
26. Interactive royal lobby / virtual court scene.
27. Active-player spotlight and dramatic zoom.
28. Drum-roll suspense presentation before the guess result.
29. Breaking-news event banner.
30. Score burst animation when points are awarded.
31. Crown animation for the current highest scorer.
32. Character journey tracker showing public game progress without exposing secret roles.
33. Character-exchange animation trail.
34. Room background themes and dynamic ambient effects.
35. Avatar dance and short celebration animations.
36. Interactive decorative room objects.

## Phase 4 — Audience and spectator engagement

37. Spectator-focused compact view for players waiting for their turn.
38. Room audience poll (separate from the actual game decision).
39. Live reaction counter.
40. Room activity meter.
41. Group cheer animation.
42. Shared doodle board / freehand canvas.
43. Temporary graffiti and sticker wall upgrades.
44. Court DJ / soundboard control panel.
45. Meme-style event cards for dramatic moments.
46. Fake-news / court-reporter headline creator.

## Phase 5 — Player identity and collection

47. More avatar parts and cosmetic combinations.
48. Custom nameplates and profile frames.
49. Decorative achievement badge collection.
50. Player identity card with public game stats.
51. Friendship and head-to-head rivalry statistics.
52. Personal progress graph across completed games.
53. Personal match diary and saved favourite moments.
54. Profile sharing card.

## Phase 6 — End-game and long-term entertainment

55. Cinematic winner reveal with configurable celebration.
56. End-game match report with guesses, exchanges and scores.
57. Best-moments visual replay timeline.
58. Shareable winner/group poster.
59. Court Newspaper generated from verified game events.
60. Persistent Royal Museum / Hall of Fame for previous winners.

## Later technical requirements

- Reliable shared real-time state for reactions, presence, chat and interactive room objects.
- Durable storage for long-term profiles, match history and Hall of Fame.
- Browser-safe audio and animation controls, including reduced-motion and mute settings.
- Voice reactions, true live voice, and generated highlight videos need separate capability and privacy decisions; they are not part of the current build.
- Free hosting plans have limits. A durable multiplayer experience may require a self-hosted server or a suitable free-tier backend, and free tiers can change.


## Phase 2 – implemented in this build
- Floating emoji reaction arena with animated emoji pop effects and live attribution.
- Targeted one-to-one waves to a selected court member (social-only; no role/score effects).
- Per-message chat reactions (😂 ❤️ 👏 😱 🔥 💀) with grouped counts; duplicate same-player/same-emoji reactions are prevented.
- Live typing indicators using short-lived database heartbeats; stale indicators expire automatically.
- Shared six-cue soundboard: royal fanfare, suspense drums, correct guess, character exchange, victory cheer, and court bell. Cue announcements are shared; each participant plays the latest cue locally to avoid browser autoplay restrictions.
- Phase 2 temporary activity is cleared when a new game starts; chat and chat reactions are cleared at game completion.

## Important sound and hosting note
Browsers generally block autoplay. The app broadcasts sound cue events to all players, but each player must tap “PLAY LATEST CUE HERE” to hear the generated tone on their own device. This avoids falsely promising automatic audio playback. Streamlit Community Cloud may restart or sleep; local SQLite data persistence is not guaranteed.
