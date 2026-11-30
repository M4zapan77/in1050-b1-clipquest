# ClipQuest

Encuentra momentos de tus partidas de Fortnite a partir de una descripción.
ClipQuest analiza tu grabación con CLIP, muestra escenas candidatas y permite
reproducir y descargar el fragmento que elijas como un archivo MP4.

La aplicación utiliza Gradio y funciona localmente desde el navegador.

## La app

[Abrir ClipQuest](https://huggingface.co/spaces/mazapan77/ClipQuest) ·
[Guía de instalación](docs/instalacion.md) ·
[Documento técnico](docs/in1050-b1-documento-final.pdf)

![ClipQuest en el Space: candidatos, tiempo de búsqueda y vista previa de un cofre.](docs/img/clipquest-space.jpg)

<details>
<summary>Ejecutar en tu computadora</summary>

Con Python 3.11 y Git instalados, abre Git Bash en la carpeta del repositorio:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python app/app.py
```

Abre la dirección que indique la terminal, normalmente
[http://127.0.0.1:7860](http://127.0.0.1:7860), y mantén la terminal abierta.
La primera búsqueda descarga el modelo. La [guía completa](docs/instalacion.md)
incluye la descarga del proyecto, los requisitos, PowerShell y la solución de errores.

</details>

## Qué puedes hacer

- Cargar una grabación propia o autorizada de hasta **30 minutos y 2 GB**.
- Buscar elementos visibles mediante una descripción breve **en inglés**.
- Revisar hasta cinco resultados con imagen, similitud y marca de tiempo.
- Elegir una escena y exportar un clip de **5 a 30 segundos** con audio si existe.
- Probar cuatro ejemplos de Fortnite incluidos, con un clic.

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
la [guía de uso local](docs/instalacion.md#privacidad-y-archivos).

## Documentación y archivos

| Recurso | Contenido |
| --- | --- |
| [Aplicación](app/README.md) | Entradas, resultados y recursos de la interfaz |
| [Instalación y uso local](docs/instalacion.md) | Instalación, apertura, notebook y solución de errores |
| [Implementación y validación](docs/implementacion.md) | Componentes, pruebas y límites del producto |
| [Documento técnico](docs/in1050-b1-documento-final.pdf) | Problema, metodología, implementación y resultados |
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
