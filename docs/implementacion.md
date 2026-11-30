# Implementación y validación de ClipQuest

ClipQuest transforma una descripción visual y una grabación de Fortnite en
momentos candidatos que el usuario puede revisar y exportar como video.
La interfaz utiliza Gradio y la búsqueda utiliza CLIP ViT-B/32.

## Estructura del repositorio

```text
README.md                         Presentación y primeros pasos
requirements.txt                  Dependencias para ejecución local
app/
  app.py                          Búsqueda, interfaz y eventos
  requirements.txt                Dependencias del Space
  clipquest_video.py               Exportación MP4 compartida con el notebook
  README.md                       Descripción de la aplicación
  assets/
    css/estilos.css                Estilos
    puente.svg                    Ilustración de ayuda
  ejemplos/                       Cuatro videos, catálogo y documentación
docs/
  instalacion.md                  Instalación y uso paso a paso
  implementacion.md               Componentes, validación y límites
  investigacion.md                Problema, alternativas y selección del modelo
  in1050-b1-documento-final.pdf    Documento técnico del proyecto
  img/                            Capturas y figuras de la documentación
equipo/                           Fichas de Diego y César
notebooks/clipquest_modelo.ipynb   Modelo y exportación paso a paso
tests/test_app.py                  Pruebas técnicas
```

Los estilos y las imágenes forman parte de los recursos del producto y se
conservan en Git. `.gitignore` excluye entornos, pesos, cachés, credenciales,
grabaciones privadas y los recortes generados desde el notebook.

## Flujo de búsqueda

1. Se valida el permiso, archivo, tamaño, formato y consulta.
2. OpenCV comprueba duración y resolución y obtiene como máximo 300 imágenes.
3. CLIP calcula vectores de imagen y texto y su similitud coseno.
4. Se ordenan hasta cinco candidatos separados al menos seis segundos.
5. El usuario selecciona una escena, elige la duración y exporta el MP4.

El intervalo de muestreo es de dos segundos hasta diez minutos y aumenta
hasta seis segundos en una grabación de 30 minutos. Cada imagen conserva su
tiempo para localizarla y recortar el archivo original.

El modelo se carga una sola vez por proceso. Los fotogramas y vectores se
reutilizan para nuevas consultas al mismo archivo dentro de la sesión.
La selección y la exportación no ejecutan de nuevo la inferencia.

## Componentes

| Función | Responsabilidad |
| --- | --- |
| `validar_entrada` | Permiso, existencia, formato, tamaño y consulta |
| `extraer_fotogramas` | Duración, resolución, muestreo y marcas de tiempo |
| `cargar_modelo` | Carga del procesador y los pesos de CLIP |
| `comparar_con_clip` | Comparación en lotes de ocho imágenes |
| `ordenar_resultados` | Ranking y separación temporal de candidatos |
| `seleccionar` | Cambio del candidato que se revisa y exporta |
| `crear_clip` | Conexión entre el candidato de la sesión y el exportador |
| `exportar_clip` | Recorte H.264 y audio AAC si existe, mediante FFmpeg |
| `terminar` | Limpieza de entrada, recorte y estado de sesión |
| `crear_app` | Componentes de Gradio y conexión de eventos |

La ejecución utiliza CPU o CUDA si está disponible. `imageio-ffmpeg` incluye
FFmpeg para exportar MP4. Las versiones de las dependencias están fijadas en
`requirements.txt`; la instalación y el notebook se explican en
[uso local](instalacion.md).

La receta del Space se conserva en `app/requirements.txt`, con PyTorch 2.13.0.
Gradio lo proporciona el SDK del Space. Para ejecutar la app en una computadora
se utiliza el `requirements.txt` de la raíz, que también incluye Gradio y spaces.

## Validación técnica

La aplicación cuenta con **15 pruebas técnicas**. Desde la raíz del repositorio,
con el entorno activado:

```bash
python -m unittest discover -s tests -v
```

Cubren entradas inválidas, permiso, archivos dañados, duración de 1800 y 1801
segundos, muestreo acotado, tiempos, ranking, caché y limpieza. También comprueban
recortes MP4 reproducibles, ajuste en los extremos y exportación del candidato
elegido sin repetir la inferencia.

La inferencia real se comprobó en CPU con los cuatro extractos de Fortnite,
45 fotogramas por archivo. El notebook se ejecutó hasta generar un MP4. En el
navegador se verificaron reproducción y descarga, cambio de candidato,
reutilización de vectores, limpieza y reinicio del permiso al cargar otro
archivo. La vista de 390 px se revisó sin desbordamiento horizontal.

## Límites del producto

- Las pruebas técnicas verifican el funcionamiento y no equivalen a una medición de precisión en Fortnite.
- Las cuatro consultas de ejemplo demuestran el flujo y pueden devolver resultados irrelevantes.
- CLIP compara imágenes individuales; no escucha el audio ni interpreta una acción completa.
- El muestreo puede omitir eventos breves. La separación temporal puede descartar escenas cercanas.
- El límite de 30 minutos se verificó con un video de control; el tiempo de procesamiento depende del video y del equipo.
- La similitud coseno ordena candidatos y no representa una probabilidad de acierto.

## Datos y privacidad

Los cuatro ejemplos son extractos de 90 segundos, sin audio y con zonas del
HUD cubiertas. El [catálogo de ejemplos](../app/ejemplos/README.md) documenta
origen, intervalo, consulta y formato. Las grabaciones originales permanecen
fuera del repositorio.

El botón de terminar solo elimina archivos de la caché de la aplicación.
Los ejemplos, originales y recortes guardados por el usuario se conservan.
Los plazos de Gradio y sus límites están en la
[guía de uso local](instalacion.md#privacidad-y-archivos).

## Referencias

- [CLIP en Transformers](https://huggingface.co/docs/transformers/en/model_doc/clip).
- [Model Card de CLIP ViT-B/32](https://huggingface.co/openai/clip-vit-base-patch32).
- [Gradio Video](https://www.gradio.app/docs/gradio/video).
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg).
