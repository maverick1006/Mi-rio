from datetime import date, timedelta
import secrets
import unittest

from mi_rio.datos import abrir
from mi_rio.familia import Familia
from mi_rio.medidas import Error, cantidad, etiqueta, resumen, volumen


class Medidas(unittest.TestCase):
    def test_exactitud(self):
        self.assertEqual(volumen(cantidad(251, "Un cuarto")), "62,75 ml")
        self.assertEqual(cantidad(501, "Tres cuartos"), 1503)

    def test_ausencia(self):
        self.assertEqual(resumen(None), "Sin registros")
        self.assertEqual(resumen(0), "0 ml registrados")

    def test_entradas(self):
        for valor in (True, 0, -1, 3001, "500", 2.5):
            with self.assertRaises(Error):
                cantidad(valor, "Entero")
        with self.assertRaises(Error):
            cantidad(500, "2/0")
        for nombre in ("../Ana", "x'; DROP TABLE perfil", "a\n", "a"*25, ""):
            with self.assertRaises(Error):
                etiqueta(nombre)


class Hogar(unittest.TestCase):
    def setUp(self):
        self.db = abrir(memoria=True)
        self.addCleanup(self.db.close)
        self.clave = secrets.token_hex(16)
        self.fecha = date(2026, 12, 31)
        self.f = Familia(self.db, lambda: self.fecha)
        self.f.iniciar(self.clave)
        self.p = self.f.crear(self.clave, "Sol", "Infantil", True)
        self.v, self.b = [r["id"] for r in self.f.recipientes(self.p)]

    def total(self):
        return self.f.semana(self.p)[self.fecha.isoformat()]

    def test_recorrido(self):
        a = self.f.registrar(self.p, self.v, "Entero")
        b = self.f.registrar(self.p, self.b, "La mitad")
        self.assertEqual(resumen(self.total()), "500 ml registrados · medio litro")
        self.f.modificar(self.p, b, 120)
        self.assertEqual(self.total(), 370 * 4)
        self.f.modificar(self.p, a, None)
        self.f.modificar(self.p, b, None)
        self.assertIsNone(self.total())

    def test_autor(self):
        r = self.f.registrar(self.p, self.v, "Entero", self.clave)
        with self.assertRaises(Error):
            self.f.modificar(self.p, r, None)
        self.f.modificar(self.p, r, 150, self.clave)
        self.assertEqual(self.f.dia(self.p)[0]["autor"], "Tutor")

    def test_editor(self):
        r = self.f.registrar(self.p, self.v, "Entero")
        self.f.modificar(self.p, r, 150, self.clave)
        fila = self.f.dia(self.p)[0]
        self.assertEqual((fila["autor"], fila["editor"]), ("Perfil", "Tutor"))
        with self.assertRaises(Error):
            self.f.modificar(self.p, r, 20)

    def test_permiso(self):
        with self.assertRaises(Error):
            self.f.crear(self.clave, "Mar", "Infantil", False)
        with self.assertRaises(Error):
            self.f.administrar("x"*20, self.p, "Borrar")
        self.f.administrar(self.clave, self.p, "Retirar permiso")
        self.assertFalse(self.f.perfiles())
        with self.assertRaises(Error):
            self.f.registrar(self.p, self.v, "Entero")
        self.f.administrar(self.clave, self.p, "Autorizar")
        self.assertEqual(len(self.f.perfiles()), 1)

    def test_borrado(self):
        self.f.registrar(self.p, self.v, "Entero")
        self.f.administrar(self.clave, self.p, "Borrar")
        self.assertFalse(self.db.execute("SELECT * FROM registro").fetchall())
        self.assertFalse(self.db.execute("SELECT * FROM recipiente").fetchall())

    def test_ids(self):
        otro = self.f.crear(self.clave, "Mar", "Adolescente", True)
        for pid in (otro, True, "1 OR 1=1", 2**64):
            with self.assertRaises(Error):
                self.f.registrar(pid, self.v, "Entero")

    def test_historial(self):
        r = self.f.registrar(self.p, self.v, "Entero")
        self.f.configurar(self.clave, self.p, "Mi vaso", 400)
        self.fecha = date(2027, 1, 1)
        self.assertIsNone(self.total())
        self.assertEqual(self.f.semana(self.p)["2026-12-31"], 1000)
        with self.assertRaises(Error):
            self.f.modificar(self.p, r, None)

    def test_logro(self):
        self.assertFalse(self.f.resolver(self.p, 125))
        self.assertTrue(self.f.resolver(self.p, 250))
        self.assertIsNone(self.total())
        self.assertEqual(self.f.perfil(self.p)["logro"], 1)

    def test_registrar_no_otorga_estrella(self):
        r = self.f.registrar(self.p, self.b, "Entero")
        self.assertEqual(self.f.perfil(self.p)["logro"], 0)
        self.f.resolver(self.p, 250)
        self.f.modificar(self.p, r, None)
        self.fecha += timedelta(days=1)
        self.assertEqual(self.f.perfil(self.p)["logro"], 1)
        self.assertIsNone(self.total())

    def test_semana_incluye_hoy_y_seis_anteriores(self):
        hoy = self.fecha
        for dias in (0, 6, 7, -1):
            self.fecha = hoy - timedelta(days=dias)
            self.f.registrar(self.p, self.v, "Entero")
        self.fecha = hoy
        semana = self.f.semana(self.p)
        self.assertEqual(list(semana), [
            (hoy - timedelta(days=i)).isoformat() for i in range(7)])
        self.assertEqual(list(semana.values()), [1000, None, None, None, None, None, 1000])

    def test_capacidad_obsoleta_no_registra(self):
        self.f.registrar(self.p, self.v, "Entero")
        self.f.configurar(self.clave, self.p, "Mi vaso", 400)
        with self.assertRaises(Error):
            self.f.registrar(self.p, self.v, "La mitad", capacidad_vista=250)
        self.assertEqual(self.total(), 1000)
        self.assertIn("250 ml", self.f.dia(self.p)[0]["origen"])
        self.f.registrar(self.p, self.v, "La mitad", capacidad_vista=400)
        self.assertEqual(self.total(), 1800)

    def test_correccion_invalida_conserva_registro(self):
        r = self.f.registrar(self.p, self.v, "Entero")
        for ml in (0, -1, True, 3001, 2.5):
            with self.assertRaises(Error):
                self.f.modificar(self.p, r, ml)
            self.assertEqual(self.total(), 1000)
        self.f.modificar(self.p, r, 100)
        self.assertEqual(self.total(), 400)

    def test_retirar_permiso_bloquea_lecturas_y_juego(self):
        self.f.administrar(self.clave, self.p, "Retirar permiso")
        for operacion in (lambda: self.f.dia(self.p), lambda: self.f.semana(self.p),
                          lambda: self.f.recipientes(self.p),
                          lambda: self.f.resolver(self.p, 250),
                          lambda: self.f.elegir(self.p, "Pudú")):
            with self.assertRaises(Error):
                operacion()
        self.assertEqual(len(self.f.perfiles(self.clave)), 1)

    def test_perfiles_aislan_correcciones(self):
        r = self.f.registrar(self.p, self.v, "Entero")
        otro = self.f.crear(self.clave, "Mar", "Adolescente", True)
        with self.assertRaises(Error):
            self.f.modificar(otro, r, None, self.clave)
        self.assertEqual(self.total(), 1000)

    def test_duplicado_revierte_y_permite_continuar(self):
        with self.assertRaises(Error):
            self.f.crear(self.clave, "Sol", "Infantil", True)
        self.assertEqual(len(self.f.perfiles()), 1)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM recipiente").fetchone()[0], 2)
        self.f.registrar(self.p, self.v, "Entero")
        self.assertEqual(self.total(), 1000)
