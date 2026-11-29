# ClipQuest · v1

Encuentra momentos de tus partidas de Fortnite a partir de una descripción.
ClipQuest analiza tu grabación con CLIP, muestra escenas candidatas y permite
reproducir y descargar el fragmento que elijas como un archivo MP4.

La aplicación utiliza Gradio y funciona localmente desde el navegador.

**Versión en línea:** [Abrir ClipQuest](https://huggingface.co/spaces/mazapan77/ClipQuest).

## Qué puedes hacer

- Cargar una grabación propia o autorizada de hasta **30 minutos y 2 GB**.
- Buscar elementos visibles mediante una descripción breve **en inglés**.
- Revisar hasta cinco resultados con imagen, similitud y marca de tiempo.
- Elegir una escena y exportar un clip de **5 a 30 segundos** con audio si existe.
- Probar cuatro ejemplos de Fortnite incluidos, con un clic.

## Instalación en Windows con Git Bash

### 1. Comprueba los requisitos

Necesitas **Git** y **Python 3.11** instalados. La versión comprobada del proyecto
es Python **3.11.9**. Durante la instalación de Python, activa la opción para
agregarlo al PATH.

Abre **Git Bash** y ejecuta:

```bash
git --version
python --version
```

Ambos comandos deben mostrar una versión. Si aparece `command not found`,
instala la herramienta correspondiente y vuelve a abrir Git Bash.

### 2. Descarga el proyecto

```bash
git clone https://github.com/M4zapan77/in1050-b1-clipquest.git
cd in1050-b1-clipquest
```

Los comandos siguientes se ejecutan dentro de esa carpeta, donde están
`README.md` y `requirements.txt`. Si ya tienes el repositorio, abre Git Bash
dentro de su carpeta y continúa en el paso 3.

### 3. Crea y activa el entorno

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Al activarlo aparecerá `(.venv)` al comienzo de la línea de la terminal.

### 4. Instala las dependencias

```bash
python -m pip install -r requirements.txt
```

Espera a que termine la instalación. Necesitas conexión a internet y espacio
para las bibliotecas y los pesos del modelo.

### 5. Inicia ClipQuest

```bash
python app/app.py
```

Deja la terminal abierta. Mostrará una dirección como:

```text
Running on local URL: http://127.0.0.1:7860
```

Abre esa dirección en el navegador de **la misma computadora**. Si la terminal
muestra otro puerto, utiliza la dirección que indique.

### 6. Busca y descarga tu clip

1. Carga una grabación o pulsa uno de los cuatro ejemplos incluidos.
2. Escribe una descripción en inglés, como `a golden treasure chest in a video game`.
3. Confirma que tienes permiso para procesar el video.
4. Pulsa **Buscar escenas** y revisa los resultados.
5. Selecciona una miniatura y ajusta la duración del recorte.
6. Pulsa **Exportar clip seleccionado**, reproduce el resultado y descarga el MP4.
7. Usa **Terminar y borrar la grabación de la sesión** cuando acabes.

La primera búsqueda descarga CLIP y puede tardar más. Las siguientes utilizan
la caché del modelo. El tiempo de búsqueda aparece junto a los resultados.

### 7. Cierra la aplicación

En Git Bash, pulsa **Ctrl + C**. Después puedes salir del entorno con:

```bash
deactivate
```

Para volver a abrir ClipQuest otro día, entra a la carpeta del repositorio y ejecuta:

```bash
source .venv/Scripts/activate
python app/app.py
```

Si necesitas PowerShell o resolver un error, consulta la [guía de uso local](docs/uso-local.md).

## Modelo y funcionamiento

ClipQuest utiliza [`openai/clip-vit-base-patch32`](https://huggingface.co/openai/clip-vit-base-patch32),
un modelo de aproximadamente 151.28 millones de parámetros con licencia MIT.
Compara imágenes del video con la descripción y ordena los momentos por
similitud. La puntuación **no es una probabilidad de acierto**.

Se analizan como máximo 300 fotogramas: uno cada dos segundos hasta diez
minutos y uno cada seis segundos en una grabación de 30 minutos. Los eventos
más breves pueden quedar entre muestras. CLIP analiza imágenes; no interpreta
el audio ni todo el contexto de una acción. Revisa el momento antes de usarlo.

El recorte se centra en el resultado elegido y se ajusta a los extremos de la
grabación. Una nueva consulta sobre el mismo archivo reutiliza sus fotogramas
y vectores; exportar el clip no requiere repetir la inferencia.

## Privacidad

Usa grabaciones propias o autorizadas y revisa los nombres, conversaciones y
otros datos personales que puedan aparecer. El video se procesa en la
computadora donde ejecutas ClipQuest. Los pesos del modelo se descargan, pero
los fotogramas no se envían a una API de inferencia.

Al usar la versión en línea, la grabación se carga al servidor que ejecuta la
aplicación. Revisa los permisos y los datos visibles antes de subirla.

El botón de terminar elimina la carga y el último recorte temporal de la sesión.
Gradio limpia periódicamente las miniaturas; consulta sus plazos y límites en
la [guía de uso local](docs/uso-local.md#privacidad-y-archivos).

## Documentación y archivos

| Recurso | Contenido |
| --- | --- |
| [Aplicación](app/README.md) | Entradas, resultados y recursos de la interfaz |
| [Guía de uso local](docs/uso-local.md) | Instalación, apertura, notebook y solución de errores |
| [Implementación y validación](docs/implementacion.md) | Componentes, pruebas y límites del producto |
| [Ejemplos](app/ejemplos/README.md) | Cuatro videos de Fortnite, consultas y procedencia |
| [Notebook del modelo](notebooks/clipquest_modelo.ipynb) | Modelo paso a paso y exportación de clips |
| [Investigación](docs/investigacion.md) | Problema, alternativas y selección del modelo |
| [Captura de la interfaz](docs/img/clipquest.png) | Búsqueda de un cofre y exportación MP4 |

## Equipo

| Integrante | Participación |
| --- | --- |
| [Diego Isaac Rico Hernández](equipo/diego.md) | Documentación e investigación del producto |
| [César Iván Macías Anguiano](equipo/cesar.md) | Investigación de la problemática y alternativas |

## Cambios respecto a la fase 1

- Se delimitó el uso a creadores que editan sus grabaciones de Fortnite.
- Se definió la búsqueda mediante descripciones visuales en inglés.
- Se establecieron las marcas de tiempo y las vistas previas como base para elegir escenas.

## Cambios respecto a la fase 2 y producto final

- El flujo diseñado se convirtió en una aplicación local con Gradio.
- Se integró CLIP para buscar escenas dentro de grabaciones de hasta 30 minutos.
- Se añadieron selección de resultados, tiempo de respuesta y exportación MP4.
- Se incorporaron cuatro ejemplos reales y un notebook que comparte las funciones de la app.
- Se implementaron el permiso de procesamiento y la limpieza de archivos temporales.

## Referencias

- OpenAI. [Model Card de CLIP ViT-B/32](https://huggingface.co/openai/clip-vit-base-patch32): alcance y limitaciones.
- OpenAI. [Configuración del modelo](https://huggingface.co/openai/clip-vit-base-patch32/blob/main/config.json).
- OpenAI. [Licencia MIT de CLIP](https://github.com/openai/CLIP/blob/main/LICENSE).
- Radford, A. et al. (2021). [Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020).
