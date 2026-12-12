import csv
from datetime import date
from pathlib import Path

import yaml
from flask import Flask, abort, redirect, render_template, request, send_from_directory, url_for


ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.yml"


def load_config():
    with CONFIG_PATH.open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    if not isinstance(config, dict):
        raise ValueError(f"{CONFIG_PATH} must contain a YAML mapping.")

    required_sections = {
        "content",
        "data",
        "navigation",
        "pages",
        "seasons",
        "shop",
        "site",
        "teams",
    }
    missing_sections = required_sections.difference(config)
    if missing_sections:
        raise ValueError(
            f"{CONFIG_PATH} is missing sections: {', '.join(sorted(missing_sections))}"
        )
    return config


CONFIG = load_config()
SITE = CONFIG["site"]

app = Flask(__name__)


def read_csv_rows(filename, required_fields, team_key=None, season=None):
    csv_path = Path(filename)
    if not csv_path.is_absolute():
        csv_path = ROOT / csv_path
    if not csv_path.exists():
        return []

    with csv_path.open(encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} must include a CSV header row.")
        optional_path_fields = {"team", "season"}
        missing_fields = set(required_fields).difference(reader.fieldnames)
        missing_fields.difference_update(
            optional_path_fields if team_key is not None or season is not None else set()
        )
        if missing_fields:
            raise ValueError(
                f"{csv_path} is missing columns: {', '.join(sorted(missing_fields))}"
            )

        rows = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(
                    f"{csv_path}:{line_number} has more values than the header."
                )
            clean_row = {
                key: (value or "").strip()
                for key, value in row.items()
                if key is not None
            }
            if team_key is not None:
                clean_row.setdefault("team", team_key)
                clean_row["team"] = clean_row["team"] or team_key
            if season is not None:
                clean_row.setdefault("season", season)
                clean_row["season"] = clean_row["season"] or season
            if any(clean_row.values()):
                rows.append(clean_row)
        return rows


def nested_csv_path(team_key, season, csv_name):
    return ROOT / "data" / team_key / season / csv_name


def load_team_season_rows(team_key, season, csv_name, required_fields):
    nested_path = nested_csv_path(team_key, season, csv_name)
    if nested_path.exists():
        return read_csv_rows(
            nested_path,
            required_fields,
            team_key=team_key,
            season=season,
        )

    flat_filename = CONFIG["data"].get(
        "squads_csv" if csv_name == "squads.csv" else "results_csv"
    )
    if not flat_filename:
        return []
    return [
        row
        for row in read_csv_rows(flat_filename, required_fields)
        if row["team"] == team_key
        and row["season"] == season
    ]


def load_all_rows(csv_name, required_fields):
    rows = []
    for team_key in CONFIG["teams"]:
        for season in CONFIG["seasons"]:
            nested_path = nested_csv_path(team_key, season, csv_name)
            if nested_path.exists():
                rows.extend(
                    read_csv_rows(
                        nested_path,
                        required_fields,
                        team_key=team_key,
                        season=season,
                    )
                )

    flat_filename = CONFIG["data"].get(
        "squads_csv" if csv_name == "squads.csv" else "results_csv"
    )
    if rows:
        return rows
    if flat_filename:
        return read_csv_rows(flat_filename, required_fields)
    return rows


def season_page(team_key):
    teams = CONFIG["teams"]
    if team_key not in teams:
        abort(404)

    team = teams[team_key]
    seasons = CONFIG["seasons"]
    selected_season = request.args.get("season", seasons[0])
    if selected_season not in seasons:
        selected_season = seasons[0]

    selected_view = request.args.get("view", "results")
    if selected_view not in {"results", "squad", "jerseys"}:
        selected_view = "results"

    squads = load_team_season_rows(
        team_key,
        selected_season,
        "squads.csv",
        (
            "team",
            "season",
            "name",
            "position",
            "number",
            "dob",
            "nationality",
            "place_of_birth",
            "photo",
        ),
    )
    results = load_team_season_rows(
        team_key,
        selected_season,
        "results.csv",
        (
            "team",
            "season",
            "date",
            "competition",
            "home_team",
            "away_team",
            "home_score",
            "away_score",
            "time",
            "opponent",
            "home_away",
            "venue",
            "result",
            "scorers",
            "opponent_logo",
        ),
    )
    club_names = {
        "academy": "Swades Academy",
        "mens": "Swades United",
        "womens": "Swades United Women",
    }
    club_name = club_names[team_key]
    stats = {"played": 0, "won": 0, "drawn": 0, "lost": 0, "goals_for": 0, "goals_against": 0}
    today = date.today()
    for player in squads:
        if player["dob"]:
            birth_date = date.fromisoformat(player["dob"])
            player["age"] = today.year - birth_date.year - (
                (today.month, today.day) < (birth_date.month, birth_date.day)
            )
            player["display_dob"] = birth_date.strftime("%d %b %Y").upper()
        else:
            player["age"] = "Not listed"
            player["display_dob"] = "Not listed"

    for result in results:
        result["display_date"] = date.fromisoformat(result["date"]).strftime(
            "%d %b %Y"
        ).lstrip("0")
        result["opponent_initials"] = "".join(
            word[0] for word in result["opponent"].split()[:2]
        ).upper()
        if result["home_score"] == "" or result["away_score"] == "":
            result["outcome"] = "upcoming"
            continue

        home_score = int(result["home_score"])
        away_score = int(result["away_score"])
        is_home = result["home_team"] == club_name
        goals_for, goals_against = (
            (home_score, away_score) if is_home else (away_score, home_score)
        )
        result["outcome"] = (
            "won" if goals_for > goals_against
            else "lost" if goals_for < goals_against
            else "drawn"
        )
        stats["played"] += 1
        stats[result["outcome"]] += 1
        stats["goals_for"] += goals_for
        stats["goals_against"] += goals_against

    return render_template(
        "season.html",
        page=team,
        team_key=team_key,
        seasons=seasons,
        selected_season=selected_season,
        selected_view=selected_view,
        stats=stats,
        positions=sorted({player["position"] for player in squads}),
        opponents=sorted({row["opponent"] for row in results}),
        scorers=sorted({
            scorer.strip()
            for row in results
            for scorer in row["scorers"].split(";")
            if scorer.strip() and scorer.strip() != "—"
        }),
        squad=[
            row
            for row in squads
            if row["team"] == team_key and row["season"] == selected_season
        ],
        results=[
            row
            for row in results
            if row["team"] == team_key and row["season"] == selected_season
        ],
        jerseys=team.get("jerseys", {}).get(selected_season, {}),
    )


@app.context_processor
def inject_config():
    return {
        "site": SITE,
        "navigation": CONFIG["navigation"],
        "content": CONFIG["content"],
        "season_ui": CONFIG["season_ui"],
        "shop_config": CONFIG["shop"],
        "teams": CONFIG["teams"],
    }


@app.get("/")
def home():
    results = load_all_rows(
        "results.csv",
        (
            "team",
            "season",
            "date",
            "competition",
            "home_team",
            "away_team",
            "home_score",
            "away_score",
        ),
    )
    played = [
        row for row in results if row["home_score"] != "" and row["away_score"] != ""
    ]
    upcoming = [
        row for row in results if row["date"] >= date.today().isoformat()
        and (row["home_score"] == "" or row["away_score"] == "")
    ]
    return render_template(
        "index.html",
        latest_result=max(played, key=lambda row: row["date"], default=None),
        next_fixture=min(upcoming, key=lambda row: row["date"], default=None),
    )


@app.get("/news")
def news():
    return render_template("section.html", page=CONFIG["pages"]["news"])


@app.get("/club")
def club():
    return render_template("section.html", page=CONFIG["pages"]["club"])


@app.get("/team")
def team():
    return redirect(url_for("mens_team"), code=302)


@app.get("/academy")
def academy():
    return season_page("academy")


@app.get("/team/mens")
def mens_team():
    return season_page("mens")


@app.get("/team/womens")
def womens_team():
    return season_page("womens")


@app.get("/fixtures")
def fixtures():
    results = load_all_rows(
        "results.csv",
        (
            "team",
            "season",
            "date",
            "competition",
            "home_team",
            "away_team",
            "home_score",
            "away_score",
        ),
    )
    return render_template(
        "section.html",
        page=CONFIG["pages"]["fixtures"],
        results=sorted(results, key=lambda row: row["date"], reverse=True),
    )


@app.get("/shop")
def shop():
    return render_template(
        "shop.html",
        products=CONFIG["shop"]["products"],
        shop_config=CONFIG["shop"],
    )


@app.get("/logo.png")
def club_logo():
    return send_from_directory(ROOT, SITE["logo_file"])


if __name__ == "__main__":
    app.run(debug=True)
