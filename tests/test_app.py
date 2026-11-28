"""Pruebas técnicas sin descargar pesos; no miden precisión en Fortnite."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

import cv2
import torch
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("clipquest", RAIZ / "app" / "app.py")
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


class ClipQuestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporal = tempfile.TemporaryDirectory(prefix="clipquest-pruebas-")
        cls.raiz = Path(cls.temporal.name)
        cls.video = cls.crear_video("corto.avi", 24, 10)
        cls.largo = cls.crear_video("largo.avi", 1801, 1)
        cls.treinta = cls.crear_video("treinta-minutos.avi", 1800, 1)
        cls.exacto = cls.crear_video("cinco-minutos.avi", 300, 1)

    @classmethod
    def crear_video(cls, nombre, fotogramas, fps):
        ruta_png = cls.raiz / "fotograma.png"
        Image.new("RGB", (80, 48), "green").save(ruta_png)
        frame = cv2.imread(str(ruta_png))
        ruta = cls.raiz / nombre
        writer = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"MJPG"), fps, (80, 48))
        if not writer.isOpened():
            raise RuntimeError("No se pudo preparar el video de prueba.")
        try:
            for _ in range(fotogramas):
                writer.write(frame)
        finally:
            writer.release()
        return ruta

    @classmethod
    def tearDownClass(cls):
        cls.temporal.cleanup()

    def test_validacion_de_permiso_video_y_consulta(self):
        for archivo, consulta, permiso in [(None, "bridge", True), (str(self.video), " ", True), (str(self.video), "bridge", False)]:
            with self.subTest(archivo=archivo, consulta=consulta, permiso=permiso):
                with self.assertRaises(ValueError):
                    app.validar_entrada(archivo, consulta, permiso)
        ruta, consulta = app.validar_entrada(str(self.video), "  a bridge  ", True)
        self.assertEqual(ruta, self.video.resolve())
        self.assertEqual(consulta, "a bridge")

    def test_rechaza_extension_y_consulta_extensa(self):
        with self.assertRaises(ValueError):
            app.validar_entrada(str(self.raiz / "fotograma.png"), "bridge", True)
        with self.assertRaises(ValueError):
            app.validar_entrada(str(self.video), "x" * 301, True)

    def test_muestreo_con_tiempos_del_video(self):
        imagenes, tiempos, duracion = app.extraer_fotogramas(self.video)
        self.assertEqual(len(imagenes), 2)
        self.assertEqual(tiempos, [0.0, 2.0])
        self.assertAlmostEqual(duracion, 2.4)
        self.assertEqual(imagenes[0].mode, "RGB")

    def test_limite_de_treinta_minutos_y_muestreo_acotado(self):
        with self.assertRaisesRegex(ValueError, "30 minutos"):
            app.extraer_fotogramas(self.largo)
        imagenes, tiempos, duracion = app.extraer_fotogramas(self.treinta)
        self.assertEqual(duracion, 1800)
        self.assertEqual(len(imagenes), 300)
        self.assertEqual(tiempos, list(range(0, 1800, 6)))
        self.assertLess(tiempos[-1], duracion)

    def test_conserva_muestreo_de_videos_cortos(self):
        imagenes, tiempos, duracion = app.extraer_fotogramas(self.exacto)
        self.assertEqual(duracion, 300)
        self.assertEqual(len(imagenes), 150)
        self.assertLess(tiempos[-1], 300)

    def test_video_danado(self):
        ruta = self.raiz / "danado.mp4"
        ruta.write_bytes(b"no es un video")
        with self.assertRaises(ValueError):
            app.extraer_fotogramas(ruta)

    def test_ranking_evade_resultados_contiguos(self):
        tiempos = list(range(0, 40, 2))
        puntajes = [1 - n * .01 for n in range(len(tiempos))]
        indices = app.ordenar_resultados(puntajes, tiempos)
        self.assertEqual(len(indices), 5)
        self.assertEqual(indices[0], 0)
        self.assertTrue(all(abs(tiempos[i] - tiempos[j]) >= 6 for n, i in enumerate(indices) for j in indices[n + 1:]))

    def test_puntajes_invalidos_y_marcas_de_tiempo(self):
        self.assertEqual(app.ordenar_resultados([float("nan"), .4], [0, 8]), [1])
        with self.assertRaises(ValueError):
            app.ordenar_resultados([float("nan")], [0])
        with self.assertRaises(ValueError):
            app.ordenar_resultados([.4], [])
        self.assertEqual(app.marca_tiempo(299.9), "04:59")

    def test_borrado_restringido_a_cache_de_subidas(self):
        carpeta = app.CACHE / f"test-{uuid4().hex}"
        carpeta.mkdir(parents=True)
        subida = carpeta / "subida.mp4"
        subida.write_bytes(b"temporal")
        original = self.raiz / "original.mp4"
        original.write_bytes(b"original")
        try:
            app.borrar_subida(subida)
            app.borrar_subida(original)
            self.assertFalse(subida.exists())
            self.assertTrue(original.exists())
        finally:
            carpeta.rmdir()

    def test_reutiliza_fotogramas_y_vectores_en_la_misma_sesion(self):
        vectores = torch.ones((2, 3))
        with patch.object(app, "comparar_con_clip", return_value=(vectores, [.3, .2])) as comparar:
            with patch.object(app, "extraer_fotogramas", wraps=app.extraer_fotogramas) as extraer:
                primero = list(app.buscar(str(self.video), "a bridge", True, None))[-1]
                segundo = list(app.buscar(str(self.video), "a river", True, primero[-1]))[-1]
                self.assertEqual(extraer.call_count, 1)
                self.assertIs(comparar.call_args.args[2], vectores)
                self.assertIn("reutilizados", segundo[6])
                self.assertTrue(segundo[5].endswith(" s"))
                self.assertLessEqual(len(segundo[1]), 5)

    def test_fallo_limpia_los_resultados_anteriores(self):
        with patch.object(app, "comparar_con_clip", side_effect=RuntimeError("fallo simulado")):
            salida = list(app.buscar(str(self.video), "a bridge", True, None))[-1]
        self.assertEqual(salida[1], [])
        self.assertIsNone(salida[3])
        self.assertIsNone(salida[-1])
        self.assertIn("No se completó", salida[6])

    def test_recorte_real_y_ajuste_en_los_extremos(self):
        for segundo, inicio_esperado, fin_esperado in [(0, 0, 1), (2.4, 1.4, 2.4)]:
            with self.subTest(segundo=segundo):
                salida, inicio, fin = app.exportar_clip(self.video, segundo, 1, self.raiz / "recortes")
                self.assertAlmostEqual(inicio, inicio_esperado)
                self.assertAlmostEqual(fin, fin_esperado)
                captura = cv2.VideoCapture(str(salida))
                try:
                    self.assertTrue(captura.read()[0])
                    self.assertAlmostEqual(captura.get(cv2.CAP_PROP_FRAME_COUNT) / captura.get(cv2.CAP_PROP_FPS), 1, places=1)
                    self.assertEqual(salida.suffix, ".mp4")
                finally:
                    captura.release()
        salida, inicio, fin = app.exportar_clip(self.video, 1, 10, self.raiz / "recortes")
        self.assertAlmostEqual(inicio, 0)
        self.assertAlmostEqual(fin, 2.4)
        self.assertTrue(self.video.is_file())

    def test_rechaza_recortes_fuera_del_video(self):
        for segundo, duracion in [(-1, 10), (3, 10), (float("nan"), 10), (0, 0), (0, 61)]:
            with self.subTest(segundo=segundo, duracion=duracion):
                with self.assertRaises(ValueError):
                    app.exportar_clip(self.video, segundo, duracion, self.raiz / "recortes")

    def test_exporta_el_candidato_seleccionado_sin_inferencia(self):
        from types import SimpleNamespace
        estado = dict(ruta=str(self.video), indices=[0, 1], tiempos=[0, 2],
                      imagenes=[Image.new("RGB", (2, 2)), Image.new("RGB", (2, 2))])
        seleccion = app.seleccionar(estado, SimpleNamespace(index=1))
        with patch.object(app, "comparar_con_clip") as comparar:
            with patch.object(app, "exportar_clip", return_value=(self.raiz / "resultado.mp4", 1.4, 2.4)) as exportar:
                salida, mensaje, actual = app.crear_clip(seleccion[2], 1)
        self.assertEqual(exportar.call_args.args[1], 2)
        self.assertEqual(actual["seleccion"], 1)
        self.assertIn("Escena 02", mensaje)
        self.assertTrue(salida.endswith("resultado.mp4"))
        comparar.assert_not_called()

    def test_no_ejecuta_modelo_sin_permiso(self):
        with patch.object(app, "comparar_con_clip") as comparar:
            salida = list(app.buscar(str(self.video), "a bridge", False, None))[-1]
            comparar.assert_not_called()
        self.assertIn("permiso", salida[6])
        self.assertTrue(self.video.is_file())


if __name__ == "__main__":
    unittest.main()
