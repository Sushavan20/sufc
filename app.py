import csv
from datetime import date, datetime
from pathlib import Path

import yaml
from flask import Flask, abort, redirect, render_template, url_for


BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, static_folder="assets", static_url_path="/assets")


def load_site_config():
    with (BASE_DIR / "config.yml").open(encoding="utf-8") as config_file:
        return yaml.safe_load(config_file)


def load_player_roster(csv_path):
    required_columns = {
        "position",
        "name",
        "number",
        "dob",
        "nationality",
        "place_of_birth",
    }
    required_values = required_columns - {"place_of_birth"}
    today = date.today()

    with csv_path.open(encoding="utf-8-sig", newline="") as roster_file:
        reader = csv.DictReader(roster_file)
        missing_fields = required_columns - {"opponent_logo"} - set(reader.fieldnames or [])
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"{csv_path} is missing required columns: {missing}")

        roster = []
        for line_number, row in enumerate(reader, start=2):
            player = {field: (row[field] or "").strip() for field in required_columns}
            player["photo"] = (row.get("photo") or "").strip()
            try:
                player_dob = date.fromisoformat(player["dob"])
            except ValueError as error:
                raise ValueError(
                    f"{csv_path} has an invalid DOB on line {line_number}: "
                    f"{player['dob']!r}; use YYYY-MM-DD"
                ) from error

            if player_dob > today:
                raise ValueError(
                    f"{csv_path} has a future DOB on line {line_number}: "
                    f"{player['dob']!r}"
                )
            if any(not player[field] for field in required_values):
                raise ValueError(
                    f"{csv_path} has an empty required value on line {line_number}"
                )
            try:
                int(player["number"])
            except ValueError as error:
                raise ValueError(
                    f"{csv_path} has a non-numeric squad number on line {line_number}: "
                    f"{player['number']!r}"
                ) from error

            player["dob"] = player_dob
            player["age"] = today.year - player_dob.year - (
                (today.month, today.day) < (player_dob.month, player_dob.day)
            )
            roster.append(player)

    roster.sort(key=lambda player: int(player["number"]))
    return roster


def parse_result_score(result):
    if not result:
        return None
    try:
        values = result.replace("–", "-").split("-", 1)
        if len(values) != 2:
            return None
        return tuple(int(value.strip()) for value in values)
    except (TypeError, ValueError):
        return None


def classify_result(result):
    score = parse_result_score(result)
    if score is None:
        return ""
    swades_goals, opponent_goals = score
    if swades_goals > opponent_goals:
        return "win"
    if swades_goals < opponent_goals:
        return "loss"
    return "draw"


def build_competition_summaries(matches):
    summaries = {}
    scorer_totals = {}

    for match in matches:
        competition = match["competition"]
        if competition not in summaries:
            summaries[competition] = {
                "played": 0,
                "won": 0,
                "drawn": 0,
                "lost": 0,
                "goals_for": 0,
                "goals_against": 0,
            }
            scorer_totals[competition] = {}

        score = parse_result_score(match["result"])
        if score is None:
            continue

        goals_for, goals_against = score
        summary = summaries[competition]
        summary["played"] += 1
        summary["goals_for"] += goals_for
        summary["goals_against"] += goals_against

        result_status = classify_result(match["result"])
        if result_status == "win":
            summary["won"] += 1
        elif result_status == "draw":
            summary["drawn"] += 1
        elif result_status == "loss":
            summary["lost"] += 1

        for scorer in match["scorers"]:
            name = scorer["name"]
            scorer_totals[competition][name] = (
                scorer_totals[competition].get(name, 0) + 1
            )

    for competition, summary in summaries.items():
        summary["top_scorers"] = [
            {"name": name, "goals": goals}
            for name, goals in sorted(
                scorer_totals[competition].items(),
                key=lambda item: (-item[1], item[0].casefold()),
            )[:3]
        ]

    return summaries


def load_schedule(csv_path):
    required_columns = {
        "date",
        "time",
        "opponent",
        "home_away",
        "venue",
        "competition",
        "result",
        "scorers",
        "opponent_logo",
    }

    with csv_path.open(encoding="utf-8-sig", newline="") as schedule_file:
        reader = csv.DictReader(schedule_file)
        missing_fields = required_columns - set(reader.fieldnames or [])
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"{csv_path} is missing required columns: {missing}")

        matches = []
        for line_number, row in enumerate(reader, start=2):
            match = {
                field: (row[field] or "").strip()
                for field in required_columns - {"opponent_logo"}
            }
            match["opponent_logo"] = (row.get("opponent_logo") or "").strip()
            match["result_status"] = classify_result(match["result"])
            if not match["date"] or not match["opponent"]:
                raise ValueError(
                    f"{csv_path} has an empty date or opponent on line {line_number}"
                )
            try:
                match_date = date.fromisoformat(match["date"])
            except ValueError as error:
                raise ValueError(
                    f"{csv_path} has an invalid date on line {line_number}: "
                    f"{match['date']!r}; use YYYY-MM-DD"
                ) from error

            if match["time"]:
                try:
                    datetime.strptime(match["time"], "%H:%M")
                except ValueError as error:
                    raise ValueError(
                        f"{csv_path} has an invalid kickoff time on line {line_number}: "
                        f"{match['time']!r}; use HH:MM"
                    ) from error

            scorers = []
            if match["scorers"]:
                for entry in match["scorers"].split(";"):
                    name, separator, minute = entry.rpartition("|")
                    if not separator or not name.strip() or not minute.strip():
                        raise ValueError(
                            f"{csv_path} has an invalid scorer on line {line_number}: "
                            f"{entry!r}; use Name|minute"
                        )
                    scorers.append(
                        {"name": name.strip(), "minute": minute.strip()}
                    )

            match["date"] = match_date
            match["scorers"] = scorers
            matches.append(match)

    matches.sort(key=lambda match: (match["date"], match["time"] or "99:99"))
    return matches


@app.get("/")
def home():
    site_config = load_site_config()
    return render_template("index.html", site=site_config)


@app.get("/teams")
def teams_page():
    site_config = load_site_config()
    return render_template("teams.html", site=site_config)


@app.get("/teams/<team_id>")
def team_page(team_id):
    site_config = load_site_config()
    team = next(
        (item for item in site_config.get("teams", []) if item["id"] == team_id),
        None,
    )
    if team is None:
        abort(404)
    return render_template("team.html", site=site_config, team=team)


@app.get("/teams/<team_id>/<season_id>")
def team_season_page(team_id, season_id):
    site_config = load_site_config()
    team = next(
        (item for item in site_config.get("teams", []) if item["id"] == team_id),
        None,
    )
    if team is None:
        abort(404)
    season = next(
        (item for item in team.get("seasons", []) if item["id"] == season_id),
        None,
    )
    if season is None:
        abort(404)
    season["schedule"]["matches"] = load_schedule(
        BASE_DIR / season["schedule"]["csv"]
    )
    season["schedule"]["summaries"] = build_competition_summaries(
        season["schedule"]["matches"]
    )
    season["players"]["roster"] = load_player_roster(
        BASE_DIR / season["players"]["csv"]
    )
    return render_template(
        "season.html",
        site=site_config,
        team=team,
        season=season,
    )


@app.get("/season/<season_id>")
def legacy_season_page(season_id):
    return redirect(
        url_for("team_season_page", team_id="men", season_id=season_id),
        code=301,
    )


if __name__ == "__main__":
    app.run(debug=True)
