import tkinter as tk
from tkinter import messagebox as aviso, simpledialog as pedir
from datetime import datetime

from .medidas import Error, FAUNA, PARTES, cantidad, resumen, volumen

FONDO = "#f1f7f3"
TINTA = "#123b48"
AGUA = "#006962"


class Ventana(tk.Tk):
    def __init__(self, familia):
        super().__init__()
        self.f = familia
        self.pid = None
        self.alertas = {}
        self.title("Mi Río")
        self.geometry("850x720")
        self.minsize(720, 480)
        self.lienzo = tk.Canvas(self, bg=FONDO, highlightthickness=0)
        barra = tk.Scrollbar(self, command=self.lienzo.yview)
        barra.pack(side="right", fill="y")
        self.lienzo.pack(fill="both", expand=True)
        self.lienzo.configure(yscrollcommand=barra.set)
        self.panel = tk.Frame(self.lienzo, bg=FONDO, padx=24, pady=16)
        marco = self.lienzo.create_window(0, 0, window=self.panel, anchor="nw")
        self.lienzo.bind("<Configure>", lambda e: self.lienzo.itemconfigure(marco, width=e.width))
        self.panel.bind("<Configure>", lambda e: self.lienzo.configure(
            scrollregion=self.lienzo.bbox("all")))
        self.bind("<MouseWheel>", lambda e: self.lienzo.yview_scroll(
            -1 if e.delta > 0 else 1, "units"))
        self.inicio()
        self.after(15000, self.refrescar)

    def report_callback_exception(self, tipo, valor, traza):
        aviso.showerror("Mi Río", str(valor) if isinstance(valor, Error)
                        else "No pudimos completar la acción. Revisa el resumen antes de repetirla.")

    def refrescar(self):
        self.after(15000, self.refrescar)
        if self.grab_current():
            return
        if self.fecha != self.f.hoy() or self.version != self.f.version():
            self.inicio()
        if self.privada and (datetime.now() - self.abierta).total_seconds() >= 120:
            self.inicio()

    def texto(self, mensaje, tam=14):
        tk.Label(self.panel, text=mensaje, bg=FONDO, fg=TINTA, wraplength=630,
                 font=("Segoe UI", tam), justify="left").pack(anchor="w", pady=4)

    def fila(self):
        grupo = tk.Frame(self.panel, bg=FONDO)
        grupo.pack(fill="x")
        return grupo

    def boton(self, nombre, accion, grupo=None):
        tk.Button(grupo or self.panel, text=nombre, command=accion, bg=AGUA,
                  fg="white", relief="flat", pady=9, padx=7, cursor="hand2",
                  font=("Segoe UI", 13)).pack(side="left" if grupo else "top",
                                             expand=True, fill="x", padx=3, pady=4)

    def pagina(self, titulo, privada=False):
        self.fecha = self.f.hoy()
        self.version = self.f.version()
        self.privada = privada
        self.abierta = datetime.now()
        for hijo in self.panel.winfo_children():
            hijo.destroy()
        self.lienzo.yview_moveto(0)
        self.texto("MI RÍO    /    " + titulo, 21)
        menu = self.fila()
        self.boton("Perfiles", self.inicio, menu)
        if self.f.iniciado():
            self.boton("Resumen familiar", self.adulto, menu)
        if self.pid:
            menu = self.fila()
            self.boton("Mi día", self.dia, menu)
            self.boton("Registrar agua", self.registrar, menu)
            self.boton("Mi animal", self.animal, menu)

    def clave(self):
        return pedir.askstring("Tutor", "Frase secreta del adulto", show="*")

    def inicio(self):
        self.pid = None
        self.pagina("Nuestro hogar")
        if not self.f.iniciado():
            self.texto("Un adulto configura este dispositivo. Guarda tu frase de al menos "
                       "12 caracteres en un lugar seguro. No hay recuperación por correo.")
            self.boton("Configurar tutor", self.iniciar)
            return
        self.texto("Elige tu apodo. En este dispositivo la familia puede ver los perfiles activos.")
        for p in self.f.perfiles():
            self.boton(p["nombre"] + "  ·  " + p["animal"], lambda p=p: self.entrar(p["id"]))
        self.boton("Crear perfil con autorización", self.crear)

    def iniciar(self):
        clave = self.clave()
        if clave is None:
            return
        if pedir.askstring("Confirmación", "Repite la frase", show="*") != clave:
            raise Error("Las frases no coinciden.")
        self.f.iniciar(clave)
        self.inicio()

    def crear(self):
        clave = self.clave()
        if clave is None:
            return
        self.f.autenticar(clave)
        nombre = pedir.askstring("Perfil", "Apodo sin nombre completo")
        if nombre is None:
            return
        joven = aviso.askyesnocancel("Vista", "¿Usar vista adolescente? Elige No para la infantil.")
        if joven is None:
            return
        if aviso.askyesno("Autorización", "¿Como tutor autorizas guardar este perfil y sus "
                          "registros aquí? Cualquiera con acceso a la app puede abrirlo y "
                          "editar entradas del perfil. Puedes retirar el permiso o borrar todo.",
                          default="no"):
            self.entrar(self.f.crear(clave, nombre, "Adolescente" if joven else "Infantil", True))

    def entrar(self, pid):
        self.pid = pid
        self.dia()

    def rio(self, p, ondas=False):
        if p["tipo"] == "Adolescente":
            return
        c = tk.Canvas(self.panel, height=91, bg="#cbece6", highlightthickness=0)
        c.pack(fill="x")
        c.create_polygon(0,38,170,75,380,24,600,59,2000,14,2000,100,0,100,
                         smooth=True, fill="#3aa7ac")
        for i in range(3 if ondas else 1):
            c.create_oval(212-i*18,59-i*6,292+i*18,73+i*6,outline="white",width=2)
        color = {"Chungungo":"#815438","Pudú":"#b76736","Monito del monte":"#74615a"}[p["animal"]]
        for x in (67,113):
            c.create_oval(x-10,5 if p["animal"]=="Pudú" else 18,x+10,39,fill=color,outline="")
        c.create_oval(56,18,124,78,fill=color,outline="")
        c.create_oval(69,45,111,72,fill="#ffe3b3",outline="")
        for x in (77,103):
            c.create_oval(x-3,36,x+3,42,fill=TINTA)
        c.create_oval(84,48,96,55,fill=TINTA)
        c.create_line(84,59,90,64,96,59,smooth=True,width=2)
        c.create_text(420,28,text=p["animal"] + ("   ★" if p["logro"] else ""),
                      fill=TINTA,font=("Segoe UI",16,"bold"))

    def dia(self, nuevo=None):
        p = self.f.perfil(self.pid)
        self.pagina("Mi día · " + p["nombre"])
        filas = self.f.dia(self.pid)
        self.texto("¿Cuánta agua he registrado hoy?   " + self.fecha.strftime("%d/%m"))
        self.texto(resumen(sum(r["q"] for r in filas) if filas else None), 23)
        if not filas:
            self.texto("No hay agua anotada hoy. Esto no indica si bebiste agua o cuánto bebiste.")
        self.rio(p, bool(filas))
        if filas and filas[0]["id"] == nuevo:
            r = filas[0]
            self.texto(f"{p['animal']} · {r['origen']} equivale a {volumen(r['q'])}.")
            self.acciones(r)
        self.opciones()
        if p["tipo"] == "Adolescente":
            self.boton("Recordatorio local", self.recordar)
        self.boton("Mis últimos 7 días", self.historial)
        for r in filas:
            if r["id"] != nuevo:
                self.acciones(r)

    def acciones(self, r):
        edicion = " · corregido por " + r["editor"] if r["editor"] else ""
        self.texto(f"{r['autor']} · {r['origen']} → {volumen(r['q'])}{edicion}")
        g = self.fila()
        self.boton("Deshacer", lambda: self.editar(r, False), g)
        self.boton("Corregir cantidad", lambda: self.editar(r, True), g)

    def editar(self, r, corregir, adulto=False):
        requiere = adulto or "Tutor" in (r["autor"], r["editor"])
        clave = self.clave() if requiere else None
        if requiere and clave is None:
            return
        ml = pedir.askinteger("Corregir", "Nueva cantidad en ml enteros") if corregir else None
        if corregir and ml is None:
            return
        self.f.modificar(r["perfil"], r["id"], ml, clave)
        self.entrar(r["perfil"])

    def registrar(self, adulto=False):
        self.pagina("Registrar agua · " + self.f.perfil(self.pid)["nombre"], privada=adulto)
        self.opciones(adulto)
        for r in self.f.dia(self.pid):
            self.texto(f"Ya registrado · {r['autor']} · {volumen(r['q'])} · {r['origen']}")

    def opciones(self, adulto=False):
        self.texto("1   Elige tu recipiente" + (" · registra el tutor" if adulto else ""))
        for r in self.f.recipientes(self.pid):
            self.boton(f"{r['nombre']}    ·    {r['ml']} ml",
                       lambda r=r: self.fracciones(r, adulto))

    def fracciones(self, r, adulto):
        self.pagina("Registrar agua · " + self.f.perfil(self.pid)["nombre"], privada=adulto)
        if adulto:
            self.texto("Este registro quedará identificado como Tutor.")
        self.texto("2   ¿Qué parte de " + r["nombre"] + " quieres registrar?")
        for parte in PARTES:
            self.boton(parte + "    ·    " + volumen(cantidad(r["ml"], parte)),
                       lambda parte=parte: self.sumar(r, parte, adulto))

    def sumar(self, r, parte, adulto):
        clave = self.clave() if adulto else None
        if adulto and clave is None:
            return
        self.dia(self.f.registrar(r["perfil"], r["id"], parte, clave, r["ml"]))

    def semana(self, pid):
        for fecha, total in self.f.semana(pid).items():
            self.texto(fecha + "    ·    " + resumen(total))

    def historial(self):
        self.pagina("Últimos 7 días")
        self.texto("Sin registros significa que no hay agua anotada; no indica cuánto bebiste.")
        self.semana(self.pid)

    def recordar(self):
        minutos = pedir.askinteger("Recordatorio", "Minutos hasta el aviso único. "
                                   "Funciona con la app abierta. Usa 0 para cancelar.",
                                   minvalue=0, maxvalue=720)
        if minutos is None:
            return
        pid = self.pid
        self.cancelar(pid)
        if minutos:
            def mostrar():
                self.alertas.pop(pid, None)
                if any(p["id"] == pid for p in self.f.perfiles()):
                    aviso.showinfo("Mi Río", "Puedes revisar tu registro cuando quieras.")
            self.alertas[pid] = self.after(minutos * 60000, mostrar)

    def cancelar(self, pid):
        if pid in self.alertas:
            self.after_cancel(self.alertas.pop(pid))

    def animal(self):
        p = self.f.perfil(self.pid)
        self.pagina("Mi animal")
        self.rio(p)
        self.texto(p["animal"] + " · " + FAUNA[p["animal"]])
        for nombre in FAUNA:
            self.boton(nombre, lambda n=nombre: self.cambiar(n))
        self.texto("Aprende con medidas. Beber de más puede hacer daño. "
                   "No necesitas beber agua para jugar.")
        self.boton("★ Medidas del río" if p["logro"] else "Jugar por la estrella", self.jugar)

    def cambiar(self, nombre):
        self.f.elegir(self.pid, nombre)
        self.animal()

    def jugar(self):
        respuesta = pedir.askinteger("Medidas", "¿Cuántos ml son la mitad de 500 ml?")
        if respuesta is not None:
            acierto = self.f.resolver(self.pid, respuesta)
            aviso.showinfo("Medidas", "¡250 + 250 = 500! Ganaste la estrella." if acierto
                           else "Imagina dos vasos iguales que juntos suman 500 ml.")
            self.animal()

    def adulto(self):
        clave = self.clave()
        if clave is None:
            return
        perfiles = self.f.perfiles(clave)
        self.pid = None
        self.pagina("Resumen familiar", privada=True)
        self.texto("Hoy y los seis días anteriores · Sin registros significa que no hay agua "
                   "anotada; no indica si la persona bebió agua o cuánto bebió.")
        for p in perfiles:
            self.texto(p["nombre"], 19)
            if p["activo"]:
                self.semana(p["id"])
                self.boton("Registrar como tutor", lambda p=p: self.anotar(p))
                self.boton("Crear o ajustar recipiente", lambda p=p: self.configurar(p))
                for r in self.f.dia(p["id"]):
                    self.boton(f"Corregir · {r['autor']} · {volumen(r['q'])} · {r['origen']}",
                               lambda r=r: self.editar(r, True, True))
            else:
                self.texto("Permiso retirado · datos conservados")
            for accion in ("Retirar permiso" if p["activo"] else "Autorizar", "Borrar"):
                self.boton(accion, lambda a=accion, p=p: self.gestionar(p, a))

    def anotar(self, p):
        self.pid = p["id"]
        self.registrar(True)

    def configurar(self, p):
        nombre = pedir.askstring("Recipiente", "Nombre nuevo o exacto del que quieres ajustar")
        if nombre is None:
            return
        ml = pedir.askinteger("Capacidad", "Capacidad en ml enteros")
        if ml is None:
            return
        clave = self.clave()
        if clave is not None:
            self.f.configurar(clave, p["id"], nombre, ml)
            self.entrar(p["id"])

    def gestionar(self, p, accion):
        efecto = {"Borrar": "Elimina definitivamente el perfil y sus datos.",
                  "Retirar permiso": "Oculta el perfil y conserva los datos.",
                  "Autorizar": "La familia podrá volver a abrir el perfil."}
        if aviso.askyesno(accion, p["nombre"] + " · " + efecto[accion] + " ¿Continuar?",
                          default="no"):
            clave = self.clave()
            if clave is not None:
                self.f.administrar(clave, p["id"], accion)
                self.cancelar(p["id"])
                self.inicio()
