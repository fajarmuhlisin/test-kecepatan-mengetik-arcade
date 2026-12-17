import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from app import (
    app,
    challenge_words,
    connect_database,
    execute_query,
    initialize_database,
    today_utc,
)


class DailyChallengeTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.original_database_url = app.config.get("DATABASE_URL")
        app.config["DATABASE_URL"] = None
        app.config["DATABASE"] = str(
            Path(self.temporary_directory.name) / "scores.sqlite3"
        )
        app.config["TESTING"] = True
        initialize_database()
        self.client = app.test_client()
        self.player_id = str(uuid.uuid4())

    def tearDown(self):
        app.config["DATABASE_URL"] = self.original_database_url
        self.temporary_directory.cleanup()

    def post_score(self, player_id, name, duration_ms, errors=0):
        return self.client.post(
            "/api/daily/scores",
            json={
                "player_id": player_id,
                "name": name,
                "challenge_date": today_utc(),
                "duration_ms": duration_ms,
                "errors": errors,
            },
        )

    def test_serves_game_and_click_animation(self):
        page = self.client.get("/")
        script = self.client.get("/klik-animasi.js")

        self.assertEqual(page.status_code, 200)
        self.assertIn(b"data-g=\"daily\"", page.data)
        self.assertEqual(script.status_code, 200)
        page.close()
        script.close()

    def test_health_check_confirms_database_is_available(self):
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "ok"})

    def test_render_postgres_url_and_query_parameters_are_supported(self):
        app.config["DATABASE_URL"] = "postgres://user:password@db.example/typing"
        with patch("psycopg.connect") as connect:
            connect_database()

        self.assertEqual(
            connect.call_args.args[0],
            "postgresql://user:password@db.example/typing",
        )
        self.assertEqual(connect.call_args.kwargs["connect_timeout"], 10)

        connection = connect.return_value
        execute_query(connection, "SELECT ? AS value", (42,))
        connection.execute.assert_called_with("SELECT %s AS value", (42,))

    def test_daily_challenge_is_stable_and_returns_25_words(self):
        first = self.client.get("/api/daily?player_id=" + self.player_id)
        second = self.client.get("/api/daily?player_id=" + self.player_id)

        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json["words"], second.json["words"])
        self.assertEqual(first.json["words"], challenge_words(today_utc()))
        self.assertEqual(len(first.json["words"]), 25)

    def test_leaderboard_keeps_each_players_best_time_and_history(self):
        other_player = str(uuid.uuid4())
        self.assertEqual(self.post_score(self.player_id, "KetikA", 50000).status_code, 201)
        self.assertEqual(self.post_score(self.player_id, "KetikA", 42000, 1).status_code, 201)
        self.assertEqual(self.post_score(other_player, "KetikB", 46000).status_code, 201)

        response = self.client.get("/api/daily?player_id=" + self.player_id)

        self.assertEqual(response.status_code, 200)
        self.assertEqual([row["name"] for row in response.json["leaderboard"]], ["KetikA", "KetikB"])
        self.assertEqual(response.json["leaderboard"][0]["duration_ms"], 42000)
        self.assertEqual(len(response.json["history"]), 2)

    def test_rejects_invalid_and_expired_scores(self):
        invalid_time = self.post_score(self.player_id, "KetikA", -1)
        self.assertEqual(invalid_time.status_code, 400)

        expired = self.client.post(
            "/api/daily/scores",
            json={
                "player_id": self.player_id,
                "name": "KetikA",
                "challenge_date": "2000-01-01",
                "duration_ms": 40000,
                "errors": 0,
            },
        )
        self.assertEqual(expired.status_code, 409)


if __name__ == "__main__":
    unittest.main()
