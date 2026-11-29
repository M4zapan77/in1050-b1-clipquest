# Investigación de la problemática de ClipQuest

ClipQuest facilita la búsqueda de escenas en grabaciones de Fortnite para creadores que editan sus propios videos. Esta investigación reúne el problema, las alternativas y los criterios que sustentan la búsqueda visual del producto. Los datos de contexto describen el uso de contenido de videojuegos; no representan una medición del ahorro de tiempo de ClipQuest.

## El problema

Un creador que conserva grabaciones de sus partidas necesita seleccionar fragmentos para preparar contenido. Puede recordar un objeto, una situación o un elemento del escenario sin recordar su ubicación en el video. Encontrarlo exige revisar la grabación, desplazarse por la línea de tiempo y comprobar que la escena corresponde a lo que busca. El problema que aborda ClipQuest es esa localización previa a la edición.

La necesidad puede aparecer en sesiones extensas que contienen varias partidas. Sin embargo, no se supone una duración mínima universal de una partida ni se afirma que un video corto consiga más visitas por su duración. La propuesta se concentra en ayudar al creador a recuperar momentos que él considera útiles, conservando su criterio editorial.

Como contexto, el informe de YouTube Gaming de Stream Hatchet registra 8.8 mil millones de horas vistas durante 2025 y alrededor de seis millones de publicaciones de Shorts relacionadas con videojuegos en agosto de ese año [1]. Son indicadores de consumo de transmisiones y producción de contenido breve; no miden el tiempo de edición de un creador de Fortnite.

| Indicador | Cifra y periodo | Ámbito | Relación con el proyecto | Fuente |
| --- | --- | --- | --- | --- |
| Horas vistas en YouTube Gaming | 8.8 mil millones, durante 2025 | Transmisiones de videojuegos en YouTube Gaming | Describe el contexto de consumo de grabaciones y transmisiones; no demuestra por sí solo una necesidad de edición | [Stream Hatchet, informe 2025](https://hatchet.gg/resources/guides/2025-youtube-gaming-live-streaming-trends/) |
| Publicaciones de gaming en YouTube Shorts | Aproximadamente seis millones, en agosto de 2025 | Publicaciones cortas relacionadas con videojuegos | Contextualiza la producción de contenido breve al que puede destinarse una selección de escenas | [Stream Hatchet, informe 2025](https://hatchet.gg/resources/guides/2025-youtube-gaming-live-streaming-trends/) |

La búsqueda manual y la asistida pueden compararse sobre las mismas escenas mediante el tiempo de localización y la relevancia de los resultados. El ahorro depende del video, la consulta y la revisión del creador; no se atribuye al producto una reducción de tiempo que no se haya medido.

Las siguientes capturas del canal TheGrefg, seleccionadas en la documentación del equipo, ilustran publicaciones de distinta duración. No constituyen una muestra representativa ni permiten atribuir diferencias de visitas a la duración.

![Ejemplo ilustrativo de una publicación de Fortnite con duración visible de 21 minutos y 46 segundos](img/ejemplo-video-corto.png)

Figura 1. Publicación con duración visible de 21:46. [Captura aportada por el equipo](https://github.com/user-attachments/assets/74116d36-d0b9-4039-a8ca-f21e0ee31691).

![Ejemplo ilustrativo de una transmisión de Fortnite con duración visible de una hora, 46 minutos y 59 segundos](img/ejemplo-video-largo.png)

Figura 2. Publicación con duración visible de 1:46:59. [Captura aportada por el equipo](https://github.com/user-attachments/assets/a0e63c70-4f89-495d-adee-eaf3f377e920).

ClipQuest admite **grabaciones de hasta 30 minutos y 2 GB**. Analiza como máximo 300 fotogramas y conserva sus marcas de tiempo para revisar y exportar las escenas elegidas. El intervalo de muestreo aumenta en videos largos, por lo que un evento breve puede quedar entre muestras.

## Cómo se resuelve hoy

Existen procesos manuales y herramientas que ayudan a navegar o seleccionar contenido. La comparación distingue la función documentada de cada alternativa de su posible utilidad para ClipQuest. No pretende afirmar que todos los productos carezcan de otras funciones.

| Alternativa | Qué ofrece | Límite o diferencia para este caso de uso | Fuente |
| --- | --- | --- | --- |
| Revisión manual de la grabación | El creador reproduce y recorre el video hasta identificar el momento que recuerda. | La búsqueda depende de su memoria y de la revisión visual; será la referencia para comparar tiempos. | Proceso de referencia definido por el equipo. |
| Capítulos de YouTube | Secciones con títulos, tiempos y vistas previas; pueden ser manuales o automáticas. | Ayudan a navegar un video publicado, pero dividirlo en capítulos no equivale a buscar cualquier descripción visual. Los capítulos automáticos no están disponibles en todos los videos. | [Ayuda de YouTube](https://support.google.com/youtube/answer/9884579?hl=es) [8]. |
| Transcripciones de YouTube | Permiten localizar partes de un video con subtítulos y saltar desde el texto a su momento correspondiente. | Su utilidad depende de que el contenido buscado esté representado en la transcripción; una escena visual silenciosa puede no estar descrita. | [Ayuda de YouTube](https://support.google.com/youtube/answer/15930243?hl=es) [9]. |
| Detección automática de eventos de Medal | Genera clips o marcadores de eventos durante la grabación en juegos compatibles, entre ellos Fortnite. | El flujo documentado se centra en eventos detectados al grabar. Su utilidad debe distinguirse de una consulta visual posterior sobre un archivo elegido por el creador. | [Soporte de Medal](https://support.medal.tv/support/solutions/articles/48001167701) [10]. |

## Por qué con IA y por qué este modelo

Una búsqueda basada únicamente en palabras del audio no recupera necesariamente lo que aparece en pantalla. La propuesta utiliza un modelo que relaciona imágenes y texto para comparar descripciones con fotogramas. El trabajo original de CLIP estudia esa asociación y su transferencia a distintas tareas visuales [2]. Esto justifica explorar su uso, pero no garantiza precisión en Fortnite.

ClipQuest utiliza `openai/clip-vit-base-patch32`. La Model Card describe sus codificadores de imagen y texto y advierte dificultades con categorías muy específicas y conteo de objetos [3]. Por ello, las consultas se formulan en inglés y describen elementos visibles. Las búsquedas ambiguas y las acciones que requieren contexto temporal son limitaciones del enfoque.

| Modelo | Parámetros aproximados | Licencia | Ventajas para ClipQuest | Desventajas o aspectos por comprobar |
| --- | --- | --- | --- | --- |
| [CLIP ViT-B/32](https://huggingface.co/openai/clip-vit-base-patch32) | 151.28 millones | [MIT](https://github.com/openai/CLIP/blob/main/LICENSE) [4] | Permite comparar imagen y texto; su cantidad de parámetros es menor que la de la alternativa indicada | La validación técnica no establece una precisión estadística en Fortnite; puede confundir detalles visuales o consultas poco precisas |
| [SigLIP base-patch16-224](https://huggingface.co/google/siglip-base-patch16-224) | La ficha indica 0.2B, aproximadamente 200 millones para el modelo completo | Apache 2.0, indicada en su ficha [5] | También permite recuperación imagen-texto; ofrece una alternativa para comparar los mismos casos | Tiene más parámetros que el CLIP elegido y aún no se dispone de mediciones locales de precisión, memoria o tiempo |

SigLIP introduce una función de pérdida sigmoide para el entrenamiento de pares imagen-texto [6]. Esa diferencia no demuestra por sí misma que sea más rápido o más preciso en este proyecto. La elección inicial de CLIP se justifica por continuidad, documentación disponible y una estimación menor de memoria de pesos; no supone una superioridad ya comprobada frente a SigLIP.

El modelo calcula la afinidad entre cada fotograma y la consulta. La aplicación valida el video, extrae imágenes, conserva sus tiempos, ordena los resultados y muestra vistas previas. La puntuación ordena candidatos y no representa una probabilidad calibrada de que la escena sea correcta.

## Usuarios y requisitos

El usuario principal es un creador aficionado que graba Fortnite, maneja archivos de video y realiza su propia edición. No necesita conocimientos de programación. Puede recordar características visibles de una escena y aceptar revisar varios candidatos antes de elegir un fragmento. La propuesta no incluye detección de trampas ni decisiones sobre la conducta de otros jugadores.

La interfaz comunica los límites de 30 minutos y 2 GB y el uso de consultas en inglés. El usuario revisa las sugerencias y elige el fragmento que desea exportar.

| Requisito | Comportamiento del producto |
| --- | --- |
| Recibir un video legible | Valida permiso, formato, duración, tamaño y resolución e informa los rechazos |
| Recibir una consulta visual | Solicita una descripción no vacía y limita su longitud |
| Localizar momentos candidatos | Presenta hasta cinco escenas con imagen, marca de tiempo y similitud |
| Exportar una escena | Genera un MP4 del momento elegido, con la duración indicada |
| Informar el tiempo de búsqueda | Muestra segundos con dos decimales junto a los resultados |
| Proteger los archivos de entrada | Mantiene los originales fuera del repositorio y permite limpiar la sesión |

Las 15 pruebas técnicas y las ejecuciones con los ejemplos comprueban el flujo de la aplicación. No equivalen a una medición estadística de relevancia ni garantizan que una consulta recupere la escena esperada. La selección final requiere revisión del creador.

## Impacto ético

**Privacidad y permisos.** Las grabaciones pueden contener conversaciones, nombres de usuario y otros elementos que identifiquen a personas. El usuario debe aportar archivos propios o autorizados. Los ejemplos incluidos no tienen audio y cubren zonas de nombres y avisos. El procesamiento local ocurre en la computadora que ejecuta la aplicación; los originales quedan fuera del repositorio.

**Sesgos y límites.** El desempeño puede variar según los escenarios, personajes, iluminación, interfaz o forma de describir la escena. La Model Card de CLIP advierte que sus resultados dependen de las categorías y del contexto de evaluación [3]. Los resultados se presentan para revisión humana. Una limitación lingüística o visual no se atribuye automáticamente a un error del creador.

**Consecuencias y responsabilidad.** Una sugerencia equivocada puede hacer perder tiempo o llevar al creador a seleccionar un fragmento distinto al deseado. El sistema muestra candidatos para revisión y exporta el fragmento que el usuario elige. El equipo documenta los límites del producto; el creador revisa el contenido y los permisos antes de compartirlo.

**Infraestructura y costo energético.** La aplicación funciona en CPU o CUDA si está disponible. Limita el muestreo a 300 imágenes y reutiliza los vectores del mismo video durante la sesión. El consumo depende del dispositivo y del tiempo de procesamiento. Con una potencia estimada o medida puede expresarse como `E (kWh) = P_media (W) × tiempo (h) / 1000`; la estimación debe indicar qué componentes incluye.

No se afirma una huella de carbono sin información sobre energía y factores de emisión. La reutilización de imágenes y vectores reduce el procesamiento repetido dentro de una sesión.

| Riesgo | Personas afectadas | Mitigación | Responsable | Verificación |
| --- | --- | --- | --- | --- |
| Exposición de conversaciones o identificadores | Creador y personas presentes en el video | Usar material autorizado, ocultar datos y mantener originales fuera del repositorio | Usuario y equipo de desarrollo | Revisar los ejemplos publicados y la lista de archivos que se compartirán |
| Resultados visuales poco relevantes | Creador | Mostrar candidatos, permitir revisión y registrar errores por tipo de consulta | Equipo de desarrollo y usuario | Conservar consultas y resultados de la evaluación |
| Conservación innecesaria de archivos | Personas identificables en las grabaciones | Limpiar la sesión y aplicar la caducidad periódica de Gradio | Equipo de desarrollo | Comprobar los tres escenarios durante las pruebas |
| Procesamiento repetido y consumo evitable | Equipo e infraestructura utilizada | Registrar ejecuciones y reutilizar el procesamiento de un fragmento durante la sesión | Equipo de desarrollo | Revisar tiempos, dispositivo y número de ejecuciones |

## Referencias

1. Stream Hatchet. *YouTube Gaming 2025 Live Streaming Trends Report*. [Informe y resumen oficial](https://hatchet.gg/resources/guides/2025-youtube-gaming-live-streaming-trends/).
2. Radford, A. et al. (2021). *Learning Transferable Visual Models From Natural Language Supervision*. [Artículo original de CLIP](https://arxiv.org/abs/2103.00020).
3. OpenAI. *Model Card de openai/clip-vit-base-patch32*. [Ficha del modelo](https://huggingface.co/openai/clip-vit-base-patch32).
4. OpenAI. *Licencia de CLIP*. [Licencia MIT](https://github.com/openai/CLIP/blob/main/LICENSE).
5. Google / Hugging Face. *google/siglip-base-patch16-224*. [Ficha, licencia y tamaño del modelo](https://huggingface.co/google/siglip-base-patch16-224).
6. Zhai, X., Mustafa, B., Kolesnikov, A. y Beyer, L. (2023). *Sigmoid Loss for Language Image Pre-Training*. [Artículo original de SigLIP](https://arxiv.org/abs/2303.15343).
7. Google. *Colaboratory: Frequently Asked Questions*. [Disponibilidad y límites de recursos](https://research.google.com/colaboratory/faq.html).
8. Google. *Capítulos en vídeos*. [Ayuda de YouTube](https://support.google.com/youtube/answer/9884579?hl=es).
9. Google. *Ver transcripciones de vídeos*. [Ayuda de YouTube](https://support.google.com/youtube/answer/15930243?hl=es).
10. Medal. *Automatic Event Detection / Auto Clipping*. [Documentación oficial](https://support.medal.tv/support/solutions/articles/48001167701).

Fuentes consultadas el 4 de noviembre de 2026. Las figuras 1 y 2 son ejemplos ilustrativos aportados por el equipo; no se utilizan como evidencia estadística.
