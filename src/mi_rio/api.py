"""Adaptador HTTP local. El dominio y el acceso a SQLite siguen en Familia.

Una conexión por proceso, abierta/cerrada en el mismo event loop. Las rutas
async no ceden el control mientras ejecutan una operación de dominio.
"""
from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated, Literal

from fastapi import FastAPI, Path, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .datos import abrir
from .familia import Familia
from .medidas import Error, FAUNA, PARTES, cantidad, resumen, volumen

ORIGENES = [f"http://{host}:{port}" for host in ("127.0.0.1", "localhost")
            for port in (5173, 4173)]
HOSTS = {"127.0.0.1:8765", "localhost:8765"}
Id = Annotated[int, Path(ge=1, le=2**63 - 1)]
Ml = Annotated[int, Field(strict=True, ge=1, le=3000)]


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Tutor(Entrada):
    clave: str = Field(min_length=12, max_length=128, repr=False)


class NuevoPerfil(Tutor):
    nombre: str = Field(min_length=1, max_length=24)
    tipo: Literal["Infantil", "Adolescente"]
    autorizado: bool


class Permiso(Tutor):
    accion: Literal["Retirar permiso", "Autorizar", "Borrar"]


class Recipiente(Tutor):
    nombre: str = Field(min_length=1, max_length=24)
    ml: Ml


class Registro(Entrada):
    recipiente: int = Field(ge=1, le=2**63 - 1)
    parte: Literal["Entero", "La mitad", "Un cuarto", "Tres cuartos"]
    capacidad_vista: Ml
    clave: str | None = Field(default=None, min_length=12, max_length=128, repr=False)


class Correccion(Entrada):
    ml: Ml | None
    clave: str | None = Field(default=None, min_length=12, max_length=128, repr=False)


class Animal(Entrada):
    animal: Literal["Chungungo", "Pudú", "Monito del monte"]


class Juego(Entrada):
    respuesta: int = Field(ge=0, le=3000)


class FronteraLocal:
    """CORS no basta: rechazar solicitudes simples, rebinding y cuerpos grandes."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = dict(scope["headers"])
        origen = headers.get(b"origin", b"").decode("latin-1")

        async def sin_cache(message):
            if message["type"] == "http.response.start":
                message["headers"] += [(b"cache-control", b"no-store"),
                                       (b"x-content-type-options", b"nosniff")]
                # La frontera también puede rechazar antes de llegar a CORS.
                # El frontend permitido debe poder leer esos errores genéricos.
                if (origen in ORIGENES
                        and not any(k == b"access-control-allow-origin" for k, _ in message["headers"])):
                    message["headers"] += [(b"access-control-allow-origin", origen.encode("ascii")),
                                           (b"vary", b"Origin")]
            await send(message)

        async def rechazar(codigo, mensaje):
            await JSONResponse({"detail": mensaje}, status_code=codigo)(scope, receive, sin_cache)

        # Evitar que CORS y la frontera interpreten valores distintos del mismo
        # campo: dict tomaría el último, otros lectores pueden tomar el primero.
        for nombre in (b"host", b"origin", b"x-mi-rio", b"content-type", b"content-length"):
            if sum(k == nombre for k, _ in scope["headers"]) > 1:
                origen = ""
                return await rechazar(400, "Cabecera duplicada no permitida.")

        if headers.get(b"host", b"").decode("latin-1") not in HOSTS:
            return await rechazar(403, "Host local no permitido.")
        if origen not in ORIGENES:
            return await rechazar(403, "Origen local no permitido.")
        preflight = scope["method"] == "OPTIONS" and b"access-control-request-method" in headers
        if not preflight and headers.get(b"x-mi-rio") != b"local":
            return await rechazar(403, "Falta la cabecera local.")
        if scope["query_string"]:
            return await rechazar(400, "No envíes datos en la URL.")
        if scope["method"] == "POST":
            if headers.get(b"content-type", b"").split(b";")[0] != b"application/json":
                return await rechazar(415, "Se requiere JSON.")
            longitud = headers.get(b"content-length")
            if longitud is not None:
                if not longitud.isdigit():
                    return await rechazar(400, "Longitud de solicitud no válida.")
                if len(longitud) > 10 or int(longitud) > 8192:
                    return await rechazar(413, "Solicitud demasiado grande.")
            body = bytearray()
            while True:
                message = await receive()
                if message["type"] == "http.disconnect":
                    return
                bloque = message.get("body", b"")
                if len(body) + len(bloque) > 8192:
                    return await rechazar(413, "Solicitud demasiado grande.")
                body.extend(bloque)
                if not message.get("more_body", False):
                    break
            delivered = False

            async def limitado():
                nonlocal delivered
                if not delivered:
                    delivered = True
                    return {"type": "http.request", "body": bytes(body), "more_body": False}
                return await receive()

            receiver = limitado
        else:
            receiver = receive

        await self.app(scope, receiver, sin_cache)


def crear_app(*, memoria=False, hoy=date.today):
    @asynccontextmanager
    async def lifespan(app):
        db = abrir(memoria=memoria)
        app.state.familia = Familia(db, hoy)
        try:
            yield
        finally:
            db.close()

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(CORSMiddleware, allow_origins=ORIGENES,
                       allow_methods=["GET", "POST"],
                       allow_headers=["Content-Type", "X-Mi-Rio"],
                       allow_credentials=False)
    # Starlette ejecuta primero el último middleware añadido. También validar
    # Host y Origin de OPTIONS, antes de que CORS responda al preflight.
    app.add_middleware(FronteraLocal)

    @app.exception_handler(Error)
    async def dominio_error(request, error):
        return JSONResponse({"detail": str(error)}, status_code=400)

    @app.exception_handler(RequestValidationError)
    async def validacion_error(request, error):
        # Nunca devolver el cuerpo rechazado: puede contener la frase del tutor.
        return JSONResponse({"detail": "Revisa los campos y las cantidades indicadas."}, status_code=422)

    def familia(request):
        return request.app.state.familia

    def estado_perfil(f, pid):
        perfil = dict(f.perfil(pid))
        registros = [dict(r) | {"volumen": volumen(r["q"])} for r in f.dia(pid)]
        total = sum(r["q"] for r in registros) if registros else None
        recipientes = []
        for r in f.recipientes(pid):
            recipientes.append(dict(r) | {"partes": [
                {"nombre": p, "volumen": volumen(cantidad(r["ml"], p))} for p in PARTES]})
        return {"perfil": perfil, "fecha": f.hoy().isoformat(), "total": total,
                "resumen": resumen(total), "registros": registros, "recipientes": recipientes,
                "semana": [{"fecha": d, "total": q, "resumen": resumen(q)}
                           for d, q in f.semana(pid).items()]}

    @app.get("/api/estado")
    async def estado(request: Request):
        f = familia(request)
        return {"iniciado": f.iniciado(), "perfiles": [dict(p) for p in f.perfiles()],
                "fauna": FAUNA, "demo": memoria}

    @app.post("/api/tutor/iniciar")
    async def iniciar(body: Tutor, request: Request):
        familia(request).iniciar(body.clave)
        return {"ok": True}

    @app.post("/api/tutor/resumen")
    async def familiar(body: Tutor, request: Request):
        f = familia(request)
        return {"perfiles": [estado_perfil(f, p["id"]) if p["activo"] else {"perfil": dict(p)}
                             for p in f.perfiles(body.clave)]}

    @app.post("/api/perfiles")
    async def crear(body: NuevoPerfil, request: Request):
        f = familia(request)
        pid = f.crear(body.clave, body.nombre, body.tipo, body.autorizado)
        return estado_perfil(f, pid)

    @app.get("/api/perfiles/{pid}")
    async def perfil(pid: Id, request: Request):
        return estado_perfil(familia(request), pid)

    @app.post("/api/perfiles/{pid}/permiso")
    async def permiso(pid: Id, body: Permiso, request: Request):
        familia(request).administrar(body.clave, pid, body.accion)
        return {"ok": True}

    @app.post("/api/perfiles/{pid}/recipientes")
    async def recipiente(pid: Id, body: Recipiente, request: Request):
        f = familia(request)
        f.configurar(body.clave, pid, body.nombre, body.ml)
        return estado_perfil(f, pid)

    @app.post("/api/perfiles/{pid}/registros")
    async def registrar(pid: Id, body: Registro, request: Request):
        f = familia(request)
        f.registrar(pid, body.recipiente, body.parte, body.clave, body.capacidad_vista)
        return estado_perfil(f, pid)

    @app.post("/api/perfiles/{pid}/registros/{rid}")
    async def corregir(pid: Id, rid: Id, body: Correccion, request: Request):
        f = familia(request)
        f.modificar(pid, rid, body.ml, body.clave)
        return estado_perfil(f, pid)

    @app.post("/api/perfiles/{pid}/animal")
    async def elegir(pid: Id, body: Animal, request: Request):
        f = familia(request)
        f.elegir(pid, body.animal)
        return estado_perfil(f, pid)

    @app.post("/api/perfiles/{pid}/juego")
    async def juego(pid: Id, body: Juego, request: Request):
        f = familia(request)
        # Cero es una respuesta equivocada válida, nunca un registro de agua.
        f.perfil(pid)
        acierto = f.resolver(pid, body.respuesta) if body.respuesta else False
        return {"acierto": acierto, "estado": estado_perfil(f, pid)}

    return app


def main():
    import argparse
    import uvicorn

    parser = argparse.ArgumentParser(description="Mi Río: API solo para este equipo")
    parser.add_argument("--demo", action="store_true", help="Base en memoria; se borra al cerrar")
    args = parser.parse_args()
    uvicorn.run(crear_app(memoria=args.demo), host="127.0.0.1", port=8765,
                access_log=False, proxy_headers=False)


if __name__ == "__main__":
    main()
