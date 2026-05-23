from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import League, Match, Prediction, Team
from .services import (
	POINTS_EXACT_SCORE,
	POINTS_GOAL_DIFFERENCE,
	POINTS_WINNER,
	calculate_prediction_points,
)


User = get_user_model()


class ScoringServiceTests(APITestCase):
	def setUp(self):
		self.league = League.objects.create(name="Liga MX", country="Mexico")
		self.team_a = Team.objects.create(name="America", short_name="AME", league=self.league)
		self.team_b = Team.objects.create(name="Chivas", short_name="CHI", league=self.league)
		self.user = User.objects.create_user(username="u1", password="12345678")

	def _build_prediction(self, predicted_home, predicted_away, actual_home, actual_away):
		match = Match.objects.create(
			league=self.league,
			home_team=self.team_a,
			away_team=self.team_b,
			kickoff_at=timezone.now(),
			status=Match.Status.FINISHED,
			home_score=actual_home,
			away_score=actual_away,
		)
		return Prediction.objects.create(
			user=self.user,
			match=match,
			predicted_home_score=predicted_home,
			predicted_away_score=predicted_away,
		)

	def test_exact_score_awards_exact_points(self):
		prediction = self._build_prediction(2, 1, 2, 1)
		self.assertEqual(calculate_prediction_points(prediction), POINTS_EXACT_SCORE)

	def test_goal_difference_awards_goal_difference_points(self):
		prediction = self._build_prediction(3, 1, 2, 0)
		self.assertEqual(calculate_prediction_points(prediction), POINTS_GOAL_DIFFERENCE)

	def test_winner_only_awards_winner_points(self):
		prediction = self._build_prediction(1, 0, 3, 1)
		self.assertEqual(calculate_prediction_points(prediction), POINTS_WINNER)

	def test_not_finished_match_returns_none(self):
		match = Match.objects.create(
			league=self.league,
			home_team=self.team_a,
			away_team=self.team_b,
			kickoff_at=timezone.now(),
			status=Match.Status.SCHEDULED,
		)
		prediction = Prediction.objects.create(
			user=self.user,
			match=match,
			predicted_home_score=1,
			predicted_away_score=1,
		)
		self.assertIsNone(calculate_prediction_points(prediction))


class StandingsEndpointTests(APITestCase):
	def setUp(self):
		self.league = League.objects.create(name="Premier League", country="England")
		self.team_a = Team.objects.create(name="Arsenal", short_name="ARS", league=self.league)
		self.team_b = Team.objects.create(name="Chelsea", short_name="CHE", league=self.league)
		self.team_c = Team.objects.create(name="Liverpool", short_name="LIV", league=self.league)

		self.user_1 = User.objects.create_user(username="alice", password="12345678")
		self.user_2 = User.objects.create_user(username="bob", password="12345678")

		match_1 = Match.objects.create(
			league=self.league,
			home_team=self.team_a,
			away_team=self.team_b,
			kickoff_at=timezone.now(),
			status=Match.Status.FINISHED,
			home_score=2,
			away_score=1,
		)
		match_2 = Match.objects.create(
			league=self.league,
			home_team=self.team_c,
			away_team=self.team_b,
			kickoff_at=timezone.now(),
			status=Match.Status.FINISHED,
			home_score=1,
			away_score=1,
		)

		Prediction.objects.create(user=self.user_1, match=match_1, predicted_home_score=2, predicted_away_score=1)
		Prediction.objects.create(user=self.user_1, match=match_2, predicted_home_score=0, predicted_away_score=0)

		Prediction.objects.create(user=self.user_2, match=match_1, predicted_home_score=1, predicted_away_score=0)
		Prediction.objects.create(user=self.user_2, match=match_2, predicted_home_score=1, predicted_away_score=1)

	def test_standings_endpoint_returns_ranked_table(self):
		response = self.client.get(reverse("standings"))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(len(response.data), 2)

		self.assertEqual(response.data[0]["username"], "alice")
		self.assertEqual(response.data[0]["rank"], 1)

		self.assertEqual(response.data[1]["username"], "bob")
		self.assertEqual(response.data[1]["rank"], 2)


class MatchFiltersTests(APITestCase):
	def setUp(self):
		self.league_1 = League.objects.create(name="Serie A", country="Italy")
		self.league_2 = League.objects.create(name="LaLiga", country="Spain")
		self.team_a = Team.objects.create(name="Milan", short_name="MIL", league=self.league_1)
		self.team_b = Team.objects.create(name="Inter", short_name="INT", league=self.league_1)
		self.team_c = Team.objects.create(name="Madrid", short_name="RMA", league=self.league_2)

		self.match_1 = Match.objects.create(
			league=self.league_1,
			home_team=self.team_a,
			away_team=self.team_b,
			kickoff_at=timezone.now(),
			status=Match.Status.SCHEDULED,
		)
		self.match_2 = Match.objects.create(
			league=self.league_2,
			home_team=self.team_c,
			away_team=self.team_b,
			kickoff_at=timezone.now(),
			status=Match.Status.FINISHED,
			home_score=1,
			away_score=0,
		)

	def test_filter_matches_by_league(self):
		response = self.client.get(reverse("match-list"), {"league": self.league_1.id})
		self.assertEqual(response.status_code, 200)
		self.assertEqual(len(response.data), 1)
		self.assertEqual(response.data[0]["id"], self.match_1.id)

	def test_filter_matches_by_status(self):
		response = self.client.get(reverse("match-list"), {"status": Match.Status.FINISHED})
		self.assertEqual(response.status_code, 200)
		self.assertEqual(len(response.data), 1)
		self.assertEqual(response.data[0]["id"], self.match_2.id)


class JwtAndUserSummaryTests(APITestCase):
	def setUp(self):
		self.user = User.objects.create_user(username="maria", password="12345678")
		self.league = League.objects.create(name="Bundesliga", country="Germany")
		self.team_a = Team.objects.create(name="Bayern", short_name="BAY", league=self.league)
		self.team_b = Team.objects.create(name="Dortmund", short_name="BVB", league=self.league)
		self.match = Match.objects.create(
			league=self.league,
			home_team=self.team_a,
			away_team=self.team_b,
			kickoff_at=timezone.now(),
			status=Match.Status.FINISHED,
			home_score=2,
			away_score=1,
		)

	def test_can_get_jwt_token(self):
		response = self.client.post(
			reverse("token_obtain_pair"),
			{"username": "maria", "password": "12345678"},
			format="json",
		)
		self.assertEqual(response.status_code, 200)
		self.assertIn("access", response.data)
		self.assertIn("refresh", response.data)

	def test_can_create_prediction_with_jwt(self):
		token_response = self.client.post(
			reverse("token_obtain_pair"),
			{"username": "maria", "password": "12345678"},
			format="json",
		)
		self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}")

		create_response = self.client.post(
			reverse("prediction-list"),
			{
				"match": self.match.id,
				"predicted_home_score": 2,
				"predicted_away_score": 1,
			},
			format="json",
		)

		self.assertEqual(create_response.status_code, 201)
		self.assertEqual(create_response.data["awarded_points"], POINTS_EXACT_SCORE)

	def test_user_summary_endpoint(self):
		Prediction.objects.create(
			user=self.user,
			match=self.match,
			predicted_home_score=4,
			predicted_away_score=2,
		)

		response = self.client.get(reverse("user-summary", kwargs={"username": "maria"}))
		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.data["username"], "maria")
		self.assertEqual(response.data["total_points"], POINTS_WINNER)
		self.assertEqual(response.data["scored_predictions"], 1)
		self.assertEqual(len(response.data["history"]), 1)
