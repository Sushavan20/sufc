# Swades United Football Club

A Flask-powered club website. Edit `config.yml` to update the club details, page copy, navigation, values, calls to action, brand colors, footer partners, and season content. Season jerseys are configured under `seasons`; place jersey images in `assets/` and use paths relative to that folder. Partner `logo` values also use paths relative to `assets/`; leave them empty to show text wordmarks.

Each season's `players.csv` setting points to its roster CSV file, with paths relative to the project root. Add one CSV per season with these columns: `position,name,number,dob,nationality,place_of_birth,photo`. Enter dates of birth as `YYYY-MM-DD`; the Players section calculates each player's current age in years. Leave `place_of_birth` blank if it is not known; that detail will be omitted from the profile. The optional `photo` value can be an image URL or a path relative to `assets/`; when present, it replaces the number tile and is displayed in a consistent 15:16 aspect ratio. For example, the 2026/27 roster is `data/players/2026-27-roster.csv`.

Each season's `players.csv` and `schedule.csv` settings point to CSV files with paths relative to the project root. Add one schedule CSV per season with these columns: `date,time,opponent,home_away,venue,competition,result,scorers`. Use `YYYY-MM-DD` dates and 24-hour `HH:MM` kickoff times in IST. Leave result and scorers blank for upcoming matches. Put each goal in the `scorers` cell as `Player Name|minute`, separating multiple goals with semicolons, for example `Player One|12;Player Two|45+2`. Fixtures are grouped by competition on the season page. For example, the 2026/27 schedule is `data/schedule/2026-27.csv`.

The site includes subtle entrance, scroll-reveal, and hover animations. Visitors with reduced motion enabled receive a static presentation.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py app.py
```

Open <http://127.0.0.1:5000> in your browser. The club crest is served from `assets/logo.png`.

The app reads `config.yml` on each page request, so configuration changes appear without restarting Flask....
