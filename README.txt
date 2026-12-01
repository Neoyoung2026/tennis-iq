TENNIS IQ 2.2 — Player Intelligence & Tactical Lab

Purpose
A bilingual tennis knowledge platform balanced between professional match study and amateur practical improvement.

What is included on this branch
- 20 qualitative player scouting profiles: 10 ATP and 10 WTA, selected to represent contrasting playing styles.
- Player attributes: handedness, backhand type, playing-style profile, common shot patterns, strengths, contextual pressure points and qualitative surface fit.
- Eight bilingual tactical lessons with schematic court-route diagrams, objective, use cues, execution steps, counters, common errors and amateur drills.
- Daily tennis headlines with original English title, best-effort Chinese headline translation, source, category, timestamp and original link.
- News status metadata distinguishes complete, partial, failed and not-yet-refreshed states.
- Practice completion stored in the visitor's browser only.

Free publishing architecture
- GitHub Pages hosts the static site.
- GitHub Actions runs the refresh workflow daily at 00:00 UTC (08:00 China / 09:00 Japan).
- Generated news is published as a Pages artifact. The workflow does not push generated news back to main, avoiding the previous non-fast-forward conflict.
- No paid API key is required for the baseline workflow.

News source and translation limitations
- Headlines are discovered using Google News RSS queries scoped to ATP, WTA and the four Grand Slam domains. This is an index, not an official real-time scoring API.
- English titles and original links are always retained.
- Chinese headline translation uses a best-effort public translation endpoint. It is unofficial and may be rate-limited; failed translations remain marked pending.
- If all news feeds fail or no fresh items are found, the previous news file is preserved and the workflow raises a warning rather than publishing an empty replacement.
- Partial feed failures are reported in news_status.json.

Player and tactical content limitations
- Player profiles are editorial qualitative scouting notes, not live rankings or verified current-season statistical evaluations.
- Surface fit and pressure points are qualitative and should be refreshed against current match data before making match-specific claims.
- Tactical diagrams are schematic learning aids, not tracking visualizations of an actual match.
- Tactical descriptions are general coaching concepts; individual execution should be adapted to skill level and context.

Local preview
Run a local static server in this folder, for example: python3 -m http.server 8000
Then open http://localhost:8000. The browser fetches JSON data files, so file:// preview may not work.

Privacy
Practice checklists are stored in localStorage in the visitor's browser and are not synced across devices or uploaded to GitHub.
