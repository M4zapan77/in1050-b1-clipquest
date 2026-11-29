# ClipQuest · Buscador de escenas

Busca momentos de Fortnite con una descripción y descarga el fragmento que
quieras utilizar. La interfaz de Gradio recibe tu video, compara sus imágenes
con el texto mediante CLIP y muestra hasta cinco escenas candidatas.

## Ejecutar localmente

Desde la **raíz del repositorio**, con Python 3.11 y Git Bash de Windows:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python app/app.py
```

Abre en el navegador la URL que muestre la terminal, normalmente
`http://127.0.0.1:7860`. Mantén esa terminal abierta mientras usas ClipQuest.
La primera búsqueda descarga el modelo; después se reutiliza la caché.

La [guía paso a paso](../docs/uso-local.md) explica la descarga del proyecto,
PowerShell, el notebook y los errores habituales.

## Buscar y exportar

1. Carga un video propio o autorizado y escribe una descripción visual en inglés.
2. Confirma el permiso y pulsa **Buscar escenas**.
3. Revisa las miniaturas y selecciona el momento que buscabas.
4. Elige la duración y pulsa **Exportar clip seleccionado**.
5. Reproduce el resultado y utiliza la descarga del reproductor para guardar el MP4.

También puedes empezar con los [cuatro ejemplos de Fortnite](ejemplos/README.md).
Cada ejemplo carga una grabación de 90 segundos y su consulta con un clic.

## Entradas y resultados

| Elemento | Comportamiento |
| --- | --- |
| Grabación | MP4, MOV, MKV, WebM o AVI legible; hasta 30 minutos, 2 GB y resolución 4K |
| Consulta | Descripción breve en inglés de algo visible en la escena |
| Resultados | Hasta cinco candidatos con imagen, tiempo y similitud coseno |
| Recorte | MP4 de 5 a 30 segundos, centrado en el resultado y con audio si existe |
| Tiempo de búsqueda | Segundos con dos decimales; la exportación se realiza después |

Se analizan como máximo 300 fotogramas. El intervalo es de dos segundos hasta
diez minutos y de seis segundos en una grabación de 30 minutos. La búsqueda
puede omitir eventos breves o mostrar escenas irrelevantes. La similitud sirve
para ordenar candidatos; no representa una probabilidad de acierto.

El video se procesa en la computadora que ejecuta la aplicación. Usa el botón
de terminar para borrar la carga y el último recorte de la sesión. Los plazos
de limpieza y los archivos conservados se describen en la
[guía de privacidad](../docs/uso-local.md#privacidad-y-archivos).

## Organización

| Ruta | Contenido |
| --- | --- |
| `app.py` | Búsqueda con CLIP, interfaz Gradio y conexión de eventos |
| `clipquest_video.py` | Exportación del video, compartida con el notebook |
| `assets/css/` | Estilos de la interfaz |
| `assets/puente.svg` | Ilustración de ayuda |
| `ejemplos/` | Cuatro videos, consultas y procedencia |

[Ver la captura de la interfaz](../docs/img/clipquest.png).
