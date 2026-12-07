import os
from pathlib import Path
import sqlite3
import stat

from .medidas import Error

ESQUEMA = """
PRAGMA foreign_keys=ON;
PRAGMA secure_delete=ON;
CREATE TABLE IF NOT EXISTS tutor(
 id INTEGER PRIMARY KEY CHECK(id=1), sal BLOB NOT NULL, huella BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS perfil(
 id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL UNIQUE,
 tipo TEXT NOT NULL CHECK(tipo IN ('Infantil','Adolescente')),
 animal TEXT NOT NULL, activo INTEGER NOT NULL DEFAULT 1,
 logro INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS recipiente(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 perfil INTEGER NOT NULL REFERENCES perfil ON DELETE CASCADE,
 nombre TEXT NOT NULL, ml INTEGER NOT NULL CHECK(ml BETWEEN 1 AND 3000),
 UNIQUE(perfil,nombre));
CREATE TABLE IF NOT EXISTS registro(
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 perfil INTEGER NOT NULL REFERENCES perfil ON DELETE CASCADE,
 fecha TEXT NOT NULL, origen TEXT NOT NULL,
 q INTEGER NOT NULL CHECK(q BETWEEN 1 AND 12000),
 autor TEXT NOT NULL CHECK(autor IN ('Tutor','Perfil')), editor TEXT);
CREATE INDEX IF NOT EXISTS por_dia ON registro(perfil,fecha);
"""


def privado(ruta):
    info = ruta.lstat()
    if (stat.S_ISLNK(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & 0x400
            or (stat.S_ISREG(info.st_mode) and info.st_nlink != 1)):
        raise Error("La ubicación de datos contiene un enlace.")
    if os.name != "nt" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
        raise Error("La carpeta y la base deben ser privadas.")


def abrir(*, memoria=False):
    ruta = ":memory:"
    if not memoria:
        base = Path.home()
        if os.name == "nt":
            base = base / "AppData" / "Local"
        carpeta = base / ".mi-rio"
        carpeta.mkdir(mode=0o700, exist_ok=True)
        privado(carpeta)
        ruta = carpeta / "familia.sqlite3"
        if not ruta.exists():
            ruta.touch(mode=0o600, exist_ok=False)
        privado(ruta)
    db = sqlite3.connect(ruta)
    db.row_factory = sqlite3.Row
    db.executescript(ESQUEMA)
    return db
