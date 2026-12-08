# Mi Río

Prototipo familiar local para registrar agua y aprender medidas. Interfaz web React animada y alternativa de escritorio Tkinter sobre el mismo dominio Python y SQLite. Sin servicios externos, cámara, telemetría ni cuentas en internet.

## Interfaz React en Windows

Requisitos: Python 3.11 o posterior (con Tkinter para las pruebas originales) y Node.js 22.12 o posterior. La instalación inicial descarga dependencias; después, el uso es local y no necesita internet. Abre PowerShell en la raíz del repositorio.

### Preparar el backend una vez

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[web,test]"
```

### Terminal 1: API de prueba sin guardar datos

```powershell
.\.venv\Scripts\python.exe -m mi_rio.api --demo
```

La API escucha únicamente en `127.0.0.1:8765`. `--demo` crea un hogar vacío en memoria: puedes configurar un tutor y perfiles ficticios; al cerrar se borra todo. No toca la base real del escritorio. Para usar la base persistente local, revisa primero [los límites de privacidad](docs/privacidad.md) y omite `--demo`. No cambies el host a `0.0.0.0` ni publiques estos servidores en internet.

### Terminal 2: interfaz

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Abre **http://127.0.0.1:5173**. Se incluye `localhost` como origen permitido, pero `127.0.0.1` evita diferencias de resolución IPv6 en Windows. Si un puerto está ocupado, el comando falla en lugar de cambiarlo silenciosamente. Cierra los servidores con Ctrl+C.

Para comprobar el frontend compilado, con la API aún abierta:

```powershell
cd frontend # solo si todavía estás en la raíz
npm.cmd run build
npm.cmd run preview
```

Abre **http://127.0.0.1:4173**. `preview` sirve para revisar localmente el build, no para desplegar un servicio público.

### Recorrido web

1. Configura el tutor y crea un perfil con apodo y autorización expresa.
2. En Mi día, toca Mi vaso → Entero; luego Mi botella → La mitad. El resumen muestra **500 ml registrados · medio litro**. Puedes corregir y deshacer entradas de hoy; no hay metas de consumo.
3. En Mi animal, elige fauna chilena y resuelve el juego. La estrella depende solo del juego. El animal siempre está bien, incluso sin registros.
4. En Resumen familiar, introduce la frase para ver hoy y seis días anteriores. Cada cambio de permisos, capacidad o registro del tutor vuelve a pedirla. Retirar permiso conserva datos; borrar elimina el perfil y sus registros.
5. Vista sobria está disponible para todos y se activa inicialmente al elegir un adolescente. Pausar animaciones y la preferencia del sistema de movimiento reducido desactivan los efectos. Los avisos son opcionales, de una sola vez en esta pestaña; 0 cancela. Cerrar o recargar la pestaña los descarta. El navegador puede retrasarlos si está en segundo plano.

El paisaje y la fauna SVG son ilustraciones originales. Las transiciones FadeContent y los efectos ClickSpark se integran desde [React Bits](frontend/src/components/react-bits/README.md), con código y licencia incluidos; no se cargan desde una CDN. Su licencia MIT + Commons Clause permite incorporarlos en esta app, con restricciones para redistribuir los componentes por separado.

## API y frontera local

`src/mi_rio/api.py` es un adaptador: conserva las reglas en `Familia`, las medidas y equivalencias en `medidas.py`, las credenciales en `seguridad.py` y la persistencia en `datos.py`. React no calcula logros, permisos ni totales. Las solicitudes usan JSON con tipos estrictos, campos adicionales prohibidos y límite de 8 KiB.

- CORS solo permite `http://localhost` o `http://127.0.0.1` en puertos 5173 y 4173, sin comodines ni cookies.
- Además se exige el origen permitido y la cabecera `X-Mi-Rio: local`; se valida `Host` contra localhost/127.0.0.1:8765. Esto impide escrituras simples desde otras páginas y reduce el riesgo de DNS rebinding. No autentica procesos maliciosos del mismo equipo.
- La frase viaja solo en cuerpos POST locales, no en URLs, cookies ni almacenamiento del navegador. Los errores de validación no repiten entradas ni frases. Las respuestas llevan `Cache-Control: no-store` y no hay logs de acceso, documentación remota, fuentes externas ni exportadores de telemetría.
- Los datos activos siguen siendo compartidos en el dispositivo. El resumen del tutor se oculta tras dos minutos o al ocultar la pestaña; esto no sustituye el bloqueo del sistema.
- Un proceso de API y una conexión SQLite, con operaciones de dominio serializadas en su event loop. Es un prototipo doméstico; no usar múltiples workers ni tratarlo como servidor multiusuario.

## Verificación de la versión híbrida

En la raíz, tras instalar los extras:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
cd frontend
npm.cmd test
npm.cmd run build
```

Se conservan las 27 pruebas anteriores y se agregan pruebas de API (origen, host, JSON, autorización, fracciones, capacidades, juego y aislamiento de la base de prueba). Todas usan SQLite en memoria. Sin extras web, las pruebas de API se omiten explícitamente; las 27 originales siguen disponibles sin dependencias externas. Las pruebas JavaScript verifican avisos, cancelación, reemplazo, permisos y limpieza al cerrar. No usar datos reales para capturas o pruebas.

## Alternativa Tkinter

Usa Python 3.11 o posterior con Tkinter y SQLite. En Windows, abre PowerShell en esta carpeta. No necesitas pip, claves de API ni archivo .env.

```sh
python iniciar.py
```

En Linux puede hacer falta instalar el paquete de Tkinter del sistema. Comprueba la instalación con `python -m tkinter`.

## Primer recorrido

1. Como adulto, configura una frase secreta y guárdala. Crea un perfil y autoriza expresamente su uso compartido.
2. En Mi día, toca Mi vaso y Entero. Luego toca Mi botella y La mitad. Verás 500 ml registrados y la equivalencia de medio litro.
3. Corrige o deshaz una entrada de hoy. Al quitar la última aparece «Sin registros». Eso no dice cuánto bebió la persona.
4. En Mi animal, elige un acompañante y juega por una estrella. En React, las ondas ambientales no dependen de los registros. El logro depende solo del juego.
5. En Resumen familiar, revisa hoy y los seis días anteriores. Puedes registrar como tutor, ajustar capacidades por nombre, suspender permisos o borrar perfiles.

Los adolescentes tienen una vista sin dibujo y un aviso opcional de una sola vez mientras la app permanece abierta. Cero cancela el aviso. Programar otro reemplaza el anterior para ese perfil; no se conserva al cerrar la app.

## Arquitectura

| Archivo en src/mi_rio | Responsabilidad |
|---|---|
| medidas.py | Validación, fracciones, equivalencias y fauna |
| seguridad.py | Derivación y comprobación de la frase |
| datos.py | Ruta privada, conexión y esquema SQLite |
| familia.py | Casos de uso, permisos, transacciones y consultas parametrizadas |
| vistas.py | Pantallas Tkinter, dibujos y avisos |
| __main__.py | Composición y cierre de recursos |

La interfaz llama a Familia. Una interfaz móvil puede reutilizar los casos de uso y adaptar la ruta de datos y los avisos. La capa de aplicación todavía depende de SQLite.

## Pruebas

Desde la raíz del repositorio, ejecuta `python -m unittest discover -v`. Las pruebas usan bases en memoria y los recordatorios se comprueban sin esperar ni abrir ventanas. No crean bases de datos en disco. Revisa [privacidad y límites](docs/privacidad.md) antes de probar con datos reales.

La raíz contiene `iniciar.py`, `pyproject.toml`, `src/mi_rio/`, `tests/` y `docs/`.
Se conserva el punto de entrada `mi-rio = "mi_rio.__main__:main"` para instalaciones del paquete; ejecutar `iniciar.py` no requiere instalarlo. Tkinter y SQLite son componentes de Python; setuptools solo se utiliza para construir el paquete.

## Publicación

La [revisión con REA y la referencia visual](docs/revision-rea.md) documenta los
hallazgos, tokens adoptados, 44 pruebas Python, 7 pruebas frontend, build y
recorrido de navegador reproducible. La API sigue escuchando exclusivamente
en `127.0.0.1`; no hay conexiones externas durante el uso de la aplicación.

**iPhone:** el diseño se comprueba a tamaños móviles, pero esta entrega se
ejecuta en Windows. `localhost` en el teléfono no conecta con el PC. No se ha
expuesto la API en la red ni probado Safari/VoiceOver en un iPhone físico.

Repositorio: [maverick1006/Mi-rio](https://github.com/maverick1006/Mi-rio). Todavía no se ha elegido una licencia. Revisa los archivos preparados con `git diff --cached --stat` antes de subirlos. El `.gitignore` excluye bases, archivos de entorno y datos familiares locales; revisa también que no se incluyan capturas ni exportaciones con información real.
## Aplicación móvil con Capacitor

Desde frontend/ ejecuta npm ci y npm run sync:mobile. Esta variante empaqueta el dominio Python, SQLite, las ilustraciones y el intérprete WebAssembly. La preparación inicial descarga tres módulos de Pyodide y comprueba su SHA-256. El uso cotidiano funciona en el dispositivo con la API del PC apagada.

Para probar el build en un navegador del mismo equipo, ejecuta desde frontend/:

    npm run build:mobile
    python -m http.server 4180 --bind 127.0.0.1 --directory dist

Abre http://127.0.0.1:4180. Para Safari en iPhone sirve únicamente dist/ en un origen HTTPS de prueba que controles, con un certificado de confianza para el teléfono. Cada origen conserva su propia familia. Para la prueba sin servidor web usa la aplicación Capacitor instalada.

- Android: tras sync:mobile, ejecuta npx cap open android y selecciona un dispositivo o emulador en Android Studio.
- iOS: en macOS con Xcode y CocoaPods, ejecuta npm ci, npm run sync:mobile y npx cap open ios. Selecciona equipo de firma y dispositivo en Xcode.
- En ambos, crea un apodo ficticio autorizado, registra vaso entero y media botella, vuelve a abrir la aplicación y verifica los 500 ml. Deshaz ambos y comprueba «Sin registros». Revisa también las cuatro vistas en vertical y horizontal, teclado, texto grande y área inferior de Safari.

El worker ejecuta Familia con el esquema SQLite del escritorio. Cada escritura confirma la imagen de la base en una transacción IndexedDB. Las escrituras concurrentes detectadas se rechazan para evitar perder cambios. Borrar el almacenamiento de la app elimina esta familia. La base local carece de cifrado propio.

En el resumen protegido se puede compartir una copia cifrada de siete días por archivo, usando la misma frase de tutor en ambos dispositivos. La persona elige el destino. La copia recibida es de consulta y se reemplaza en memoria al volver a leerla. No mezcla entradas entre hogares ni duplica registros. El autor y editor de cada entrada se conservan en la base de origen. No hay sincronización automática.

Antes de distribuir quedan instalación en hardware real, VoiceOver, pruebas del selector/entrega de archivos en ambos sistemas, firma, iconos de publicación, revisión de privacidad, copias del sistema y fichas de tienda. La preparación de los proyectos nativos en Windows no genera un IPA firmado.
