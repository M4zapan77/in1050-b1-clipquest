"""ClipQuest: búsqueda visual de escenas con CLIP y Gradio.

Ejecutar: python app.py. El modelo se descarga en la primera búsqueda local.
"""

from pathlib import Path
import json
import math
import os
import sys
import tempfile
import time
from threading import Lock

BASE = Path(__file__).resolve().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))
from clipquest_video import exportar_clip
os.environ.setdefault("HF_HOME", str(BASE.parent / ".cache" / "huggingface"))
# Importar spaces antes de torch permite la asignación dinámica de ZeroGPU.
import spaces
import torch
import torch.nn.functional as F
from transformers import CLIPModel, CLIPProcessor
import cv2
from PIL import Image

CACHE = Path(tempfile.gettempdir()) / "clipquest-gradio"
os.environ.setdefault("GRADIO_TEMP_DIR", str(CACHE))
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
import gradio as gr

MODELO_ID = "openai/clip-vit-base-patch32"
ZERO_GPU = os.environ.get("SPACES_ZERO_GPU", "").lower() in {"true", "1", "yes"}
DISPOSITIVO = "cuda" if ZERO_GPU or torch.cuda.is_available() else "cpu"
MAX_SEGUNDOS = 30 * 60
MAX_BYTES = 2 * 1024 ** 3
MAX_FOTOGRAMAS = 300
INTERVALO = 2.0
SEPARACION = 6.0
LOTE = 8
EXTENSIONES = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
CATALOGO = BASE / "ejemplos" / "catalogo.json"
EJEMPLOS = json.loads(CATALOGO.read_text(encoding="utf-8")) if CATALOGO.is_file() else []
_modelo = None
_procesador = None
_candado = Lock()


def cargar_modelo():
    """Una sola copia del modelo; los videos nunca se envían al Hub."""
    global _modelo, _procesador
    with _candado:
        if _modelo is None:
            procesador = CLIPProcessor.from_pretrained(MODELO_ID, backend="pil")
            # El repositorio oficial distribuye los pesos PyTorch en .bin.
            # Transformers usa el cargador weights_only de PyTorch >= 2.6.
            modelo = CLIPModel.from_pretrained(MODELO_ID, use_safetensors=False)
            modelo.to(DISPOSITIVO).eval()
            _modelo, _procesador = modelo, procesador
    return _modelo, _procesador


# En ZeroGPU el modelo debe colocarse en CUDA durante el arranque.
# En una computadora normal se carga al solicitar la primera búsqueda.
if ZERO_GPU:
    cargar_modelo()


def marca_tiempo(segundos):
    total = max(0, int(segundos))
    return f"{total // 60:02d}:{total % 60:02d}"


def validar_entrada(archivo, consulta, permiso):
    if not permiso:
        raise ValueError("Confirma que tienes permiso para procesar la grabación.")
    if not archivo:
        raise ValueError("Carga un video antes de buscar.")
    ruta = Path(archivo)
    if ruta.suffix.lower() not in EXTENSIONES:
        raise ValueError("Usa un archivo MP4, MOV, MKV, WebM o AVI.")
    if not ruta.is_file():
        raise ValueError("El archivo ya no está disponible. Vuelve a cargarlo.")
    if ruta.stat().st_size > MAX_BYTES:
        raise ValueError("El video supera 2 GB. Reduce su tamaño o prepara un fragmento más pequeño.")
    consulta = (consulta or "").strip()
    if not consulta:
        raise ValueError("Escribe una descripción visual breve en inglés.")
    if len(consulta) > 300:
        raise ValueError("Acorta la consulta a un máximo de 300 caracteres.")
    return ruta.resolve(), consulta


def firma_archivo(ruta):
    datos = ruta.stat()
    return str(ruta), datos.st_size, datos.st_mtime_ns


def extraer_fotogramas(ruta):
    """Conserva los tiempos y limita el muestreo a 300 imágenes por video."""
    captura = cv2.VideoCapture(str(ruta))
    try:
        if not captura.isOpened():
            raise ValueError("No se pudo abrir el video. Prueba exportarlo como MP4.")
        fps = captura.get(cv2.CAP_PROP_FPS)
        cantidad = captura.get(cv2.CAP_PROP_FRAME_COUNT)
        if not all(math.isfinite(n) and n > 0 for n in (fps, cantidad)):
            raise ValueError("No se pudo determinar la duración del video.")
        duracion = cantidad / fps
        if duracion > MAX_SEGUNDOS + 0.001:
            raise ValueError("El video supera 30 minutos. Recórtalo antes de subirlo.")
        ancho = captura.get(cv2.CAP_PROP_FRAME_WIDTH)
        alto = captura.get(cv2.CAP_PROP_FRAME_HEIGHT)
        if ancho * alto > 3840 * 2160:
            raise ValueError("Exporta el video a una resolución de 4K o menor.")
        imagenes, tiempos = [], []
        intervalo = max(INTERVALO, duracion / MAX_FOTOGRAMAS)
        muestras = min(MAX_FOTOGRAMAS, math.ceil(duracion / intervalo))
        for n in range(muestras):
            indice = min(round(n * intervalo * fps), int(cantidad) - 1)
            captura.set(cv2.CAP_PROP_POS_FRAMES, indice)
            leido, bgr = captura.read()
            if not leido:
                raise ValueError("Hay fotogramas ilegibles. Prueba otro archivo MP4.")
            # POS_FRAMES apunta al fotograma siguiente después de read().
            posicion = captura.get(cv2.CAP_PROP_POS_FRAMES) - 1
            segundo = posicion / fps if math.isfinite(posicion) and posicion >= 0 else indice / fps
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            imagen = Image.fromarray(rgb)
            imagen.thumbnail((384, 216))
            imagenes.append(imagen)
            tiempos.append(min(segundo, duracion))
        return imagenes, tiempos, duracion
    finally:
        captura.release()


def comparar_con_clip(imagenes, consulta, vectores=None):
    """Compara imagen y texto mediante coseno; no aplica softmax ni porcentajes."""
    modelo, procesador = cargar_modelo()
    texto = procesador(text=[consulta], return_tensors="pt", padding=True)
    if texto["input_ids"].shape[-1] > modelo.config.text_config.max_position_embeddings:
        raise ValueError("La consulta tiene demasiados tokens para CLIP. Usa una frase más corta.")
    texto = {k: v.to(DISPOSITIVO) for k, v in texto.items()}
    with torch.inference_mode():
        # Usar las salidas públicas de CLIP evita depender del formato de
        # get_text_features entre distintas versiones de Transformers.
        nuevos = []
        lotes = [imagenes[:1]] if vectores is not None else [
            imagenes[i:i + LOTE] for i in range(0, len(imagenes), LOTE)
        ]
        for lote in lotes:
            visual = procesador(images=lote, return_tensors="pt")
            visual = {k: v.to(DISPOSITIVO) for k, v in visual.items()}
            salida = modelo(**texto, **visual)
            nuevos.append(salida.image_embeds.cpu())
            vector_texto = salida.text_embeds.cpu()
        if vectores is None:
            vectores = torch.cat(nuevos)
        vectores = F.normalize(vectores.float(), dim=-1)
        vector_texto = F.normalize(vector_texto.float(), dim=-1)
        puntajes = (vectores @ vector_texto.T).squeeze(-1).tolist()
    return vectores, puntajes


def ordenar_resultados(puntajes, tiempos, maximo=5, separacion=SEPARACION):
    """Evita que cinco fotogramas contiguos ocupen toda la lista."""
    if len(puntajes) != len(tiempos):
        raise ValueError("No coinciden los fotogramas y sus puntuaciones.")
    orden = sorted(
        (i for i, valor in enumerate(puntajes) if math.isfinite(valor)),
        key=lambda i: puntajes[i], reverse=True,
    )
    elegidos = []
    for i in orden:
        if all(abs(tiempos[i] - tiempos[j]) >= separacion for j in elegidos):
            elegidos.append(i)
        if len(elegidos) >= maximo:
            break
    if not elegidos:
        raise ValueError("El modelo no produjo puntuaciones válidas. Intenta otra búsqueda.")
    return elegidos


def borrar_subida(archivo):
    """Solo elimina archivos de la caché de carga; nunca los ejemplos ni originales."""
    if not archivo:
        return
    ruta = Path(archivo).resolve()
    raiz = Path(os.environ["GRADIO_TEMP_DIR"]).resolve()
    if ruta.is_relative_to(raiz) and ruta.is_file():
        try:
            ruta.unlink()
        except OSError:
            pass  # La limpieza periódica de Gradio reintentará eliminarlo.


def borrar_estado(estado):
    if estado:
        borrar_subida(estado.get("ruta"))
        borrar_subida(estado.get("clip_exportado"))


def terminar(archivo, estado):
    borrar_subida(archivo)
    borrar_estado(estado)
    return None, "", False, [], [], None, "", "", "Sesión finalizada. Puedes comenzar otra búsqueda.", None, "", None


@spaces.GPU(duration=60)
def buscar(archivo, consulta, permiso, estado):
    """Función conectada a Gradio: validar, extraer, comparar y mostrar."""
    inicio = time.perf_counter()
    # Limpiar resultados anteriores antes de validar o comenzar una nueva búsqueda.
    vacio = [gr.skip(), [], [], None, "", "", "Validando la entrada…", None, "", gr.skip()]
    yield tuple(vacio)
    validado = False
    try:
        ruta, consulta = validar_entrada(archivo, consulta, permiso)
        validado = True
        firma = firma_archivo(ruta)
        reutilizado = bool(estado and estado.get("firma") == firma)
        if reutilizado:
            actual = dict(estado)
        else:
            if estado and estado.get("ruta") != str(ruta):
                borrar_estado(estado)
            vacio[6] = "Localizando momentos en la grabación…"
            yield tuple(vacio)
            imagenes, tiempos, duracion = extraer_fotogramas(ruta)
            actual = dict(ruta=str(ruta), firma=firma, imagenes=imagenes,
                          tiempos=tiempos, duracion=duracion, vectores=None)
        vacio[6] = "Comparando con CLIP… La primera búsqueda también descarga el modelo."
        yield tuple(vacio)
        vectores, puntajes = comparar_con_clip(actual["imagenes"], consulta, actual["vectores"])
        indices = ordenar_resultados(puntajes, actual["tiempos"])
        borrar_subida(actual.pop("clip_exportado", None))
        actual.update(vectores=vectores, indices=indices, puntajes=puntajes, seleccion=0)
        galeria, filas = [], []
        for puesto, i in enumerate(indices, 1):
            segundo = actual["tiempos"][i]
            etiqueta = f"{puesto:02d} · {marca_tiempo(segundo)} · similitud {puntajes[i]:.4f}"
            galeria.append((actual["imagenes"][i], etiqueta))
            filas.append([puesto, marca_tiempo(segundo), round(segundo, 3), round(puntajes[i], 4)])
        primero = indices[0]
        detalle = f"Escena 01 · {marca_tiempo(actual['tiempos'][primero])} · Elige la duración y exporta este momento."
        segundos = time.perf_counter() - inicio
        resumen = (f"{len(indices)} candidatos · {len(actual['imagenes'])} fotogramas · "
                   f"video de {marca_tiempo(actual['duracion'])} · {DISPOSITIVO.upper()} · "
                   f"muestreo aprox. cada {max(INTERVALO, actual['duracion'] / MAX_FOTOGRAMAS):.2f} s"
                   + (" · fotogramas reutilizados" if reutilizado else ""))
        yield gr.skip(), galeria, filas, actual["imagenes"][primero], detalle, f"{segundos:.2f} s", resumen, None, "", actual
    except Exception as error:
        if validado:
            borrar_subida(archivo)
            borrar_estado(estado)
        mensaje = str(error) if isinstance(error, ValueError) else (
            "No se pudo completar el análisis. Comprueba la conexión para descargar "
            "el modelo y vuelve a cargar el video."
        )
        if not isinstance(error, ValueError):
            print(f"ClipQuest: fallo de {type(error).__name__}; no se registran videos ni consultas.")
        # Una consulta vacía o un permiso pendiente se pueden corregir sin
        # volver a subir el archivo. Un fallo de procesamiento sí lo descarta.
        entrada = None if validado else gr.skip()
        memoria = None if validado else gr.skip()
        yield entrada, [], [], None, "", "", f"No se completó la búsqueda: {mensaje}", None, "", memoria


def seleccionar(estado, evento: gr.SelectData):
    if not estado or not estado.get("indices"):
        return None, "Primero realiza una búsqueda.", estado, None, ""
    posicion = evento.index
    if isinstance(posicion, (list, tuple)):
        posicion = posicion[0]
    if not isinstance(posicion, int) or not 0 <= posicion < len(estado["indices"]):
        return (gr.skip(),) * 5
    actual = dict(estado)
    borrar_subida(actual.pop("clip_exportado", None))
    actual["seleccion"] = posicion
    i = actual["indices"][posicion]
    detalle = f"Escena {posicion + 1:02d} · {marca_tiempo(actual['tiempos'][i])} · Elige la duración y exporta este momento."
    return actual["imagenes"][i], detalle, actual, None, ""


def crear_clip(estado, duracion):
    """Exporta el candidato seleccionado usando el video, sin repetir inferencia."""
    if not estado or not estado.get("indices"):
        return None, "Primero busca y selecciona una escena.", estado
    actual = dict(estado)
    posicion = actual.get("seleccion", 0)
    try:
        i = actual["indices"][posicion]
        salida, inicio, fin = exportar_clip(
            actual["ruta"], actual["tiempos"][i], duracion,
            Path(os.environ["GRADIO_TEMP_DIR"]) / "recortes",
        )
    except ValueError as error:
        return None, str(error), actual
    borrar_subida(actual.get("clip_exportado"))
    actual["clip_exportado"] = str(salida)
    mensaje = (f"Escena {posicion + 1:02d} · {inicio:.2f}–{fin:.2f} s del video · "
               f"{fin - inicio:.2f} s. Reproduce el clip y usa el botón de descarga para guardar el MP4.")
    return str(salida), mensaje, actual


def crear_app():
    # Los ejemplos se conservan separados de las subidas temporales.
    publicos = [BASE / "assets" / "puente.svg"] + [
        BASE / "ejemplos" / ejemplo["archivo"] for ejemplo in EJEMPLOS
    ]
    gr.set_static_paths(paths=[ruta for ruta in publicos if ruta.is_file()])
    with gr.Blocks(title="ClipQuest · Buscador de escenas", delete_cache=(60, 900)) as demo:
        memoria = gr.State(value=None, time_to_live=900, delete_callback=borrar_estado)
        gr.HTML('''<header class="cq-header"><div class="cq-brand"><span class="cq-mark" aria-hidden="true"><i></i><i></i><i></i></span>ClipQuest</div><nav><span>BUSCADOR DE ESCENAS</span><span>Fortnite</span><span class="cq-badge">Prototipo académico</span></nav></header>''')
        gr.HTML('''<div class="cq-intro"><p class="cq-eyebrow">TU PARTIDA. EL MOMENTO EXACTO.</p><h1>Encuentra el momento de tu partida</h1><p>Carga tu grabación y describe lo que recuerdas. CLIP propone escenas para que tú las revises.</p></div>''')
        with gr.Row(equal_height=False, elem_id="buscador"):
            with gr.Column(scale=3, min_width=310, elem_classes="cq-panel"):
                gr.Markdown("### 01  Tu grabación de Fortnite\nSolo contenido propio o autorizado · Máximo 30 minutos · Hasta 2 GB")
                archivo = gr.File(label="Cargar grabación", file_types=sorted(EXTENSIONES), type="filepath")
                consulta = gr.Textbox(label="02  Describe la escena en inglés", placeholder="a player crossing a bridge", max_lines=2)
                gr.Markdown("Describe elementos visibles. CLIP analiza fotogramas; no escucha el audio ni reconoce toda una acción.", elem_classes="cq-muted")
                permiso = gr.Checkbox(label="Tengo permiso para procesar este video y revisé que no exponga datos personales.", value=False)
                boton = gr.Button("Buscar escenas →", variant="primary", elem_id="buscar")
                gr.Markdown("El procesamiento ocurre en la computadora que ejecuta esta app. En un Space, el archivo se carga a Hugging Face. No se publica automáticamente.", elem_classes="cq-muted")
            with gr.Column(scale=2, min_width=280):
                # La ilustración original de Figma acompaña la ayuda, nunca los resultados.
                gr.Image(value=str(BASE / "assets" / "puente.svg"), label="Ilustración del prototipo · No es un resultado", interactive=False, buttons=[], elem_id="ilustracion")
                with gr.Group(elem_classes="cq-panel"):
                    gr.Markdown("### Busca lo que recuerdas\nEncontrarás hasta cinco momentos con su tiempo y vista previa. Selecciona una miniatura y exporta el fragmento de video.\n\n**Modelo:** `openai/clip-vit-base-patch32`\n\nLa similitud ordena candidatos: **no es una probabilidad de acierto**. Tú eliges qué candidato recortar y su duración.")
        estado_txt = gr.Markdown("Listo para buscar. La primera consulta puede tardar más mientras se descarga CLIP.", elem_id="estado")
        with gr.Row(elem_id="cabecera-resultados"):
            gr.Markdown("## Elige la escena que buscabas\nHasta cinco candidatos, separados al menos seis segundos. También puede haber resultados irrelevantes.")
            tiempo = gr.Textbox(label="Tiempo de respuesta", interactive=False, scale=0, min_width=170)
        with gr.Row(equal_height=False, elem_id="fila-resultados"):
            with gr.Column(scale=2, min_width=280):
                galeria = gr.Gallery(label="Momentos ordenados por similitud", columns=1, rows=5, height=505, object_fit="contain", allow_preview=False, buttons=[], elem_id="resultados")
            with gr.Column(scale=3, min_width=310):
                preview = gr.Image(label="Vista previa seleccionada", interactive=False, type="pil", height=370, buttons=["fullscreen"])
                detalle = gr.Textbox(label="Momento en el video", interactive=False)
        tabla = gr.Dataframe(headers=["Puesto", "Tiempo mm:ss", "Segundo exacto", "Similitud coseno"], datatype=["number", "str", "number", "number"], interactive=False, label="Marcas de tiempo para tu edición", wrap=True, elem_id="tabla-resultados")
        with gr.Group(elem_classes="cq-panel", elem_id="zona-exportar"):
            gr.Markdown("### Exporta el momento seleccionado\nEl recorte se centra en la escena y se ajusta a los extremos del video. Revisa su contexto antes de usarlo.")
            with gr.Row():
                duracion_clip = gr.Slider(5, 30, value=10, step=1, label="Duración del clip en segundos")
                exportar = gr.Button("Exportar clip seleccionado", variant="primary")
            clip_video = gr.Video(label="Clip de video · MP4 descargable", interactive=False, buttons=["download"], elem_id="clip-exportado")
            info_clip = gr.Markdown()
        limpiar = gr.Button("Terminar y borrar la grabación de la sesión", variant="secondary")
        gr.Markdown("**Privacidad:** este botón elimina la grabación y el recorte de la caché de esta sesión y libera el estado de esta sesión. Los archivos temporales de Gradio caducan con su limpieza periódica (hasta 16 minutos). Si cierras la pestaña sin terminar, Gradio puede conservar el estado en memoria hasta una hora. No uses contenido sensible en esta demostración.", elem_classes="cq-muted")
        salidas = [archivo, galeria, tabla, preview, detalle, tiempo, estado_txt, clip_video, info_clip, memoria]
        boton.click(buscar, [archivo, consulta, permiso, memoria], salidas, concurrency_limit=1, concurrency_id="clip", api_name="buscar")
        galeria.select(seleccionar, [memoria], [preview, detalle, memoria, clip_video, info_clip], concurrency_id="clip", api_visibility="private")
        exportar.click(crear_clip, [memoria, duracion_clip], [clip_video, info_clip, memoria], concurrency_limit=1, concurrency_id="clip", api_name="exportar_clip")
        limpiar.click(terminar, [archivo, memoria], [archivo, consulta, permiso, galeria, tabla, preview, detalle, tiempo, estado_txt, clip_video, info_clip, memoria], concurrency_id="clip", api_visibility="private")
        # Evita mostrar resultados de un archivo anterior después de cambiarlo.
        archivo.upload(lambda: ([], [], None, "", "", False, "Archivo cargado. Escribe tu consulta y confirma el permiso para este video.", None, ""), outputs=[galeria, tabla, preview, detalle, tiempo, permiso, estado_txt, clip_video, info_clip], api_visibility="private")
        gr.Markdown("## Prueba con un clic\nCuatro extractos reales de Fortnite aportados por el equipo. Cada ejemplo carga un video de 90 segundos y su consulta. Revisa los candidatos para comprobar que correspondan a la escena.")
        disponibles = [e for e in EJEMPLOS if (BASE / "ejemplos" / e["archivo"]).is_file()]
        if disponibles:
            muestras = gr.Examples(
                examples=[[str(BASE / "ejemplos" / e["archivo"]), e["consulta"], True] for e in disponibles],
                inputs=[archivo, consulta, permiso], cache_examples=False,
                label="Ejemplos de Fortnite", elem_id="ejemplos",
                example_labels=[e["etiqueta"] + " · 90 s" for e in disponibles],
            )
            muestras.load_input_event.then(
                buscar, inputs=[archivo, consulta, permiso, memoria], outputs=salidas,
                concurrency_limit=1, concurrency_id="clip", api_visibility="private",
            )
        else:
            gr.Markdown("Agrega los clips autorizados y sus consultas en `ejemplos/catalogo.json`.")
        with gr.Accordion("Cómo funciona y qué falta evaluar", open=False):
            gr.Markdown("Se analizan como máximo 300 fotogramas: cada dos segundos en videos de hasta diez minutos y con un intervalo mayor en grabaciones largas (seis segundos en 30 minutos). Se obtienen los vectores de CLIP y se calcula su similitud coseno con la consulta. Se priorizan hasta cinco momentos separados seis segundos. Una escena muy breve puede quedar entre muestras. Los fotogramas y vectores se reutilizan para nuevas consultas al mismo archivo durante la sesión. El clip se genera con FFmpeg a partir del video original, con audio si existe; no se vuelve a ejecutar CLIP al exportar. El tiempo de búsqueda incluye validación, extracción, carga inicial del modelo e inferencia, pero no la subida al servidor.\n\nLa meta del proyecto sigue siendo **14 aciertos entre 20 consultas con referencia en Fortnite**. Todavía no hay resultados de esa evaluación. Los ejemplos de demostración y las pruebas técnicas no sustituyen esa medición.")
        gr.HTML('<footer class="cq-footer">ClipQuest · IN1050 · Grupo B · Equipo 1 · Ibero León · Otoño 2026</footer>')
    return demo


if __name__ == "__main__":
    if DISPOSITIVO == "cpu":
        torch.set_num_threads(min(8, os.cpu_count() or 1))
    tema = gr.themes.Base(font=["Arial", "sans-serif"], primary_hue="lime", neutral_hue="slate").set(
        body_background_fill="#090c0d", body_background_fill_dark="#090c0d",
        body_text_color="#f0f5eb", body_text_color_dark="#f0f5eb",
        block_background_fill="#0e1213", block_background_fill_dark="#0e1213",
        block_border_color="#2b3333", block_border_color_dark="#2b3333",
        input_background_fill="#151a1b", input_background_fill_dark="#151a1b",
        button_primary_background_fill="#c7f545", button_primary_background_fill_dark="#c7f545",
        button_primary_text_color="#090c0d", button_primary_text_color_dark="#090c0d",
    )
    crear_app().queue(max_size=10).launch(
        css=(BASE / "assets" / "css" / "estilos.css").read_text(encoding="utf-8"), theme=tema,
        max_file_size=MAX_BYTES, show_error=False, state_session_capacity=20,
    )
