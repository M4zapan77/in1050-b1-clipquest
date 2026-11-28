# ClipQuest · v1

ClipQuest busca ayudar a **creadores aficionados de contenido de Fortnite que editan sus propias grabaciones** a localizar escenas mediante una descripción breve. La app de Gradio recibe un video de hasta 30 minutos y una consulta en inglés, propone momentos con vistas previas y permite exportar el candidato elegido como un clip MP4. Se incluyeron cuatro extractos reales de Fortnite de 90 segundos aportados por el equipo y se comprobó su ejecución con CLIP en CPU. La evaluación formal de 20 consultas sigue pendiente.

## La app

La adaptación de la práctica 7 está en [app/app.py](app/app.py): una aplicación
Gradio con CLIP, carga de video de hasta 30 minutos y 2 GB, consulta en inglés,
hasta cinco candidatos con vistas previas y marcas de tiempo, selección de
miniaturas, tiempo de respuesta y exportación de clips de 5 a 30 segundos. Su estilo parte del
[prototipo de Figma](https://www.figma.com/design/qiG3Wtl6oVHMrUhBiJyAxd/ClipQuest?node-id=22-41).

El muestreo se limita a 300 fotogramas: cada dos segundos hasta diez minutos;
cada seis segundos en una grabación de 30 minutos. El intervalo aparece junto
a los resultados. Las escenas más breves pueden quedar entre muestras.

**Space de Hugging Face:** pendiente de publicación. Agregar aquí su URL real
después de comprobarlo en Running; la app local y la publicación son entregas
distintas.

Con Python 3.11 o 3.12, desde la raíz del repositorio, en Git Bash de Windows:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r app/requirements-local.txt
python app/app.py
```

En PowerShell, sin activar el entorno:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r app\requirements-local.txt
.\.venv\Scripts\python.exe app\app.py
```

Abrir `http://127.0.0.1:7860`. La primera búsqueda descarga CLIP; requiere
internet. La receta local usa las versiones del modelo del entorno existente; la del
Space fija versiones compatibles con ZeroGPU y recibe Gradio y spaces del SDK. Los cuatro
ejemplos reales ya están preparados a 960 × 540, 10 fps y sin audio, con zonas
del HUD cubiertas. Los originales se conservan fuera del repositorio. La
v1 incluye estos extractos de demostración; no incluye las grabaciones completas.

La app pide permiso para procesar la grabación, aclara que la similitud no es
una probabilidad y permite borrar la grabación de la sesión. Las miniaturas
temporales de Gradio caducan en unos 16 minutos mientras la app está en ejecución.
En un Space, el archivo se carga al servidor de Hugging Face.

Ver [la guía de la práctica 7](docs/practica-7.md),
[las entradas de ejemplo](app/ejemplos/README.md) y
[la preparación del Space](app/README.md).

Evidencia local con una grabación de Fortnite, resultados de CLIP y un clip exportado:

![ClipQuest en Gradio con búsqueda de un cofre y exportación de un clip MP4](app/captura.png)

Validación local: 15 pruebas técnicas aprobadas, cuatro ejemplos ejecutados con
el modelo real en CPU y notebook completo ejecutado con un recorte MP4. La
reproducción, descarga y selección se comprueban además desde el navegador.
Estas verificaciones no equivalen a la evaluación de 20 consultas de Fortnite.

## Notebook del modelo

[clipquest_modelo.ipynb](notebooks/clipquest_modelo.ipynb) muestra el modelo paso
por paso usando las funciones de la app y exporta clips de video. En la carpeta local ClipQuest tambien
esta disponible como `prueba.ipynb`, junto al entorno `.venv`.

Selecciona ese kernel y ejecuta las celdas en orden. Puedes elegir uno de los cuatro
ejemplos con `INDICE_EJEMPLO` o indicar tu propia ruta y consulta en inglés.
En **7. Exportar los clips de video**, ajusta `PUESTOS_A_EXPORTAR` y
`DURACION_CLIP`: muestra los videos y guarda los MP4 en `clips_exportados/`.
Por defecto exporta el primer candidato de diez segundos. No vuelve a ejecutar CLIP.

Si estas en la carpeta local ClipQuest, que contiene el entorno y el clon:

```powershell
.\.venv\Scripts\python.exe in1050-b1-clipquest\app\app.py
```

## Equipo

Herramientas de Procesamiento para IA · Grupo B · Equipo 1 · Ibero León · Otoño 2026

| Integrante | Papel en el proyecto |
| --- | --- |
| Diego Isaac Rico Hernández | Responsable del README y apoyo en la investigación de la problemática |
| César Iván Macías Anguiano | Investigación de la problemática |
| Ernesto Tehuintle Ramírez | Investigación de la problemática |
| Sebastián Guerrero Ambriz | Investigación de la problemática |


## Problemática

Para preparar clips de Fortnite, un creador debe localizar escenas dentro de sus grabaciones y revisar si corresponden a lo que quiere mostrar. Cuando recuerda una característica visual de la escena, pero no el momento en que ocurrió, necesita recorrer el video hasta encontrarla. ClipQuest propone una búsqueda por descripción que devuelva momentos candidatos y facilite esa revisión. El posible ahorro de tiempo y la relevancia de los resultados deberán comprobarse con grabaciones y consultas de prueba.

[Investigación de la problemática](docs/investigacion.md)

## Caso de uso

**Usuario:** creador aficionado que graba sus partidas de Fortnite y edita su propio contenido.

1. El usuario proporciona una grabación propia o autorizada de hasta 30 minutos.
2. Escribe una descripción breve en inglés de un elemento o una situación visible que quiere encontrar.
3. El sistema extrae fotogramas con sus marcas de tiempo y los compara con la descripción.
4. El usuario recibe momentos ordenados por similitud, acompañados de una vista previa y su tiempo dentro del video.
5. Selecciona un candidato, elige la duración y descarga el clip MP4 para su edición.

La primera versión se evaluará con un conjunto acotado de búsquedas visuales en Fortnite. El criterio de utilidad será encontrar escenas relacionadas con la consulta y facilitar su localización; la selección final del clip corresponde al creador.

Aunque la necesidad puede surgir en grabaciones largas, el prototipo recibirá fragmentos de hasta 30 minutos preparados previamente por el usuario. Se medirá la búsqueda dentro de cada fragmento y se registrará aparte el tiempo de preparación. La propuesta de evaluación consiste en realizar 20 consultas con escenas de referencia y recuperar una escena válida entre los primeros cinco resultados en al menos 14 casos (70 %); todavía no se han obtenido esas mediciones.

## Modelo

| Dato | Descripción |
| --- | --- |
| Identificador | [`openai/clip-vit-base-patch32`](https://huggingface.co/openai/clip-vit-base-patch32) |
| Tarea en Hugging Face | `zero-shot-image-classification` |
| Aplicación en ClipQuest | Comparación entre una descripción de texto y los fotogramas extraídos de un video |
| Número de parámetros | Aproximadamente 151.28 millones |
| Licencia | MIT, según el [repositorio oficial de CLIP](https://github.com/openai/CLIP/blob/main/LICENSE) |
| Limitación textual de la Model Card | "CLIP currently struggles with respect to certain tasks such as fine grained classification and counting objects." |

La limitación se encuentra en la sección [Limitations de la Model Card](https://huggingface.co/openai/clip-vit-base-patch32#limitations). CLIP relaciona imágenes y texto; en este proyecto se aplicará a fotogramas individuales. El manejo del video, la conservación de tiempos y la presentación de resultados serán funciones de la aplicación. Las consultas iniciales serán en inglés, conforme al idioma de entrenamiento y evaluación indicado en la Model Card.

Captura de la Model Card consultada durante la Fase 1:

![Model Card de openai/clip-vit-base-patch32 en Hugging Face](docs/img/captura-model-card.png)

## Cómo funciona

```mermaid
flowchart TD
    A[/Video de hasta 30 minutos/]
    B[/Descripción breve en inglés/]
    C{¿El video es válido?}
    D[Extraer fotogramas y sus tiempos]
    E["CLIP: openai/clip-vit-base-patch32"]
    F[Ordenar fotogramas por similitud]
    G[/Vistas previas y marcas de tiempo/]
    H[El creador selecciona una escena y su duración]
    I[/Clip MP4 reproducible y descargable/]

    A --> C
    C -->|No| A
    C -->|Sí| D
    D -->|Fotogramas| E
    B -->|Consulta| E
    E --> F
    F --> G
    G --> H
    H --> I
```

## Infraestructura

La Fase 2 propuso **Colab con GPU**, siguiendo la viabilidad explorada en la
Fase 1. En la Fase 3, la app de Gradio ya se ejecutó localmente con CPU y
procesa los fotogramas en lotes de ocho. El código también contempla CUDA y
el decorador de ZeroGPU para la publicación posterior; esos entornos aún
deben probarse. La ejecución local usa FP32; la siguiente estimación de FP16
se conserva como referencia teórica de la investigación.

Con el valor aproximado de 151.28 millones de parámetros y dos bytes por parámetro en FP16, la memoria de los pesos se estima así:

$$
\begin{aligned}
M_{\text{pesos, FP16}} &= 151{,}280{,}000 \times 2\ \text{bytes} \\
&= 302{,}560{,}000\ \text{bytes} \\
&\approx 0.303\ \text{GB}
\end{aligned}
$$

Esta estimación cubre únicamente los pesos del modelo. Los fotogramas, las activaciones y las librerías requieren memoria adicional. En el Parcial III se medirán el consumo real y el tiempo de procesamiento; la GPU disponible en una sesión de Colab puede variar.

La siguiente captura de la Fase 1 muestra una Tesla T4 con 15,360 MiB de VRAM total en la sesión utilizada entonces:

![GPU Tesla T4 y memoria total observadas en Colab durante la Fase 1](docs/img/captura-gpu-colab.png)

## Riesgo ético

El riesgo principal es exponer conversaciones, nombres de usuario u otros datos personales presentes en las grabaciones. Se utilizarán videos propios o autorizados, se ocultarán los datos sensibles y las grabaciones originales quedarán fuera del repositorio público. La v1 incluye cuatro extractos de demostración sin audio y con zonas de nombres y avisos cubiertas. En la aplicación se deberá limitar la conservación de archivos temporales al tiempo necesario para la búsqueda.

Los resultados también pueden ser poco relevantes o favorecer elementos visuales que CLIP reconoce mejor. Se presentarán como sugerencias para revisión del creador y se comprobarán con ejemplos de Fortnite. La puntuación de similitud servirá para ordenar resultados y no se interpretará como una probabilidad de acierto.

## Cambios respecto a la Fase 1

- **Público delimitado:** la propuesta se concentra en creadores aficionados que editan sus propias grabaciones de Fortnite, en lugar de abarcar jugadores con necesidades diferentes.
- **Necesidad concreta:** localizar escenas a partir de una descripción para facilitar la preparación de clips.
- **Alcance inicial acotado:** Fortnite, videos de hasta 30 minutos y consultas visuales en inglés.
- **Resultado definido:** marcas de tiempo y vistas previas que el creador revisa antes de seleccionar un fragmento.
- **Separación de la idea de antitrampas:** la detección de cheats mencionada en la Fase 1 queda fuera de esta versión. El sistema se orientará a la búsqueda de escenas para contenido.
- **Evaluación prevista:** medir la relevancia de los momentos propuestos y el tiempo de localización frente a una revisión manual, sin afirmar resultados que todavía no se han probado.

## Siguientes pasos

- [x] Incorporar cuatro extractos de Fortnite de 90 segundos aportados por el equipo.
- [ ] Definir un conjunto de consultas visuales y anotar los momentos que corresponden a cada una.
- [x] Implementar la carga y validación de videos de hasta 30 minutos.
- [x] Extraer fotogramas conservando sus marcas de tiempo.
- [x] Integrar CLIP para comparar los fotogramas con las descripciones en inglés.
- [x] Mostrar resultados ordenados con sus vistas previas y tiempos.
- [x] Exportar y descargar un clip MP4 de la escena seleccionada desde la app y el notebook.
- [ ] Evaluar 20 búsquedas con escenas de referencia y comprobar la meta propuesta de al menos 14 aciertos entre los primeros cinco resultados.
- [ ] Comparar el tiempo de búsqueda con una revisión manual y medir el uso de memoria.
- [x] Implementar permiso de procesamiento, revisión humana y limpieza de temporales con sus límites documentados.
- [ ] Documentar los resultados, las limitaciones y la demostración del proyecto.

## Referencias

- OpenAI. [Model Card de openai/clip-vit-base-patch32](https://huggingface.co/openai/clip-vit-base-patch32). Arquitectura, tarea, idioma de uso y limitaciones del modelo.
- OpenAI. [Configuración de CLIP ViT-B/32 en Hugging Face](https://huggingface.co/openai/clip-vit-base-patch32/blob/main/config.json). Configuración de los codificadores de texto e imagen.
- OpenAI. [Licencia MIT del repositorio oficial de CLIP](https://github.com/openai/CLIP/blob/main/LICENSE).
- Radford, A. et al. (2021). [Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020). Artículo original de CLIP.
