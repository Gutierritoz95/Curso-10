from django.db import models
from django.contrib.auth import get_user_model


User = get_user_model()


class League(models.Model):
	name = models.CharField(max_length=120, unique=True)
	country = models.CharField(max_length=80)
	is_active = models.BooleanField(default=True)

	class Meta:
		ordering = ["name"]

	def __str__(self):
		return f"{self.name} ({self.country})"


class Team(models.Model):
	name = models.CharField(max_length=120, unique=True)
	short_name = models.CharField(max_length=20, blank=True)
	league = models.ForeignKey(League, related_name="teams", on_delete=models.CASCADE)

	class Meta:
		ordering = ["name"]

	def __str__(self):
		return self.short_name or self.name


class Match(models.Model):
	class Status(models.TextChoices):
		SCHEDULED = "scheduled", "Programado"
		LIVE = "live", "En vivo"
		FINISHED = "finished", "Finalizado"

	league = models.ForeignKey(League, related_name="matches", on_delete=models.CASCADE)
	home_team = models.ForeignKey(Team, related_name="home_matches", on_delete=models.CASCADE)
	away_team = models.ForeignKey(Team, related_name="away_matches", on_delete=models.CASCADE)
	kickoff_at = models.DateTimeField()
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
	home_score = models.PositiveSmallIntegerField(null=True, blank=True)
	away_score = models.PositiveSmallIntegerField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-kickoff_at"]

	def __str__(self):
		return f"{self.home_team} vs {self.away_team}"


class Prediction(models.Model):
	user = models.ForeignKey(User, related_name="predictions", on_delete=models.CASCADE)
	match = models.ForeignKey(Match, related_name="predictions", on_delete=models.CASCADE)
	predicted_home_score = models.PositiveSmallIntegerField()
	predicted_away_score = models.PositiveSmallIntegerField()
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		constraints = [
			models.UniqueConstraint(fields=["user", "match"], name="unique_user_prediction_per_match")
		]
		ordering = ["-created_at"]

	def __str__(self):
		return f"{self.user} -> {self.match}: {self.predicted_home_score}-{self.predicted_away_score}"


class TBL_Usuario(models.Model):
	id_nomina = models.CharField(max_length=10, primary_key=True)
	nombre = models.CharField(max_length=50)

	class Meta:
		verbose_name = "TBL_Usuario"
		verbose_name_plural = "TBL_Usuarios"

	def __str__(self):
		return f"{self.id_nomina} - {self.nombre}"


class TBL_Video(models.Model):
	id_video = models.AutoField(primary_key=True)
	titulo_video = models.CharField(max_length=50)
	nombre_video = models.CharField(max_length=50)
	extension_video = models.CharField(max_length=5)
	tamano_video = models.PositiveSmallIntegerField()

	class Meta:
		verbose_name = "TBL_Video"
		verbose_name_plural = "TBL_Videos"

	def __str__(self):
		return f"{self.titulo_video} ({self.extension_video})"


class TBL_UsuarioVideo(models.Model):
	id_relacion = models.AutoField(primary_key=True)
	id_usuario = models.ForeignKey(
		TBL_Usuario,
		on_delete=models.CASCADE,
		db_column="id_usuario",
		related_name="videos_relacionados",
	)
	id_video = models.ForeignKey(
		TBL_Video,
		on_delete=models.CASCADE,
		db_column="id_video",
		related_name="usuarios_relacionados",
	)

	class Meta:
		verbose_name = "TBL_UsuarioVideo"
		verbose_name_plural = "TBL_UsuarioVideos"
		constraints = [
			models.UniqueConstraint(fields=["id_usuario", "id_video"], name="unique_usuario_video_relacion")
		]

	def __str__(self):
		return f"{self.id_usuario_id} -> {self.id_video_id}"

