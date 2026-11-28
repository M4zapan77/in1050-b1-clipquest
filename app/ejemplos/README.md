# Ejemplos de Fortnite

Cuatro extractos de **90 segundos** preparados desde las grabaciones aportadas
por el equipo en la carpeta local `ClipQuest/ejemplos/`. Los MKV originales se
conservan allí y quedan fuera del repositorio. La v1 incluye únicamente estos
cuatro extractos preparados para demostrar la aplicación.

| MP4 | MKV de origen | Intervalo en el original | Consulta incluida |
| --- | --- | --- | --- |
| fortnite_planeo.mp4 | 2026-11-28 16-33-42.mkv | 01:30–03:00 | a video game character skydiving over an island |
| fortnite_rio.mp4 | 2026-11-28 16-39-33.mkv | 02:30–04:00 | a sandy beach beside a blue river |
| fortnite_barco.mp4 | 2026-11-28 16-45-05.mkv | 02:40–04:10 | a pirate ship flying under a skull balloon |
| fortnite_cofre.mp4 | 2026-11-28 16-51-03.mkv | 00:30–02:00 | a golden treasure chest in a video game |

Preparación: 960 × 540, 10 fps, sin audio y con zonas de nombres, avisos y mapa
cubiertas. Cada archivo ocupa menos de 36 MB. `catalogo.json` registra origen,
inicio, consulta y formato; la app lo usa para cargar los cuatro ejemplos.
Los tiempos devueltos por ClipQuest son relativos al MP4 de 90 segundos.
Para ubicarlos en el MKV original se suma `inicio_fuente`.

Al pulsar un ejemplo se carga su video y se ejecuta CLIP. El catálogo no
contiene tiempos de respuesta ni puntuaciones prefijadas: los resultados
proceden del modelo. La búsqueda de descenso también devuelve el barco y el
mapa entre los candidatos; por eso siempre se revisan los resultados.

En la app, selecciona un candidato, ajusta 5–30 segundos y pulsa **Exportar
clip seleccionado**. En el notebook, usa la sección **7. Exportar los clips
de video**. Ambas salidas son MP4 H.264 reproducibles y descargables.

Estos cuatro ejemplos demuestran el funcionamiento; **no sustituyen las 20
consultas con intervalos de referencia** ni prueban la meta de 14 aciertos.
