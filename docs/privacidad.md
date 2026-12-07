# Datos y límites de confianza

## Un dispositivo compartido

Un adulto de confianza hace la primera configuración. La frase acredita al tutor local, sin verificar parentesco ni identidad. Cada alta requiere aceptación expresa. Se conserva el estado de autorización. Los perfiles activos son compartidos y cualquier persona que abra la aplicación puede seleccionarlos, ver su historial y editar sus entradas de hoy. La etiqueta Perfil identifica el modo de uso. El tutor debe entrar por Resumen familiar para que sus entradas lleven la etiqueta Tutor.

La frase se verifica en cada operación administrativa. Se guarda una sal aleatoria y una huella PBKDF2-HMAC-SHA256 de 600 000 iteraciones. No hay recuperación, bloqueo por intentos ni cambio de frase en esta versión. El resumen y las pantallas de registro como tutor vuelven al inicio tras unos dos minutos si no hay diálogo abierto. Esto no sustituye el bloqueo del dispositivo.

Los avisos son opcionales, locales y de una sola ejecución. Programar otro reemplaza el pendiente del mismo perfil; 0 lo cancela. No sobreviven al cierre. Un perfil sin permiso no recibe el aviso. No se envía información a servicios externos.

## Persistencia

La base familia.sqlite3 se guarda en AppData/Local/.mi-rio dentro del perfil de Windows, o en ~/.mi-rio en otros sistemas. Se usan permisos privados en POSIX. En Windows se heredan los permisos del usuario. La base no está cifrada. Quien acceda directamente al archivo puede leer y modificar los datos. Protege la cuenta del sistema, el disco y sus copias. Prueba inicialmente con apodos ficticios.

Cada entrada conserva el día local, recipiente y fracción originales, volumen actual, autor y último editor. No hay historial completo de cambios. Dos entradas iguales pueden ser legítimas y no se fusionan. El almacenamiento usa cuartos de mililitro exactos. Capacidades y correcciones admiten enteros de 1 a 3000 ml por operación. Es un límite de entrada, sin objetivo diario. Un día vacío se representa con None. No se permite guardar cero.

Retirar permiso oculta el perfil y bloquea nuevas operaciones hasta reautorizar. Borrar elimina perfil, recipientes y registros en una transacción. Para eliminar también la credencial del hogar, cierra todas las instancias y elimina la carpeta de datos indicada arriba. Esto destruye todos los perfiles. Las copias externas requieren borrado separado. No se garantiza borrado físico del disco.

## Antes de distribuir

### Interfaz web local

La API escucha únicamente en 127.0.0.1:8765. CORS, el origen obligatorio, Host y una cabecera no simple restringen accesos desde otras páginas; no protegen frente a procesos o usuarios maliciosos con acceso al mismo equipo. Los puertos web 5173 y 4173 son de confianza: no ejecutes otra aplicación no confiable en ellos durante el uso. No hay autenticación individual de perfiles ni cifrado HTTP/TLS. La frase del tutor se vuelve a comprobar en Python para cada operación administrativa y nunca se guarda en localStorage, sessionStorage ni cookies.

El navegador mantiene temporalmente en memoria los datos mostrados. No hay service worker ni caché de respuestas de la API. El resumen privado se cierra a los dos minutos o al ocultar la pestaña. Extensiones del navegador o software del equipo pueden leer la pantalla y los datos; usa un perfil de navegador de confianza. Las animaciones y todos los recursos se sirven localmente, sin CDN ni solicitudes externas en ejecución. La descarga de dependencias de desarrollo requiere internet al instalar.

`--demo` utiliza exclusivamente una base en memoria y no abre la base persistente. Para volver a empezar una prueba basta con reiniciar la API y recargar la pestaña. No conserves la frase ni apodos de una familia real en capturas, logs, pruebas o archivos del repositorio.

Evaluar aislamiento entre perfiles, cifrado con claves del sistema, recuperación del tutor, consentimiento verificable, accesibilidad y pruebas con familias. No hay sincronización. Una futura sincronización deberá ser voluntaria, revocable y cifrada. Las fotos quedan fuera de esta versión. Cualquier incorporación requiere permiso separado, prioridad al procesamiento local y prohibición de publicidad y entrenamiento externo.
