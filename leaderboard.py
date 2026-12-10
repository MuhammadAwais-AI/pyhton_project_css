import json
import os

FILE_NAME = "leaderboard.json"


def load_leaderboard():
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def save_score(name, score, accuracy):
    leaderboard = load_leaderboard()

    leaderboard.append({
        "name": name,
        "score": score,
        "accuracy": accuracy
    })

    leaderboard.sort(
        key=lambda player: (
            player["score"],
            player["accuracy"]
        ),
        reverse=True
    )

    leaderboard = leaderboard[:10]

    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(leaderboard, file, indent=4, ensure_ascii=False)


def get_top_players():
    return load_leaderboard()