"""Contrato y frontera HTTP, siempre con SQLite en memoria."""
from datetime import date
import importlib.util
import unittest
from unittest.mock import patch

WEB = all(importlib.util.find_spec(name) for name in ("fastapi", "httpx"))
if WEB:
    from fastapi.testclient import TestClient
    from mi_rio.api import crear_app, FronteraLocal, ORIGENES


@unittest.skipUnless(WEB, "Instala .[web,test] para probar la API")
class Api(unittest.TestCase):
    def setUp(self):
        guard = patch("mi_rio.datos.Path.home", side_effect=AssertionError("No acceder a datos reales"))
        guard.start()
        self.addCleanup(guard.stop)
        self.app = crear_app(memoria=True, hoy=lambda: date(2026, 12, 31))
        self.client = self.enterContext(TestClient(self.app, base_url="http://127.0.0.1:8765",
            headers={"Origin": "http://127.0.0.1:5173", "X-Mi-Rio": "local"}))
        self.clave = "frase ficticia para pruebas"

    def hogar(self):
        self.assertEqual(self.client.post('/api/tutor/iniciar', json={"clave": self.clave}).status_code, 200)
        response = self.client.post('/api/perfiles', json={"clave": self.clave,
            "nombre": "Sol", "tipo": "Infantil", "autorizado": True})
        self.assertEqual(response.status_code, 200)
        self.state = response.json()
        self.pid = self.state["perfil"]["id"]
        self.base = f"/api/perfiles/{self.pid}"

    def registro(self, **extra):
        return self.client.post(self.base + '/registros', json={
            "recipiente": self.state["recipientes"][0]["id"], "parte": "Entero",
            "capacidad_vista": 250, **extra})

    def test_origen_host_y_cabecera(self):
        for headers in ({"Origin": "https://ejemplo.org"}, {"Origin": "null"},
                        {"Origin": "http://localhost:9999"}, {"Host": "atacante.test:8765"},
                        {"Host": "127.0.0.1.ejemplo.org:8765"}, {"X-Mi-Rio": ""}, {"Origin": ""}):
            with self.subTest(headers=headers):
                self.assertEqual(self.client.get('/api/estado', headers=headers).status_code, 403)
        for origin in ORIGENES:
            response = self.client.get('/api/estado', headers={"Origin": origin})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers['access-control-allow-origin'], origin)
            self.assertEqual(response.headers['cache-control'], 'no-store')

    def test_cors_preflight(self):
        for origin, status in (("http://localhost:5173", 200), ("https://externo.test", 403)):
            response = self.client.options('/api/perfiles', headers={"Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type,x-mi-rio"})
            self.assertEqual(response.status_code, status)

    def test_preflight_valida_host_antes_de_cors(self):
        response = self.client.options('/api/perfiles', headers={"Host": "externo.test:8765",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,x-mi-rio"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.headers['cache-control'], 'no-store')

    def test_rechazos_tempranos_no_cachean_y_son_legibles_desde_origen_permitido(self):
        response = self.client.post('/api/tutor/iniciar', content='no es JSON',
            headers={"Content-Type": "text/plain"})
        self.assertEqual(response.status_code, 415)
        self.assertEqual(response.headers['cache-control'], 'no-store')
        self.assertEqual(response.headers['x-content-type-options'], 'nosniff')
        self.assertEqual(response.headers['access-control-allow-origin'], 'http://127.0.0.1:5173')
        response = self.client.get('/api/estado', headers={"Origin": "https://externo.test"})
        self.assertEqual(response.status_code, 403)
        self.assertNotIn('access-control-allow-origin', response.headers)

    def test_cabeceras_ambiguas_se_rechazan(self):
        for name, values in (("Origin", ("http://127.0.0.1:5173", "https://externo.test")),
                             ("Host", ("127.0.0.1:8765", "externo.test:8765")),
                             ("X-Mi-Rio", ("local", "otro"))):
            for first, second in (values, values[::-1]):
                with self.subTest(name=name, first=first):
                    response = self.client.get('/api/estado', headers=[(name, first), (name, second)])
                    self.assertEqual(response.status_code, 400)
                    self.assertNotIn('access-control-allow-origin', response.headers)

    def test_cuerpos_y_secretos(self):
        self.assertEqual(self.client.post('/api/tutor/iniciar', content='x' * 8193,
            headers={"Content-Type": "application/json"}).status_code, 413)
        self.assertEqual(self.client.post('/api/tutor/iniciar', data={"clave": self.clave}).status_code, 415)
        response = self.client.post('/api/tutor/iniciar', json={"clave": self.clave, "extra": True})
        self.assertEqual(response.status_code, 422)
        self.assertNotIn(self.clave, response.text)
        self.assertEqual(self.client.get('/api/estado?clave=secreto').status_code, 400)
        self.assertEqual(self.client.get('/docs').status_code, 404)

    def test_estado_vacio_y_recorrido(self):
        self.hogar()
        self.assertIsNone(self.state["total"])
        self.assertEqual(self.state["resumen"], "Sin registros")
        self.assertEqual(self.registro().status_code, 200)
        botella = self.state["recipientes"][1]
        state = self.registro(recipiente=botella["id"], parte="La mitad", capacidad_vista=500).json()
        self.assertEqual(state["resumen"], "500 ml registrados · medio litro")
        self.assertEqual(len(state['semana']), 7)
        self.assertEqual(state['semana'][-1]['fecha'], '2026-12-25')
        for r in state["registros"]:
            response = self.client.post(self.base + f'/registros/{r["id"]}', json={"ml": None})
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["resumen"], "Sin registros")

    def test_validacion_estricta_no_escribe(self):
        self.hogar()
        for changes in ({"recipiente": True}, {"capacidad_vista": "250"},
                        {"capacidad_vista": 0}, {"capacidad_vista": 3001},
                        {"parte": "Otra"}, {"autor": "Tutor"}, {"clave": "corta"}):
            with self.subTest(changes=changes):
                self.assertEqual(self.registro(**changes).status_code, 422)
        self.assertIsNone(self.client.get(self.base).json()["total"])
        self.assertEqual(self.client.get('/api/perfiles/0').status_code, 422)

    def test_tutor_protegido_y_frase_no_persistida(self):
        self.hogar()
        self.assertEqual(self.client.post('/api/tutor/resumen', json={"clave": "frase equivocada"}).status_code, 400)
        self.assertEqual(self.client.post('/api/tutor/resumen', json={}).status_code, 422)
        state = self.registro(clave=self.clave).json()
        r = state['registros'][0]
        self.assertEqual(r['autor'], 'Tutor')
        self.assertEqual(self.client.post(self.base + f'/registros/{r["id"]}', json={"ml": None}).status_code, 400)
        response = self.client.post(self.base + f'/registros/{r["id"]}', json={"ml": 125, "clave": self.clave})
        self.assertEqual(response.json()['registros'][0]['editor'], 'Tutor')
        family = self.client.post('/api/tutor/resumen', json={"clave": self.clave})
        self.assertEqual(family.status_code, 200)
        self.assertNotIn(self.clave, family.text)
        self.assertNotIn('huella', family.text)

    def test_permiso_y_borrado(self):
        self.hogar()
        self.registro()
        self.assertEqual(self.client.post(self.base + '/permiso', json={"accion": "Borrar"}).status_code, 422)
        self.assertEqual(self.client.post(self.base + '/permiso', json={"accion": "Retirar permiso", "clave": self.clave}).status_code, 200)
        self.assertEqual(self.client.get('/api/estado').json()['perfiles'], [])
        self.assertEqual(self.registro().status_code, 400)
        self.assertEqual(self.client.get(self.base).status_code, 400)
        self.client.post(self.base + '/permiso', json={"accion": "Autorizar", "clave": self.clave})
        self.assertEqual(self.client.get(self.base).status_code, 200)
        self.client.post(self.base + '/permiso', json={"accion": "Borrar", "clave": self.clave})
        self.assertEqual(self.client.post('/api/tutor/resumen', json={"clave": self.clave}).json()['perfiles'], [])

    def test_capacidades_obsoletas(self):
        self.hogar()
        response = self.client.post(self.base + '/recipientes', json={"clave": self.clave, "nombre": "Mi vaso", "ml": 400})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.registro().status_code, 400)
        self.assertIsNone(self.client.get(self.base).json()['total'])

    def test_logro_solo_juego_y_fauna(self):
        self.hogar()
        self.assertEqual(self.registro().json()['perfil']['logro'], 0)
        self.assertFalse(self.client.post(self.base + '/juego', json={"respuesta": 0}).json()['acierto'])
        self.assertFalse(self.client.post(self.base + '/juego', json={"respuesta": 125}).json()['acierto'])
        result = self.client.post(self.base + '/juego', json={"respuesta": 250}).json()
        self.assertTrue(result['acierto'])
        self.assertEqual(result['estado']['perfil']['logro'], 1)
        self.assertEqual(result['estado']['total'], 1000)
        self.assertEqual(self.client.post(self.base + '/animal', json={"animal": "Pudú"}).json()['perfil']['animal'], 'Pudú')

    def test_reinicio_demo_no_conserva_datos(self):
        self.hogar()
        with TestClient(crear_app(memoria=True), base_url='http://127.0.0.1:8765',
                        headers={"Origin": "http://127.0.0.1:5173", "X-Mi-Rio": "local"}) as other:
            self.assertFalse(other.get('/api/estado').json()['iniciado'])


@unittest.skipUnless(WEB, "Instala .[web,test] para probar la API")
class LimitesDeCuerpo(unittest.IsolatedAsyncioTestCase):
    async def ejecutar(self, bloques, longitud=None):
        enviados = []
        consumidos = []
        recibidos_por_app = []
        headers = [(b"host", b"127.0.0.1:8765"), (b"origin", b"http://127.0.0.1:5173"),
                   (b"x-mi-rio", b"local"), (b"content-type", b"application/json")]
        if longitud is not None:
            headers.append((b"content-length", longitud))
        scope = {"type": "http", "method": "POST", "query_string": b"", "headers": headers}

        async def receive():
            i = len(consumidos)
            if i >= len(bloques):
                raise AssertionError("No debe leer más bloques de los necesarios")
            consumidos.append(i)
            return {"type": "http.request", "body": bloques[i], "more_body": i + 1 < len(bloques)}

        async def app(scope, receive, send):
            recibidos_por_app.append(await receive())
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"{}"})

        async def send(message):
            enviados.append(message)

        await FronteraLocal(app)(scope, receive, send)
        return enviados, consumidos, recibidos_por_app

    async def test_rechaza_longitud_excesiva_sin_leer_el_cuerpo(self):
        enviados, consumidos, recibidos = await self.ejecutar([], b"8193")
        self.assertEqual(enviados[0]["status"], 413)
        self.assertEqual(consumidos, [])
        self.assertEqual(recibidos, [])

    async def test_limita_stream_sin_confiar_en_content_length(self):
        for longitud in (None, b"1"):
            enviados, consumidos, recibidos = await self.ejecutar([b"a" * 4000, b"b" * 4193, b"x"], longitud)
            self.assertEqual(enviados[0]["status"], 413)
            self.assertEqual(consumidos, [0, 1])
            self.assertEqual(recibidos, [])

    async def test_limite_exacto_entrega_todos_los_bloques_una_vez(self):
        enviados, consumidos, recibidos = await self.ejecutar([b"a" * 4096, b"b" * 4096])
        self.assertEqual(enviados[0]["status"], 200)
        self.assertEqual(consumidos, [0, 1])
        self.assertEqual(recibidos, [{"type": "http.request", "body": b"a" * 4096 + b"b" * 4096,
                                    "more_body": False}])

    async def test_longitud_malformada_se_rechaza_sin_leer(self):
        for longitud in (b"-1", b"no", b"1, 2"):
            enviados, consumidos, recibidos = await self.ejecutar([], longitud)
            self.assertEqual(enviados[0]["status"], 400)
            self.assertEqual(consumidos, [])
            self.assertEqual(recibidos, [])
