# Swades United Football Club

A Flask-powered club website. Edit `config.yml` to update the club details, page copy, navigation, values, calls to action, brand colors, footer partners, and team seasons. Teams are listed under `teams`, with each team's seasons nested below it. Browse teams at `/teams`, seasons at `/teams/<team-id>`, and season details at `/teams/<team-id>/<season-id>`.

Keep each season's data together by team:

```text
data/teams/<team-id>/<season-id>/roster.csv
data/teams/<team-id>/<season-id>/schedule.csv
```

Season CSV paths in `config.yml` are relative to the project root; jersey image paths are relative to `assets/`. The same club kit set is shared across every team in the 2025/26 and 2026/27 seasons from `assets/shared/jerseys/2025-26-2026-27/`. For example, the men's 2026/27 roster is `data/teams/men/2026-27/roster.csv`.

Add one roster CSV per season with these columns: `position,name,number,dob,nationality,place_of_birth,photo`. Enter dates of birth as `YYYY-MM-DD`; the Players section calculates each player's current age in years. Leave `place_of_birth` blank if it is not known; that detail will be omitted from the profile. The optional `photo` value can be an image URL or a path relative to `assets/`; when present, it replaces the number tile and is displayed in a consistent 15:16 aspect ratio.

Add one schedule CSV per season with these columns: `date,time,opponent,home_away,venue,competition,result,scorers,opponent_logo`. Use `YYYY-MM-DD` dates and 24-hour `HH:MM` kickoff times in IST. Leave result and scorers blank for upcoming matches. Put each goal in the `scorers` cell as `Player Name|minute`, separating multiple goals with semicolons, for example `Player One|12;Player Two|45+2`. Fixtures are grouped by competition on the season page.


## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py app.py
```

Open <http://127.0.0.1:5000> in your browser. The club crest and Quirk font are served locally from `assets/logo.png` and `assets/fonts/quirk.otf`.

The app reads `config.yml` on each page request, so configuration changes appear without restarting Flask.
