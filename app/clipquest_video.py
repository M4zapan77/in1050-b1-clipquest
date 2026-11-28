"""Recorta el video original alrededor de un resultado, sin ejecutar CLIP."""
from pathlib import Path
import math
import os
import subprocess
import tempfile
from uuid import uuid4

import cv2
import imageio_ffmpeg


def exportar_clip(video, segundo, duracion=10, carpeta_salida=None):
    """Devuelve (MP4, inicio, fin); conserva el audio si existe en la fuente."""
    fuente = Path(video).resolve()
    if not fuente.is_file():
        raise ValueError("El video ya no está disponible. Vuelve a cargarlo.")
    try:
        segundo, duracion = float(segundo), float(duracion)
    except (TypeError, ValueError):
        raise ValueError("Indica un tiempo y una duración numéricos.") from None
    if not math.isfinite(segundo) or not math.isfinite(duracion) or not 1 <= duracion <= 60:
        raise ValueError("El tiempo debe ser finito y la duración de 1 a 60 segundos.")

    captura = cv2.VideoCapture(str(fuente))
    try:
        fps = captura.get(cv2.CAP_PROP_FPS)
        cantidad = captura.get(cv2.CAP_PROP_FRAME_COUNT)
        if not captura.isOpened() or not all(math.isfinite(n) and n > 0 for n in (fps, cantidad)):
            raise ValueError("No se pudo leer la duración del video para recortarlo.")
        total = cantidad / fps
    finally:
        captura.release()
    if not 0 <= segundo <= total:
        raise ValueError("El momento seleccionado está fuera del video.")

    longitud = min(duracion, total)
    inicio = min(max(0.0, segundo - longitud / 2), total - longitud)
    fin = inicio + longitud
    carpeta = Path(carpeta_salida) if carpeta_salida else Path(tempfile.gettempdir()) / "clipquest-gradio" / "recortes"
    carpeta.mkdir(parents=True, exist_ok=True)
    salida = carpeta / f"{fuente.stem}_{inicio:.1f}-{fin:.1f}_{uuid4().hex[:8]}.mp4"
    argumentos = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error",
        "-ss", f"{inicio:.6f}", "-i", str(fuente), "-t", f"{longitud:.6f}",
        "-map", "0:v:0", "-map", "0:a:0?", "-map_metadata", "-1",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-pix_fmt", "yuv420p",
        "-threads", "2", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-y", str(salida),
    ]
    try:
        resultado = subprocess.run(
            argumentos, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=180,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        if resultado.returncode or not salida.is_file() or salida.stat().st_size == 0:
            raise ValueError("No se pudo exportar el clip. Comprueba que el video se reproduzca correctamente.")
    except (OSError, subprocess.TimeoutExpired) as error:
        salida.unlink(missing_ok=True)
        raise ValueError("No se pudo ejecutar el recorte de video. Comprueba la instalación de imageio-ffmpeg.") from error
    except ValueError:
        salida.unlink(missing_ok=True)
        raise
    return salida.resolve(), inicio, fin
