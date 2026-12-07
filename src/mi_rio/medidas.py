from fractions import Fraction
import unicodedata


class Error(ValueError):
    """Mensaje que se puede mostrar en pantalla."""


PARTES = {"Entero": Fraction(1), "La mitad": Fraction(1, 2),
          "Un cuarto": Fraction(1, 4), "Tres cuartos": Fraction(3, 4)}
FAUNA = {"Chungungo": "Vivo en las costas rocosas del Pacífico.",
         "Pudú": "Me refugio entre los arbustos del bosque.",
         "Monito del monte": "Trepo con ayuda de mi cola prensil."}


def etiqueta(texto):
    if not isinstance(texto, str) or len(texto) > 64:
        raise Error("Revisa el nombre.")
    texto = unicodedata.normalize("NFC", texto).strip(" ")
    if not (1 <= len(texto) <= 24 and texto[0].isalpha()
            and all(c.isalpha() or c in " 0123456789-" for c in texto)):
        raise Error("Usa hasta 24 letras, números, espacios o guiones. Empieza con letra.")
    return texto


def entero(valor, limite=3000):
    if type(valor) is not int or not 1 <= valor <= limite:
        raise Error(f"Ingresa un entero entre 1 y {limite}.")
    return valor


def cantidad(capacidad, parte):
    entero(capacidad)
    if not isinstance(parte, str) or parte not in PARTES:
        raise Error("Elige una fracción disponible.")
    # Unidad interna de un cuarto de ml. No se redondea.
    return int(4 * capacidad * PARTES[parte])


def volumen(cuartos):
    base, resto = divmod(cuartos, 4)
    return f"{base}{('', ',25', ',5', ',75')[resto]} ml"


def resumen(total):
    if total is None:
        return "Sin registros"
    extra = {1000: " · un cuarto de litro", 2000: " · medio litro",
             4000: " · un litro"}.get(total, "")
    return volumen(total) + " registrados" + extra
