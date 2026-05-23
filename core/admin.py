from django.contrib import admin
from .models import League, Match, Prediction, TBL_Usuario, TBL_UsuarioVideo, TBL_Video, Team


@admin.register(League)
class LeagueAdmin(admin.ModelAdmin):
	list_display = ("name", "country", "is_active")
	search_fields = ("name", "country")
	list_filter = ("is_active",)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
	list_display = ("name", "short_name", "league")
	search_fields = ("name", "short_name")
	list_filter = ("league",)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
	list_display = ("league", "home_team", "away_team", "kickoff_at", "status", "home_score", "away_score")
	search_fields = ("home_team__name", "away_team__name", "league__name")
	list_filter = ("status", "league")
	date_hierarchy = "kickoff_at"


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
	list_display = ("user", "match", "predicted_home_score", "predicted_away_score", "created_at")
	search_fields = ("user__username", "match__home_team__name", "match__away_team__name")


@admin.register(TBL_Usuario)
class TblUsuarioAdmin(admin.ModelAdmin):
	list_display = ("id_nomina", "nombre")
	search_fields = ("id_nomina", "nombre")


@admin.register(TBL_Video)
class TblVideoAdmin(admin.ModelAdmin):
	list_display = ("id_video", "titulo_video", "nombre_video", "extension_video", "tamano_video")
	search_fields = ("titulo_video", "nombre_video", "extension_video")


@admin.register(TBL_UsuarioVideo)
class TblUsuarioVideoAdmin(admin.ModelAdmin):
	list_display = ("id_relacion", "id_usuario", "id_video")
	search_fields = ("id_usuario__id_nomina", "id_video__nombre_video")
