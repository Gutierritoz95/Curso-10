from rest_framework import serializers

from .models import League, Match, Prediction, Team
from .services import calculate_prediction_points


class LeagueSerializer(serializers.ModelSerializer):
    class Meta:
        model = League
        fields = ["id", "name", "country", "is_active"]


class TeamSerializer(serializers.ModelSerializer):
    league_name = serializers.CharField(source="league.name", read_only=True)

    class Meta:
        model = Team
        fields = ["id", "name", "short_name", "league", "league_name"]


class MatchSerializer(serializers.ModelSerializer):
    league_name = serializers.CharField(source="league.name", read_only=True)
    home_team_name = serializers.CharField(source="home_team.name", read_only=True)
    away_team_name = serializers.CharField(source="away_team.name", read_only=True)

    class Meta:
        model = Match
        fields = [
            "id",
            "league",
            "league_name",
            "home_team",
            "home_team_name",
            "away_team",
            "away_team_name",
            "kickoff_at",
            "status",
            "home_score",
            "away_score",
        ]


class PredictionSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source="user.username", read_only=True)
    match_label = serializers.SerializerMethodField()
    awarded_points = serializers.SerializerMethodField()

    class Meta:
        model = Prediction
        fields = [
            "id",
            "user",
            "user_username",
            "match",
            "match_label",
            "predicted_home_score",
            "predicted_away_score",
            "awarded_points",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["user", "created_at", "updated_at"]

    def get_match_label(self, obj):
        return str(obj.match)

    def get_awarded_points(self, obj):
        return calculate_prediction_points(obj)
