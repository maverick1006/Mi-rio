# Revisión visual y de ejecución — 8 de diciembre de 2026

## Alcance y fuentes

Revisión sobre `feat/ui-react-bitepal` después de `54af4cb`, destinada al PR hacia
`main`. Ya existían el dominio Python, SQLite, Tkinter, las 27 pruebas originales,
la API local y el frontend con cuatro vistas. Se conserva ese trabajo.

Se inspeccionó el README y el contrato de escenarios web del repositorio
[morluto/rea en d643c4c](https://github.com/morluto/rea/tree/d643c4c3caba55d41a7d6897a68ca58b172fb080).
Se usó el servidor REA disponible (6.7.0), con `capture_browser_scenario`, sobre
el build web local en Edge. No fue necesario instalar REA en Mi Río ni añadirlo
como dependencia. La revisión estática del código se hizo directamente; REA
aportó evidencia del comportamiento del artefacto web en ejecución.

Se leyeron `DESIGN.md`, las referencias de espaciado/animación, el manifiesto del
paquete `bitepal-design.skill` y la captura `screenshots/homepage.png` del paquete
proporcionado. Son referencias de diseño, no instrucciones del producto.
La captura corresponde a una página promocional con una imagen de teléfono,
no a una sesión verificable de la aplicación iOS.

El inventario automático proponía un tema negro que no coincide con la captura
clara. Se adoptaron la composición natural en menta, radios de 32/41 px, escala
de espaciado de 4 px, sombras discretas y transiciones breves. Los tokens propios
están en `frontend/src/tokens.css`. No se copiaron fuentes remotas, personajes,
calorías, corazones ni rachas de BitePal. La fauna SVG es original de Mi Río.

Los componentes React Bits `FadeContent` y `ClickSpark` se mantienen con su
[procedencia y licencia](../frontend/src/components/react-bits/README.md).
El cambio de vista usa una transición corta; tocar recipientes produce puntos,
y solo acertar el juego produce estrellas. Ondas y expresión del animal no
dependen del agua registrada. Movimiento reducido, pausa y vista sobria siguen
disponibles.

## Hallazgos corregidos

| Hallazgo | Cambio y comprobación |
|---|---|
| El preflight podía responder antes de validar Host | Frontera HTTP exterior a CORS; prueba con origen permitido y Host ajeno |
| Cabeceras duplicadas podían interpretarse de forma distinta | Rechazo de Host, Origin, X-Mi-Rio, Content-Type y Content-Length duplicados |
| Cuerpo grande copiado antes de comprobar tamaño | Límite de 8 KiB previo a copiar, con pruebas de streams y longitud declarada |
| Rechazos tempranos sin política de caché | `no-store`, `nosniff` y CORS de error limitado al origen autorizado |
| Cancelar un aviso durante la consulta de permisos no lo anulaba | Identidad por aviso; regresiones de cancelar, reemplazar y cerrar durante la espera |
| Cambiar preferencias remontaba el formulario | Clave de transición por vista/perfil; prueba de conservar la respuesta escrita |
| Respuesta familiar tardía podía reabrir una vista bloqueada | Generación invalidada al ocultar pestaña; prueba con respuesta retenida y retorno a la pestaña |
| Textos muy pequeños y objetivos táctiles estrechos | Textos secundarios ampliados, controles de 44/48 px, recipientes verticales en móvil y espacio para área segura inferior |

Los diálogos tienen nombre accesible. La navegación mueve el foco al contenido.
La política de permisos del frontend deniega cámara, micrófono y geolocalización.
Dominio, permisos y escritura SQLite siguen en Python; no hay lógica de premios
ni autorización confiada al navegador.

## Evidencia REA

Captura inicial a 390 × 844, movimiento reducido:
`ev_225656712660e134d774d0a26fb979ff32d670744335e2061916e0a3c053944c`.

Captura posterior del build, selección de perfil ficticio y recorrido de las
cuatro vistas:
`ev_4fd4b3e28afdb0b9ef3d63562bf90ffc788e1fc9f72e005be3ea51351d3631e7`.

La segunda captura completó sus cinco acciones sin omisiones ni errores de
JavaScript. Retuvo 21 eventos de red, todos en `127.0.0.1:4173` o `127.0.0.1:8765`.
Se capturaron árboles de accesibilidad y estado del almacenamiento, sin cuerpos
de solicitudes/respuestas ni valores de cabeceras. El escenario termina en la
puerta protegida del resumen familiar, sin introducir frases secretas en REA.
Se exportó un bundle local de dos registros fuera del repositorio. Los IDs
identifican esa ejecución; no son enlaces públicos ni una certificación.

## Pruebas

- Python: **44 pruebas aprobadas**, incluidas las 27 originales y 17 de API.
- Frontend: **7 pruebas aprobadas** de avisos y sus carreras asíncronas.
- `npm run build`: correcto.
- Recorrido real con Playwright/Edge: alta autorizada, 500 ml en dos registros,
  corrección, deshacer hasta «Sin registros», juego sin añadir agua, fauna,
  frase incorrecta, siete días, capacidades, autor Tutor, adolescente y aviso 0.
- Regresiones en navegador: preferencias conservan la respuesta; ocultar la
  pestaña invalida una respuesta familiar pendiente. Sin errores JavaScript ni
  peticiones externas durante el recorrido. El HTTP 400 de la frase incorrecta
  es intencional.
- Diseños a 390 y 320 px sin desbordamiento horizontal; movimiento reducido
  desactiva la animación del personaje. Capturas de escritorio y móvil revisadas.
- Pruebas y servidor `--demo` usan SQLite en memoria. Sin bases ni datos reales
  en el árbol del proyecto o entre los archivos preparados para Git.

El recorrido se conserva en `frontend/tests/browser/recorrido.js`. Requiere
`playwright-cli` y Edge instalados por separado, API `--demo` recién iniciada y
el build servido con `npm run preview`. Desde la raíz del repositorio:

```powershell
playwright-cli -s=mi-rio open http://127.0.0.1:4173 --browser=msedge
playwright-cli -s=mi-rio run-code --filename=frontend/tests/browser/recorrido.js
playwright-cli -s=mi-rio close
```

El script se niega a modificar una API persistente o un demo ya inicializado.
Sus capturas ficticias van a `test-results/`, excluido de Git. Reinicia el demo
antes de repetirlo. Las pruebas unitarias no requieren navegador.

## Límites

No se dispuso de binario de BitePal, ADB ni acceso interno a iOS. No se afirma
haber reconstruido su implementación ni probado Safari en un iPhone físico.
La emulación de tamaño en Edge no cubre teclado, VoiceOver o comportamiento
real del área segura de Safari. Estas comprobaciones quedan pendientes.

`127.0.0.1` en el iPhone apunta al iPhone, no al PC. Esta entrega sigue siendo
local al equipo Windows; no expone la API por LAN para permitir acceso móvil.
No se añade túnel ni alojamiento externo.

Esta revisión no es una auditoría exhaustiva. La base local no está cifrada,
los perfiles autorizados se comparten en el dispositivo y un proceso malicioso
del mismo equipo está fuera de la protección CORS. Continúan los límites de
[privacidad](privacidad.md), la revisión de licencias antes de distribución y
las pruebas con familias/accesibilidad antes de utilizar datos reales. Starlette
emite una advertencia de deprecación del adaptador httpx de pruebas; no afecta
al resultado, pero debe atenderse al actualizar esas dependencias.
