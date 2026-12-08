from contextlib import contextmanager
from datetime import date, timedelta
import sqlite3

from .medidas import Error, FAUNA, cantidad, entero, etiqueta
from .seguridad import credencial, verificar


def identificador(valor):
    return entero(valor, 2**63 - 1)


class Familia:
    """Un hogar local. El tutor acredita cada operación sin sesión persistente."""

    def __init__(self, db, hoy=date.today):
        self.db = db
        self.hoy = hoy

    @contextmanager
    def cambio(self):
        try:
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                yield
        except sqlite3.IntegrityError:
            raise Error("Revisa los datos. Puede que ese nombre ya exista.") from None

    def iniciado(self):
        return bool(self.db.execute("SELECT 1 FROM tutor").fetchone())

    def iniciar(self, clave):
        with self.cambio():
            if self.iniciado():
                raise Error("Ya existe un tutor.")
            self.db.execute("INSERT INTO tutor VALUES(1,?,?)", credencial(clave))

    def autenticar(self, clave):
        fila = self.db.execute("SELECT sal,huella FROM tutor").fetchone()
        if not fila:
            raise Error("Primero configura el tutor.")
        verificar(clave, *fila)

    def perfiles(self, clave=None):
        if clave is not None:
            self.autenticar(clave)
        return self.db.execute("SELECT * FROM perfil WHERE activo=1 OR ?",
                               (clave is not None,)).fetchall()

    def perfil(self, pid):
        fila = self.db.execute("SELECT * FROM perfil WHERE id=? AND activo=1",
                               (identificador(pid),)).fetchone()
        if not fila:
            raise Error("Perfil no disponible.")
        return fila

    def crear(self, clave, nombre, tipo, autorizado):
        self.autenticar(clave)
        if autorizado is not True or tipo not in ("Infantil", "Adolescente"):
            raise Error("Revisa el tipo de perfil y la autorización.")
        with self.cambio():
            pid = self.db.execute(
                "INSERT INTO perfil(nombre,tipo,animal) VALUES(?,?,'Chungungo')",
                (etiqueta(nombre), tipo)).lastrowid
            self.db.executemany("INSERT INTO recipiente(perfil,nombre,ml) VALUES(?,?,?)",
                                [(pid, "Mi vaso", 250), (pid, "Mi botella", 500)])
            return pid

    def administrar(self, clave, pid, accion):
        self.autenticar(clave)
        consultas = {"Retirar permiso": "UPDATE perfil SET activo=0 WHERE id=?",
                     "Autorizar": "UPDATE perfil SET activo=1 WHERE id=?",
                     "Borrar": "DELETE FROM perfil WHERE id=?"}
        if accion not in consultas:
            raise Error("Acción desconocida.")
        with self.cambio():
            if not self.db.execute(consultas[accion], (identificador(pid),)).rowcount:
                raise Error("Perfil no disponible.")

    def configurar(self, clave, pid, nombre, ml):
        self.autenticar(clave)
        with self.cambio():
            self.perfil(pid)
            self.db.execute(
                """INSERT INTO recipiente(perfil,nombre,ml) VALUES(?,?,?)
                ON CONFLICT(perfil,nombre) DO UPDATE SET ml=excluded.ml""",
                (pid, etiqueta(nombre), entero(ml)))

    def recipientes(self, pid):
        self.perfil(pid)
        return self.db.execute("SELECT * FROM recipiente WHERE perfil=? ORDER BY id",
                               (pid,)).fetchall()

    def autor(self, clave):
        if clave is None:
            return "Perfil"
        self.autenticar(clave)
        return "Tutor"

    def registrar(self, pid, rid, parte, clave=None, capacidad_vista=None):
        autor = self.autor(clave)
        with self.cambio():
            self.perfil(pid)
            r = self.db.execute("SELECT * FROM recipiente WHERE perfil=? AND id=?",
                                (pid, identificador(rid))).fetchone()
            if not r or (capacidad_vista is not None and capacidad_vista != r["ml"]):
                raise Error("Vuelve a elegir el recipiente.")
            q = cantidad(r["ml"], parte)
            origen = f"{r['nombre']} ({r['ml']} ml) · {parte}"
            return self.db.execute(
                "INSERT INTO registro(perfil,fecha,origen,q,autor) VALUES(?,?,?,?,?)",
                (pid, self.hoy().isoformat(), origen, q, autor)).lastrowid

    def dia(self, pid):
        self.perfil(pid)
        return self.db.execute(
            "SELECT * FROM registro WHERE perfil=? AND fecha=? ORDER BY id DESC",
            (pid, self.hoy().isoformat())).fetchall()

    def modificar(self, pid, rid, ml, clave=None):
        """None deshace. Una cantidad entera reemplaza el volumen del registro."""
        autor = self.autor(clave)
        with self.cambio():
            self.perfil(pid)
            fila = self.db.execute(
                "SELECT autor,editor FROM registro WHERE perfil=? AND id=? AND fecha=?",
                (pid, identificador(rid), self.hoy().isoformat())).fetchone()
            if not fila or (autor != "Tutor" and "Tutor" in tuple(fila)):
                raise Error("Registro no disponible o protegido por el tutor.")
            if ml is None:
                self.db.execute("DELETE FROM registro WHERE id=?", (rid,))
            else:
                self.db.execute("UPDATE registro SET q=?,editor=? WHERE id=?",
                                (4 * entero(ml), autor, rid))

    def semana(self, pid):
        self.perfil(pid)
        hoy = self.hoy()
        dias = [(hoy - timedelta(days=i)).isoformat() for i in range(7)]
        totales = dict(self.db.execute(
            """SELECT fecha,SUM(q) FROM registro WHERE perfil=?
            AND fecha BETWEEN ? AND ? GROUP BY fecha""", (pid, dias[-1], dias[0])))
        return {d: totales.get(d) for d in dias}

    def elegir(self, pid, animal):
        if animal not in FAUNA:
            raise Error("Animal desconocido.")
        with self.cambio():
            self.perfil(pid)
            self.db.execute("UPDATE perfil SET animal=? WHERE id=?", (animal, pid))

    def resolver(self, pid, respuesta):
        with self.cambio():
            self.perfil(pid)
            if entero(respuesta) * 4 != cantidad(500, "La mitad"):
                return False
            self.db.execute("UPDATE perfil SET logro=1 WHERE id=?", (pid,))
            return True

    def version(self):
        return self.db.execute("PRAGMA data_version").fetchone()[0]
