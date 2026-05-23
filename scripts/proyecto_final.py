import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

NOMBRE_PROYECTO = "proyecto final10"
SALIDA_PATH = ROOT_DIR / "data" / "salida.txt"


def mostrar_mensaje_validacion(clave):
    mensajes = {
        "nomina": "Nomina en formato incorrecto. Debe capturar solo numeros y letras.",
        "nombre": "Nombre de usuario en formato incorrecto. Debe capturar solo letras.",
        "cantidad": "Cantidad de videos en formato incorrecto. Debe capturar solo numeros.",
        "titulo": "Titulo del video en formato incorrecto. Debe capturar solo numeros y letras.",
        "nombre_video": "Nombre del video en formato incorrecto. Debe capturar solo numeros y letras.",
        "extension": "Extension del video en formato incorrecto. Debe capturar solo numeros y letras.",
        "tamano_num": "Tamano del video en formato incorrecto. Debe capturar solo numeros",
        "tamano_rango": "El archivo no debe pesar mas de 3 MB",
    }
    print(mensajes.get(clave, "Dato invalido."))


def validar_alfanumerico(valor):
    return bool(re.fullmatch(r"[A-Za-z0-9]+", valor or ""))


def validar_alfanumerico_con_espacios(valor):
    v = (valor or "").strip()
    return bool(re.fullmatch(r"(?=.*[A-Za-z0-9])[A-Za-z0-9 ]+", v))


def validar_nombre(valor):
    return bool(re.fullmatch(r"[A-Za-z ]+", valor or ""))


def validar_cantidad(valor):
    return (valor or "").isdigit()


def validar_extension(valor):
    ext = (valor or "").strip()
    if ext.startswith("."):
        ext = ext[1:]
    return bool(re.fullmatch(r"[A-Za-z0-9]+", ext))


def validar_tamano_con_excepciones(valor):
    try:
        if not str(valor).isdigit():
            raise ValueError("formato")
        tamano = int(valor)
        if tamano < 0 or tamano > 3:
            raise OverflowError("rango")
        return tamano
    except ValueError:
        mostrar_mensaje_validacion("tamano_num")
    except OverflowError:
        mostrar_mensaje_validacion("tamano_rango")
    return None


class Persona:
    def __init__(self):
        self.id_nomina = ""
        self.nombre = ""

    def capturar_id(self):
        while True:
            valor = input("Captura tu id (numero de nomina): ").strip()
            if validar_alfanumerico(valor):
                self.id_nomina = valor
                return
            mostrar_mensaje_validacion("nomina")

    def capturar_nombre(self):
        while True:
            valor = input("Captura tu nombre: ").strip()
            if validar_nombre(valor):
                self.nombre = valor
                return
            mostrar_mensaje_validacion("nombre")

    def imprimir_id(self):
        print(f"Nomina: {self.id_nomina}")

    def imprimir_nombre(self):
        print(f"Nombre: {self.nombre}")


class Videos:
    def __init__(self):
        self.titulo = ""
        self.nombre_video = ""
        self.extension = ""
        self.tamano = 0

    def capturar_titulo(self):
        while True:
            valor = input("Titulo del video: ").strip()
            if validar_alfanumerico_con_espacios(valor):
                self.titulo = valor
                return
            mostrar_mensaje_validacion("titulo")

    def capturar_nombre_video(self):
        while True:
            valor = input("Nombre del video: ").strip()
            if validar_alfanumerico_con_espacios(valor):
                self.nombre_video = valor
                return
            mostrar_mensaje_validacion("nombre_video")

    def capturar_extension_video(self):
        while True:
            valor = input("Extension del video (.mpg, .mov, etc): ").strip()
            if validar_extension(valor):
                self.extension = valor
                return
            mostrar_mensaje_validacion("extension")

    def capturar_tamano_video(self):
        while True:
            valor = input("Tamano en megas (0-3): ").strip()
            tamano = validar_tamano_con_excepciones(valor)
            if tamano is not None:
                self.tamano = tamano
                return

    def imprimir_nombre_video(self):
        print(f"Nombre del video: {self.nombre_video}")

    def imprimir_extension_video(self):
        print(f"Extension del video: {self.extension}")

    def imprimir_tamano_video(self):
        print(f"Tamano del video: {self.tamano}")


def pedir_cantidad_videos():
    while True:
        valor = input("Cuantos videos subiras?: ").strip()
        if validar_cantidad(valor):
            return int(valor)
        mostrar_mensaje_validacion("cantidad")


def confirmar_datos(persona, cantidad):
    respuesta = input(
        f"Bienvenido {persona.nombre}, tu numero de nomina es {persona.id_nomina} y estas intentando subir "
        f"{cantidad} videos. Es correcta la informacion? Si/No: "
    ).strip().lower()

    if respuesta in ("si", "s"):
        return True

    if respuesta in ("no", "n"):
        salir = input("Desea salir del sistema? Si/No: ").strip().lower()
        if salir in ("si", "s"):
            print("Muchas gracias por haber usado nuestro sistema, hasta pronto.")
            return None
        return False

    print("Respuesta no valida.")
    return False


def capturar_videos(cantidad):
    videos = []
    for i in range(1, cantidad + 1):
        print(f"\n--- Captura del video {i} ---")
        video = Videos()
        video.capturar_titulo()
        video.capturar_nombre_video()
        video.capturar_extension_video()
        video.capturar_tamano_video()
        videos.append(video)
    return videos


def guardar_salida_txt(persona, cantidad, videos):
    partes = [persona.id_nomina, persona.nombre, str(cantidad)]
    for v in videos:
        partes.extend([v.titulo, v.nombre_video, v.extension, str(v.tamano)])
    linea = " | ".join(partes) + " |\n"
    SALIDA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(SALIDA_PATH, "a", encoding="utf-8") as archivo:
        archivo.write(linea)


def guardar_en_bd(persona, videos):
    try:
        import os
        import django

        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
        os.environ.setdefault("USE_SQLITE", "True")
        django.setup()

        from core.models import TBL_Usuario, TBL_UsuarioVideo, TBL_Video

        usuario, _ = TBL_Usuario.objects.update_or_create(
            id_nomina=persona.id_nomina,
            defaults={"nombre": persona.nombre},
        )

        for v in videos:
            video = TBL_Video.objects.create(
                titulo_video=v.titulo,
                nombre_video=v.nombre_video,
                extension_video=v.extension[:5].replace(".", ""),
                tamano_video=v.tamano,
            )
            TBL_UsuarioVideo.objects.create(id_usuario=usuario, id_video=video)

        print("Informacion guardada en base de datos.")
    except Exception as exc:
        print(f"No fue posible guardar en base de datos: {exc}")


def ejecutar_flujo_consola():
    print(f"Bienvenido al proyecto: {NOMBRE_PROYECTO}")

    while True:
        persona = Persona()
        persona.capturar_id()
        persona.capturar_nombre()
        cantidad = pedir_cantidad_videos()

        estado_confirmacion = confirmar_datos(persona, cantidad)
        if estado_confirmacion is None:
            return
        if estado_confirmacion is False:
            continue

        videos = capturar_videos(cantidad)
        guardar_salida_txt(persona, cantidad, videos)
        guardar_en_bd(persona, videos)

        persona.imprimir_nombre()
        persona.imprimir_id()
        print("Informacion guardada en data/salida.txt correctamente.")
        return


def main():
    ejecutar_flujo_consola()


if __name__ == "__main__":
    main()
