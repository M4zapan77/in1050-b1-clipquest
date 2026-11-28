---
title: ClipQuest
emoji: 🎬
colorFrom: green
colorTo: gray
sdk: gradio
sdk_version: 6.32.0
python_version: "3.12"
app_file: app.py
pinned: false
---

# ClipQuest · Buscador de escenas

Para creadores aficionados que editan sus grabaciones de Fortnite. Recibe un
video propio o autorizado de hasta 30 minutos y una descripción breve en
inglés. Compara fotogramas con `openai/clip-vit-base-patch32` y propone hasta
cinco marcas de tiempo con vistas previas para revisión humana. Permite elegir
un candidato, ajustar su duración (5–30 segundos) y descargar un clip MP4.

La similitud coseno no es una probabilidad. CLIP analiza imágenes individuales,
no el audio ni el contexto completo de una acción. El recorte se realiza al
pulsar **Exportar clip seleccionado**, sin repetir la inferencia. Se centra en
el momento encontrado y se ajusta al principio o final del video. Conserva el
audio si existe; los cuatro ejemplos del equipo no llevan audio.

![Ejecución local de ClipQuest con Fortnite, resultados de CLIP y un clip MP4](captura.png)

Se aceptan archivos de hasta 2 GB y se analizan como máximo 300 fotogramas.
El intervalo mínimo es de dos segundos; sube a seis en videos de 30 minutos.
La búsqueda puede omitir escenas más breves que ese intervalo.

## Ejecución local

Desde la raíz del repositorio, con Python 3.11 o 3.12:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r app/requirements-local.txt
python app/app.py
```

En macOS/Linux, activar con `source .venv/bin/activate`. En PowerShell se puede
usar directamente `.\.venv\Scripts\python.exe` sin activar el entorno.
La app abre en `http://127.0.0.1:7860`. La primera búsqueda descarga los pesos
de CLIP desde Hugging Face; las siguientes usan la caché local del modelo.

## Publicación posterior en Hugging Face

Crear un Space público con SDK Gradio, Python 3.12 y ZeroGPU o CPU. Copiar **el
contenido de esta carpeta** a la raíz del Space. Este README proporciona los
metadatos de Gradio. El `app.py` será el mismo en ambos repositorios.

`requirements.txt` es la receta del Space: no incluye Gradio ni spaces porque
los gestiona su SDK. `requirements-local.txt` incluye esas dependencias para la practica local y
conserva PyTorch 2.15 y Transformers 5.24 del entorno de desarrollo. La receta
del Space mantiene PyTorch 2.8 para ZeroGPU. `torch==2.8.0` está en la lista oficial de versiones
compatibles con ZeroGPU; comprobar esa lista si se cambia la versión.

No copiar `.venv/`, `.cache/`, grabaciones privadas ni credenciales. El Space
debe comprobarse en Running, con los cuatro ejemplos y desde una ventana privada.
La v1 incluye en GitHub los cuatro extractos de demostración. Revisar de nuevo
el material que se incluya al preparar el Space.
Esta documentación no afirma que el Space ya exista o esté publicado.

## Privacidad

Procesar un video en local lo mantiene en esa computadora. En un Space, el
archivo se carga al servidor de Hugging Face. Solo los pesos del modelo se
descargan del Hub; no se envían fotogramas a una API de inferencia.

No se crean registros de videos o consultas. Las miniaturas de resultados se
guardan en la caché temporal de Gradio para poder mostrarlas en el navegador.
El botón de terminar elimina la grabación y el último recorte de esa caché y libera el
estado de la sesión. Gradio limpia sus miniaturas cada 60 segundos cuando
tienen más de 900 segundos: la retención ordinaria máxima es de unos 16 minutos
mientras el proceso permanece funcionando. Si se cierra la pestaña sin pulsar
el botón, se depende de la caducidad periódica de archivos y Gradio puede
retener el estado en memoria hasta una hora para permitir reabrir la sesión.
Por eso se recomienda finalizar con el botón, que también libera ese estado.

La caché de pesos del modelo no contiene videos. Los cuatro ejemplos
preparados se conservan al terminar la sesión; los originales quedan fuera
del repositorio. Los clips exportados desde el notebook permanecen en
`clips_exportados/` hasta que el usuario decida borrarlos. No usar datos
sensibles en esta demostración académica ni prometer borrado seguro del disco.

## Estado de la evaluación

Los cuatro ejemplos incluidos son extractos reales de Fortnite de 90 segundos.
Se comprobó su inferencia en CPU. CLIP puede devolver candidatos irrelevantes,
incluso en primer lugar; revisarlos es parte del flujo. La meta de 14 aciertos
en 20 consultas sigue pendiente de evaluación con referencias anotadas.

Ver [la adaptación de la práctica](https://github.com/M4zapan77/in1050-b1-clipquest/blob/main/docs/practica-7.md)
en el repositorio del equipo después de integrar estos cambios.
