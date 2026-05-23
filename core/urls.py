from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    LeagueViewSet,
    MatchViewSet,
    PredictionViewSet,
    StandingsAPIView,
    TeamViewSet,
    UserSummaryAPIView,
    health_check,
    stage4_form,
)

router = DefaultRouter()
router.register(r"leagues", LeagueViewSet, basename="league")
router.register(r"teams", TeamViewSet, basename="team")
router.register(r"matches", MatchViewSet, basename="match")
router.register(r"predictions", PredictionViewSet, basename="prediction")

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("", stage4_form, name="stage4-form"),
    path("standings/", StandingsAPIView.as_view(), name="standings"),
    path("users/<str:username>/summary/", UserSummaryAPIView.as_view(), name="user-summary"),
    path("", include(router.urls)),
]
