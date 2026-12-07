from contextlib import closing
from tkinter import messagebox

from .datos import abrir
from .familia import Familia
from .vistas import Ventana


def main():
    try:
        with closing(abrir()) as db:
            Ventana(Familia(db)).mainloop()
    except Exception:
        try:
            messagebox.showerror("Mi Río", "No se pudo abrir Mi Río. Revisa la carpeta de datos.")
        except Exception:
            print("Mi Río necesita una pantalla y Tkinter.")
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
