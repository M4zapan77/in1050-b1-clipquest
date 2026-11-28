# Práctica 7 aplicada a ClipQuest · v1

La práctica se adaptó al proyecto existente: video de Fortnite y consulta en
inglés como entradas, CLIP para buscar momentos y Gradio para revisarlos y
exportar un fragmento MP4. El ejemplo docente de MobileNet se usa como guía
de estructura, sin cambiar el modelo del proyecto. El PDF del examen guía la
preparación de `app/`; publicar el Space sigue pendiente.

| Actividad de la práctica | Adaptación |
| --- | --- |
| Recuperar el modelo anterior | `openai/clip-vit-base-patch32`, sin reentrenamiento |
| Función de inferencia | `buscar(archivo, consulta, permiso, estado)` |
| Entrada de imagen | Video de hasta 30 minutos/2 GB y descripción visual |
| Etiquetas con porcentajes | Hasta cinco candidatos con imagen, tiempo y similitud coseno |
| Interfaz Gradio | `gr.Blocks`, permiso, progreso, selección y tiempo de respuesta |
| Ejemplos ejecutables | Cuatro grabaciones reales de 90 segundos, disponibles con un clic |
| Resultado del proyecto | Selección de un momento y descarga de un clip MP4 |
| Evidencia | `app/captura.png`, con Fortnite y video exportado |
| Dependencias | Recetas separadas para local y Space |
| Ciclos de cambios y commits | Implementación v1 en un commit; las siguientes mejoras conservarán su historial real |

## Archivos preparados

```text
app/
  app.py                       Modelo, búsqueda y aplicación Gradio
  clipquest_video.py           Recorte H.264 con FFmpeg, compartido con notebook
  estilos.css                  Estilo basado en el Figma
  requirements.txt             Receta para Space; SDK aporta Gradio y spaces
  requirements-local.txt       Dependencias locales
  README.md                    Metadatos y preparación del Space
  captura.png                  Captura real de la app
  assets/puente.svg            Ilustración original del Figma, solo como ayuda
  ejemplos/
    fortnite_planeo.mp4         Cuatro extractos de 90 segundos
    fortnite_rio.mp4
    fortnite_barco.mp4
    fortnite_cofre.mp4
    catalogo.json              Origen, consulta y formato
    README.md                  Procedencia y límites de los ejemplos
notebooks/clipquest_modelo.ipynb
  Modelo paso a paso y exportación de uno o varios clips
tests/test_app.py             15 pruebas técnicas
```

## Ejecutar en la carpeta del equipo

El entorno existente está un nivel arriba del clon. En PowerShell:

```powershell
cd C:\Users\diego\Documents\ClipQuest
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe in1050-b1-clipquest\app\app.py
```

Abrir `http://127.0.0.1:7860`. La primera ejecución descarga los pesos de CLIP;
las siguientes reutilizan la caché. El video se procesa en esa computadora.
En un Space, se carga al servidor de Hugging Face. No se usa una API de
inferencia externa para procesar los fotogramas.

En otro clon, con Python 3.11 o 3.12, desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r app\requirements-local.txt
.\.venv\Scripts\python.exe app\app.py
```

La receta local conserva PyTorch 2.15 y Transformers 5.24 del entorno existente.
La receta del Space usa PyTorch 2.8 para ZeroGPU y recibe Gradio y spaces del
SDK. `imageio-ffmpeg` incluye FFmpeg para exportar MP4; no requiere instalar un
servicio ni generar nuevos videos de ejemplo.

## Usar la app

1. Cargar un video propio o autorizado de hasta 30 minutos y 2 GB.
2. Escribir una descripción visual breve en inglés y confirmar el permiso.
3. Pulsar **Buscar escenas** o elegir uno de los cuatro ejemplos incluidos.
4. Revisar hasta cinco candidatos y seleccionar una miniatura.
5. Ajustar la duración entre 5 y 30 segundos y pulsar **Exportar clip seleccionado**.
6. Reproducir el recorte y descargar el MP4 con el botón del reproductor.
7. Pulsar **Terminar y borrar la grabación de la sesión** al finalizar.

El recorte se centra en el tiempo encontrado y se desplaza cuando llega al
principio o final del video. Conserva el audio si la fuente lo tiene. Los
cuatro ejemplos se prepararon sin audio, a 960 × 540 y 10 fps. Sus marcas de
tiempo son relativas al extracto de 90 segundos, no al MKV completo.

Una segunda consulta al mismo archivo reutiliza sus fotogramas y vectores.
Cambiar de candidato o exportar el clip no ejecuta de nuevo CLIP. Cambiar la
consulta borra de la vista el recorte anterior para evitar confundir resultados.

## Usar el notebook

Abrir `C:\Users\diego\Documents\ClipQuest\prueba.ipynb` y seleccionar el kernel
`.venv` de esa carpeta. La copia del repositorio es
`notebooks/clipquest_modelo.ipynb`. Ejecutar las celdas en orden:
selección de ejemplo, carga de CLIP, extracción, comparación y revisión.

En **7. Exportar los clips de video**:

```python
PUESTOS_A_EXPORTAR = [1]  # Puede ser [1, 2, 3, 4, 5].
DURACION_CLIP = 10       # Entre 1 y 60 segundos.
```

La celda muestra un reproductor y un enlace para cada MP4; guarda los archivos
en `clips_exportados/` de la carpeta de ejecución. Permanecen allí al cerrar
el cuaderno. Si CLIP ya está cargado y se obtuvieron los candidatos, basta
ejecutar esta celda para exportarlos. No requiere volver a ejecutar la inferencia.
Antes de versionar el notebook, revisar sus salidas y actualizar su copia del
repositorio si se hicieron cambios en `prueba.ipynb`.

## Cómo explicar el código

- `validar_entrada`: permiso, existencia, formato, tamaño y consulta.
- `extraer_fotogramas`: duración máxima de 1800 segundos, resolución máxima 4K,
  muestreo de hasta 300 imágenes (cada dos segundos hasta diez minutos; cada seis
  en un video de 30 minutos) y conservación de sus marcas de tiempo.
- `cargar_modelo`: una copia del procesador y del modelo durante el proceso.
- `comparar_con_clip`: lotes de ocho imágenes y similitud coseno entre vectores
  normalizados de imagen y texto. `@spaces.GPU` permite usar ZeroGPU.
- `ordenar_resultados`: hasta cinco momentos separados al menos seis segundos.
- `buscar`: coordina el flujo y mide la búsqueda; no cuenta la transferencia
  del archivo ni la exportación posterior.
- `seleccionar` y `crear_clip`: conservan el candidato elegido y exportan su video.
- `exportar_clip`, en `clipquest_video.py`: ajusta el intervalo, codifica H.264
  y audio AAC si existe, y devuelve la ruta del MP4.
- `terminar`: borra la carga y el recorte temporal y libera el estado de sesión.

La similitud coseno **no es una probabilidad de acierto**. CLIP compara imágenes
individuales; una acción breve puede quedar entre muestras y la primera
sugerencia puede ser incorrecta. La búsqueda de descenso, por ejemplo, también
recupera el barco y el mapa. El usuario revisa el contexto antes de exportar.

## Verificación realizada

El 28 de noviembre de 2026 se comprobó:

- **15 pruebas técnicas aprobadas**: entradas inválidas, permiso, duración de
  1800/1801 segundos, muestreo máximo de 300 imágenes, archivos dañados, tiempos, ranking, caché y limpieza;
  recortes MP4 reproducibles, ajuste en los extremos y exportación del candidato elegido.
- Ejecución completa del notebook, incluida una exportación MP4 de diez segundos.
- Inferencia real en CPU con los cuatro extractos, 45 fotogramas por video.
- En Chrome: reproducción y descarga del MP4; segundo candidato exportado con
  su intervalo correcto; nueva consulta con vectores reutilizados; limpieza,
  repetición del ejemplo y reinicio del permiso al subir otro archivo.
- Vista móvil de 390 px con resultados y video, sin desbordamiento horizontal
  ni errores de JavaScript. Captura de escritorio en `app/captura.png`.

Para ejecutar las pruebas desde el clon con el entorno de la carpeta superior:

```powershell
..\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas técnicas sustituyen la inferencia cuando verifican el flujo; no
miden precisión. Las cuatro consultas de demostración tampoco sustituyen las
20 consultas con intervalos de referencia anotados previamente. La meta de
14/20, la comparación con búsqueda manual y la medición de memoria siguen
pendientes. El límite de 30 minutos y el muestreo se verificaron con un video de control;
la velocidad y relevancia con una partida completa de 30 minutos deben medirse
con material real. ZeroGPU y el despliegue también deben probarse en el Space.

## Datos, contribuciones y publicación pendiente

Los MKV originales quedan fuera del clon. Solo los cuatro extractos preparados
son excepciones en `.gitignore`; los recortes del notebook, pesos, credenciales
y cachés se ignoran. Los extractos tienen zonas del HUD cubiertas y no llevan
audio y forman parte de la implementación v1 solicitada por el equipo.

El botón de terminar conserva los ejemplos y borra solo archivos dentro de
la caché temporal. Gradio limpia sus miniaturas periódicamente, en unos 16
minutos mientras funciona el proceso. Si se cierra la pestaña sin terminar,
puede retener el estado en memoria hasta una hora. No se promete borrado
seguro de disco ni eliminación inmediata de todas las copias.

Esta implementación se guarda como una v1 en un único commit. Cada integrante
debe revisar, explicar y guardar sus siguientes contribuciones desde su propia
cuenta. La consigna pide al menos cuatro commits reales para la práctica; el
commit de la v1 no cubre por sí solo ese requisito.

Para el examen falta publicar **el contenido de `app/`** en la raíz de un Space
Gradio, comprobar `Running`, los cuatro ejemplos, exportación y descarga,
una ventana privada y el celular; incorporar la URL real al README y verificar
que `app/app.py` coincida con el archivo publicado. Revisar también los commits
propios y las mediciones del proyecto.

Según el PDF del examen: entrega el **30 de noviembre de 2026 a las 23:59**,
demostración el **1 de diciembre** y disponibilidad pública hasta el **3 de diciembre**.
Las instrucciones de los PDFs se adaptaron al pedido; no autorizan por sí
mismas publicaciones, cuentas o uso de credenciales.

## Referencias

- [Repositorio del equipo](https://github.com/M4zapan77/in1050-b1-clipquest), base `c142506`.
- [Figma: buscador](https://www.figma.com/design/qiG3Wtl6oVHMrUhBiJyAxd/ClipQuest?node-id=22-41)
  y resultados `22:69`, como referencia de estilo y flujo.
- [CLIP en Transformers](https://huggingface.co/docs/transformers/en/model_doc/clip).
- [Model Card de CLIP](https://huggingface.co/openai/clip-vit-base-patch32).
- [Gradio Video](https://www.gradio.app/docs/gradio/video).
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg).
- [ZeroGPU](https://huggingface.co/docs/hub/spaces-zerogpu).
- PDFs aportados: `in1050-13-practica-7-alumnos.pdf` e
  `in1050-p3-examen-proyecto-en-space.pdf`.
