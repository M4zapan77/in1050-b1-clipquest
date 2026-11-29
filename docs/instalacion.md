# Instalación y uso local de ClipQuest

Esta guía reúne los requisitos y los pasos para instalar y ejecutar ClipQuest
en Windows. La app se abre en el navegador y la terminal mantiene el proceso
en funcionamiento.

## Requisitos

- Git y Python 3.11 instalados; versión comprobada: Python 3.11.9.
- Conexión a internet para instalar dependencias y descargar CLIP la primera vez.
- Espacio libre para las bibliotecas, los pesos y los archivos temporales de video.

Durante la instalación de Python, activa la opción de añadirlo al PATH.
Cierra y vuelve a abrir Git Bash si acabas de instalarlo.

## Primera ejecución con Git Bash

Abre Git Bash y comprueba las herramientas:

```bash
git --version
python --version
```

Descarga el proyecto y entra a su carpeta:

```bash
git clone https://github.com/M4zapan77/in1050-b1-clipquest.git
cd in1050-b1-clipquest
```

Si ya lo descargaste, abre Git Bash dentro de la carpeta del repositorio.
Puedes reconocerla porque contiene `README.md`, `requirements.txt` y `app/`.

Crea un entorno para las dependencias del proyecto y actívalo:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Comprueba que aparezca `(.venv)` en la terminal. Instala las dependencias:

```bash
python -m pip install -r requirements.txt
```

Espera a que termine y arranca la aplicación:

```bash
python app/app.py
```

Abre la dirección que indique la terminal, normalmente
[http://127.0.0.1:7860](http://127.0.0.1:7860). Esa dirección se utiliza en
la computadora donde iniciaste la aplicación. Deja Git Bash abierto.

La primera búsqueda descarga los pesos del modelo y tarda más. Tras esa
descarga, se conserva una copia en la caché para las próximas ejecuciones.

## Uso de la aplicación

1. Carga un archivo propio o autorizado de hasta 30 minutos y 2 GB, o selecciona un ejemplo.
2. Escribe una descripción visual breve en inglés.
3. Confirma que tienes permiso para procesar el video.
4. Pulsa **Buscar escenas** y espera a que aparezcan los candidatos.
5. Selecciona una miniatura; su imagen y tiempo aparecerán en la vista previa.
6. Ajusta la duración entre 5 y 30 segundos y pulsa **Exportar clip seleccionado**.
7. Reproduce el recorte y pulsa la descarga del reproductor para guardar el MP4.
8. Pulsa **Terminar y borrar la grabación de la sesión** cuando termines.

El recorte se centra en la escena elegida y se ajusta al inicio o final del
video. Conserva el audio si el original lo tiene; los cuatro ejemplos están
sin audio. Los tiempos mostrados se refieren al archivo cargado.

Puedes escribir otra consulta para el mismo archivo: se reutilizan sus imágenes
y vectores. Seleccionar una escena o exportarla no vuelve a ejecutar CLIP.

## Cerrar y volver a abrir

Pulsa **Ctrl + C** en la terminal para detener la aplicación. Sal del entorno con:

```bash
deactivate
```

La próxima vez, abre Git Bash en el repositorio y ejecuta:

```bash
source .venv/Scripts/activate
python app/app.py
```

## Alternativa con PowerShell

Desde la raíz del repositorio, la primera vez:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app\app.py
```

En las siguientes ejecuciones basta el último comando. No necesitas activar
el entorno ni cambiar la política de ejecución de PowerShell.

## Notebook del modelo

El notebook está en `notebooks/clipquest_modelo.ipynb` y comparte las funciones
de la app. Para utilizarlo en VS Code:

1. Abre la carpeta del repositorio en VS Code y el archivo del notebook.
2. Con el entorno activado, instala el kernel si VS Code lo solicita:

   ```bash
   python -m pip install ipykernel==7.4.0
   ```

3. En **Seleccionar kernel**, elige el entorno `.venv` del repositorio.
4. Ejecuta las celdas en orden. `INDICE_EJEMPLO` permite elegir del 0 al 3;
   también puedes indicar una ruta propia y su consulta.
5. En **7. Exportar los clips de video**, ajusta los puestos y la duración:

   ```python
   PUESTOS_A_EXPORTAR = [1]  # También puedes usar [1, 2, 3, 4, 5].
   DURACION_CLIP = 10       # Entre 1 y 60 segundos.
   ```

La celda muestra reproductores y enlaces de descarga. Los MP4 se guardan en
`clips_exportados/` dentro de la carpeta desde la que se ejecuta el cuaderno.
Puedes repetir la exportación sin volver a ejecutar la inferencia.

## Privacidad y archivos

El procesamiento ocurre en la computadora que ejecuta ClipQuest. Solo se
descargan los pesos del modelo; los fotogramas no se envían a una API de
inferencia. Procesa únicamente videos propios o autorizados y revisa los datos
personales que puedan aparecer.

El botón de terminar elimina la grabación cargada y el último recorte temporal
de la sesión. Gradio limpia sus miniaturas cada 60 segundos cuando superan
900 segundos de antigüedad: el plazo ordinario es de unos 16 minutos mientras
la aplicación funciona. Al cerrar la pestaña sin terminar, Gradio puede
conservar el estado en memoria hasta una hora.

Los cuatro ejemplos se conservan. Los MP4 descargados y los guardados desde
el notebook permanecen hasta que decidas borrarlos. El botón no elimina tus
archivos originales ni supone un borrado seguro del disco.

## Solución de problemas

| Lo que ocurre | Qué hacer |
| --- | --- |
| `python` o `git` no se reconoce | Comprueba la instalación y el PATH; vuelve a abrir Git Bash. |
| `No module named gradio` | Activa `.venv` y ejecuta `python -m pip install -r requirements.txt`. |
| No se encuentra `requirements.txt` o `app/app.py` | Entra en la raíz del repositorio antes de ejecutar los comandos. |
| La página no abre | Comprueba que la terminal siga encendida y abre la URL exacta que muestra. |
| El puerto 7860 está ocupado | Detén la instancia anterior con Ctrl + C o usa la URL disponible que muestre Gradio. |
| Falla la descarga inicial del modelo | Comprueba la conexión y vuelve a intentar la búsqueda. |
| Se rechaza el video | Revisa el límite de 30 minutos, 2 GB y 4K; prueba exportarlo como MP4 legible. |
| La escena no aparece entre los candidatos | Describe objetos y escenarios visibles en inglés y revisa otra consulta; los eventos breves pueden quedar entre muestras. |
| Cambiaste el código y sigues viendo lo anterior | Detén la app, vuelve a ejecutar `python app/app.py` y recarga la página. |
