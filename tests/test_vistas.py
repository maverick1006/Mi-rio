"""Avisos y caducidad sin pantalla, esperas ni datos en disco."""
from datetime import date, datetime, timedelta
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from mi_rio.vistas import Ventana


class Avisos(unittest.TestCase):
    def setUp(self):
        self.v = SimpleNamespace(pid=7, alertas={}, after=Mock(return_value="aviso"),
                                 after_cancel=Mock(), f=Mock())
        self.v.f.perfiles.return_value = [{"id": 7}]
        self.v.cancelar = lambda pid: Ventana.cancelar(self.v, pid)

    def programar(self, minutos):
        with patch("mi_rio.vistas.pedir.askinteger", return_value=minutos):
            Ventana.recordar(self.v)

    def test_aviso_unico(self):
        self.programar(3)
        demora, callback = self.v.after.call_args.args
        self.assertEqual(demora, 180000)
        with patch("mi_rio.vistas.aviso.showinfo") as mostrar:
            callback()
            mostrar.assert_called_once()
        self.assertEqual(self.v.alertas, {})
        self.v.after.assert_called_once()  # No vuelve a programarse.

    def test_cero_cancela_y_no_programa(self):
        self.programar(3)
        self.programar(0)
        self.v.after_cancel.assert_called_once_with("aviso")
        self.assertEqual(self.v.alertas, {})
        self.v.after.assert_called_once()

    def test_reprogramar_reemplaza(self):
        self.programar(3)
        self.v.after.return_value = "nuevo"
        self.programar(5)
        self.v.after_cancel.assert_called_once_with("aviso")
        self.assertEqual(self.v.alertas, {7: "nuevo"})

    def test_cerrar_dialogo_conserva_aviso(self):
        self.programar(3)
        self.programar(None)
        self.v.after_cancel.assert_not_called()
        self.assertEqual(self.v.alertas, {7: "aviso"})

    def test_permiso_retirado_no_muestra_aviso(self):
        self.programar(3)
        self.v.f.perfiles.return_value = []
        with patch("mi_rio.vistas.aviso.showinfo") as mostrar:
            self.v.after.call_args.args[1]()
            mostrar.assert_not_called()
        self.assertEqual(self.v.alertas, {})


class Refresco(unittest.TestCase):
    def ventana(self):
        f = Mock()
        f.hoy.return_value = date(2026, 12, 31)
        f.version.return_value = 1
        return SimpleNamespace(f=f, after=Mock(), grab_current=Mock(return_value=None),
                               fecha=f.hoy(), version=1, privada=False,
                               abierta=datetime.now() - timedelta(seconds=121),
                               inicio=Mock(), refrescar=Mock())

    def test_caduca_vista_privada(self):
        v = self.ventana()
        v.privada = True
        Ventana.refrescar(v)
        v.inicio.assert_called_once()

    def test_cambia_dia(self):
        v = self.ventana()
        v.f.hoy.return_value += timedelta(days=1)
        Ventana.refrescar(v)
        v.inicio.assert_called_once()

    def test_cambio_externo(self):
        v = self.ventana()
        v.f.version.return_value = 2
        Ventana.refrescar(v)
        v.inicio.assert_called_once()

    def test_no_destruye_dialogo_abierto(self):
        v = self.ventana()
        v.privada = True
        v.grab_current.return_value = object()
        Ventana.refrescar(v)
        v.inicio.assert_not_called()
