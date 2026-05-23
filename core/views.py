from django.contrib.auth import get_user_model
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.db.models import Prefetch
from pathlib import Path
import re
from rest_framework import permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import League, Match, Prediction, TBL_Usuario, TBL_UsuarioVideo, TBL_Video, Team
from .serializers import LeagueSerializer, MatchSerializer, PredictionSerializer, TeamSerializer
from .services import calculate_prediction_points


User = get_user_model()


def health_check(_request):
	return JsonResponse({"status": "ok", "service": "pro-gol-watch"})


def index(_request):
	return JsonResponse(
		{
			"service": "pro-gol-watch",
			"message": "API en linea",
			"docs_hint": "Visita /proyecto-final10/api/health/ o /proyecto-final10/api/ para explorar recursos.",
		}
	)


def favicon(_request):
	return HttpResponse(status=204)


def _es_alfanumerico(valor):
	return bool(re.fullmatch(r"[A-Za-z0-9]+", valor or ""))


def _es_alfanumerico_con_espacios(valor):
	v = (valor or "").strip()
	return bool(re.fullmatch(r"(?=.*[A-Za-z0-9])[A-Za-z0-9 ]+", v))


def _es_alfabetico(valor):
	return bool(re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñ ]+", valor or ""))


def _normalizar_extension(valor):
	v = (valor or "").strip()
	if v.startswith("."):
		v = v[1:]
	return v


def _validar_tamano(valor):
	if not str(valor).isdigit():
		return False, "Tamaño del video en formato incorrecto. Debe capturar solo números"
	tam = int(valor)
	if tam < 0 or tam > 3:
		return False, "El archivo no debe pesar más de 3 MB"
	return True, ""


def stage4_form(request):
	context = {
		"errores": [],
		"mensaje": "",
		"mensaje_tipo": "",
		"listado": [],
	}

	if request.method == "POST":
		accion = (request.POST.get("accion") or "guardar").strip().lower()
		if accion == "consultar":
			registros = TBL_UsuarioVideo.objects.select_related("id_usuario", "id_video").order_by("-id_relacion")
			context["listado"] = [
				{
					"nomina": rel.id_usuario.id_nomina,
					"nombre_usuario": rel.id_usuario.nombre,
					"titulo": rel.id_video.titulo_video,
					"nombre_video": rel.id_video.nombre_video,
					"extension": rel.id_video.extension_video,
					"tamano": rel.id_video.tamano_video,
				}
				for rel in registros
			]
			if not context["listado"]:
				context["mensaje"] = "No hay datos guardados para mostrar."
				context["mensaje_tipo"] = "ok"
			return render(request, "index.html", context)

		nomina = (request.POST.get("id_nomina") or "").strip()
		nombre = (request.POST.get("nombre") or "").strip()
		cantidad = (request.POST.get("cantidad_videos") or "").strip()

		errores = []
		if not _es_alfanumerico(nomina):
			errores.append("Nómina en formato incorrecto. Debe capturar solo números y letras.")
		if not _es_alfabetico(nombre):
			errores.append("Nombre de usuario en formato incorrecto. Debe capturar solo letras.")
		if not cantidad.isdigit():
			errores.append("Cantidad de videos en formato incorrecto. Debe capturar solo números.")

		cantidad_int = int(cantidad) if cantidad.isdigit() else 0
		videos_payload = []

		for i in range(1, cantidad_int + 1):
			titulo = (request.POST.get(f"titulo_{i}") or "").strip()
			nombre_video = (request.POST.get(f"nombre_video_{i}") or "").strip()
			extension = _normalizar_extension((request.POST.get(f"extension_{i}") or "").strip())
			tamano = (request.POST.get(f"tamano_{i}") or "").strip()

			if not _es_alfanumerico_con_espacios(titulo):
				errores.append("Título del video en formato incorrecto. Debe capturar solo números y letras.")
			if not _es_alfanumerico_con_espacios(nombre_video):
				errores.append("Nombre del video en formato incorrecto. Debe capturar solo números y letras.")
			if not _es_alfanumerico(extension):
				errores.append("Extensión del video en formato incorrecto. Debe capturar solo números y letras.")

			es_valido_tamano, mensaje_tamano = _validar_tamano(tamano)
			if not es_valido_tamano:
				errores.append(mensaje_tamano)

			videos_payload.append(
				{
					"titulo": titulo,
					"nombre_video": nombre_video,
					"extension": extension,
					"tamano": tamano,
				}
			)

		if errores:
			context["errores"] = errores
			return render(request, "index.html", context)

		usuario, _ = TBL_Usuario.objects.update_or_create(
			id_nomina=nomina,
			defaults={"nombre": nombre},
		)

		for video_data in videos_payload:
			video = TBL_Video.objects.create(
				titulo_video=video_data["titulo"],
				nombre_video=video_data["nombre_video"],
				extension_video=video_data["extension"][:5],
				tamano_video=int(video_data["tamano"]),
			)
			TBL_UsuarioVideo.objects.create(id_usuario=usuario, id_video=video)

		partes_salida = [nomina, nombre, str(cantidad_int)]
		for video_data in videos_payload:
			partes_salida.extend(
				[
					video_data["titulo"],
					video_data["nombre_video"],
					video_data["extension"],
					video_data["tamano"],
				]
			)
		linea = " | ".join(partes_salida) + " |\n"

		salida_path = Path(__file__).resolve().parent.parent / "data" / "salida.txt"
		salida_path.parent.mkdir(parents=True, exist_ok=True)
		with open(salida_path, "a", encoding="utf-8") as salida:
			salida.write(linea)

		context["mensaje"] = "Información guardada correctamente en base de datos y salida.txt."
		context["mensaje_tipo"] = "ok"

	return render(request, "index.html", context)


class LeagueViewSet(viewsets.ReadOnlyModelViewSet):
	queryset = League.objects.filter(is_active=True)
	serializer_class = LeagueSerializer


class TeamViewSet(viewsets.ReadOnlyModelViewSet):
	queryset = Team.objects.select_related("league").all()
	serializer_class = TeamSerializer


class MatchViewSet(viewsets.ReadOnlyModelViewSet):
	serializer_class = MatchSerializer

	def get_queryset(self):
		queryset = Match.objects.select_related("league", "home_team", "away_team").all()

		league_id = self.request.query_params.get("league")
		status = self.request.query_params.get("status")
		kickoff_from = self.request.query_params.get("from")
		kickoff_to = self.request.query_params.get("to")

		if league_id:
			queryset = queryset.filter(league_id=league_id)
		if status:
			queryset = queryset.filter(status=status)
		if kickoff_from:
			queryset = queryset.filter(kickoff_at__date__gte=kickoff_from)
		if kickoff_to:
			queryset = queryset.filter(kickoff_at__date__lte=kickoff_to)

		return queryset


class PredictionViewSet(viewsets.ModelViewSet):
	serializer_class = PredictionSerializer
	permission_classes = [permissions.IsAuthenticated]

	def get_queryset(self):
		return Prediction.objects.select_related("match", "user").filter(user=self.request.user)

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)


class StandingsAPIView(APIView):
	permission_classes = [permissions.AllowAny]

	def get(self, request):
		league_id = request.query_params.get("league")

		users = User.objects.filter(
			predictions__match__status=Match.Status.FINISHED
		)

		if league_id:
			users = users.filter(predictions__match__league_id=league_id)

		users = users.distinct().prefetch_related(
			Prefetch(
				"predictions",
				queryset=Prediction.objects.select_related("match").filter(
					match__status=Match.Status.FINISHED,
					**({"match__league_id": league_id} if league_id else {}),
				),
			)
		)

		rows = []
		for user in users:
			total_points = 0
			count_predictions = 0
			for prediction in user.predictions.all():
				points = calculate_prediction_points(prediction)
				if points is None:
					continue
				total_points += points
				count_predictions += 1

			rows.append(
				{
					"username": user.username,
					"total_points": total_points,
					"scored_predictions": count_predictions,
				}
			)

		rows.sort(key=lambda row: (-row["total_points"], -row["scored_predictions"], row["username"]))

		for index, row in enumerate(rows, start=1):
			row["rank"] = index

		return Response(rows)


class UserSummaryAPIView(APIView):
	permission_classes = [permissions.AllowAny]

	def get(self, _request, username):
		user = get_object_or_404(User, username=username)
		predictions = Prediction.objects.select_related(
			"match",
			"match__league",
			"match__home_team",
			"match__away_team",
		).filter(user=user, match__status=Match.Status.FINISHED)

		history = []
		total_points = 0
		scored_predictions = 0

		for prediction in predictions:
			points = calculate_prediction_points(prediction)
			if points is None:
				continue

			total_points += points
			scored_predictions += 1
			history.append(
				{
					"match_id": prediction.match.id,
					"league": prediction.match.league.name,
					"match": str(prediction.match),
					"actual_score": f"{prediction.match.home_score}-{prediction.match.away_score}",
					"predicted_score": f"{prediction.predicted_home_score}-{prediction.predicted_away_score}",
					"awarded_points": points,
				}
			)

		return Response(
			{
				"username": user.username,
				"total_points": total_points,
				"scored_predictions": scored_predictions,
				"history": history,
			}
		)
