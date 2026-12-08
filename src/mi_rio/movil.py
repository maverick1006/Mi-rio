"""Adaptador local del WebView. Cada operación utiliza el mismo dominio que Tkinter."""
import json
from datetime import date
from .familia import Familia
from .medidas import Error, FAUNA, PARTES, cantidad, resumen, volumen


def vista(f, pid):
    registros = [dict(r, volumen=volumen(r["q"])) for r in f.dia(pid)]
    total = sum(r["q"] for r in registros) if registros else None
    recipientes = [dict(r, partes=[dict(nombre=p, volumen=volumen(cantidad(r["ml"], p)))
                                  for p in PARTES]) for r in f.recipientes(pid)]
    return dict(perfil=dict(f.perfil(pid)), fecha=f.hoy().isoformat(), registros=registros,
                total=total, resumen=resumen(total), recipientes=recipientes,
                semana=[dict(fecha=d, total=q, resumen=resumen(q)) for d, q in f.semana(pid).items()])


def operar(f, path, body):
    clave = body.get("clave")
    match path.strip("/").split("/"):
        case ["estado"]:
            return dict(iniciado=f.iniciado(), perfiles=list(map(dict, f.perfiles())), fauna=FAUNA, demo=False)
        case ["tutor", "iniciar"]:
            f.iniciar(clave)
            return dict(ok=True)
        case ["tutor", "resumen"]:
            f.autenticar(clave)
            return dict(perfiles=[vista(f, p["id"]) if p["activo"] else dict(perfil=dict(p))
                                  for p in f.perfiles(clave)])
        case ["perfiles"]:
            return vista(f, f.crear(clave, body["nombre"], body["tipo"], body["autorizado"]))
        case ["perfiles", raw, *rest]:
            pid = int(raw)
            match rest:
                case []:
                    pass
                case ["animal"]:
                    f.elegir(pid, body["animal"])
                case ["juego"]:
                    f.perfil(pid)
                    respuesta = body["respuesta"]
                    return dict(acierto=bool(respuesta and f.resolver(pid, respuesta)), estado=vista(f, pid))
                case ["permiso"]:
                    f.administrar(clave, pid, body["accion"])
                    return dict(ok=True)
                case ["recipientes"]:
                    f.configurar(clave, pid, body["nombre"], body["ml"])
                case ["registros"]:
                    f.registrar(pid, body["recipiente"], body["parte"], clave, body["capacidad_vista"])
                case ["registros", rid]:
                    f.modificar(pid, int(rid), body["ml"], clave)
                case _:
                    raise Error("Acción desconocida.")
            return vista(f, pid)
    raise Error("Acción desconocida.")


def ejecutar(db, path, payload, fecha):
    try:
        return json.dumps(dict(value=operar(Familia(db, lambda: date.fromisoformat(fecha)),
                                            path, json.loads(payload))))
    except Error as error:
        return json.dumps(dict(error=str(error)))
