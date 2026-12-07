# Mi Río

Prototipo familiar de escritorio para registrar agua y aprender medidas. Sin servicios externos, cámara, telemetría ni cuentas en internet.

## Ejecución

Usa Python 3.11 o posterior con Tkinter y SQLite. En Windows, abre PowerShell en esta carpeta. No necesitas pip, claves de API ni archivo .env.

```sh
python iniciar.py
```

En Linux puede hacer falta instalar el paquete de Tkinter del sistema. Comprueba la instalación con `python -m tkinter`.

## Primer recorrido

1. Como adulto, configura una frase secreta y guárdala. Crea un perfil y autoriza expresamente su uso compartido.
2. En Mi día, toca Mi vaso y Entero. Luego toca Mi botella y La mitad. Verás 500 ml registrados y la equivalencia de medio litro.
3. Corrige o deshaz una entrada de hoy. Al quitar la última aparece «Sin registros». Eso no dice cuánto bebió la persona.
4. En Mi animal, elige un acompañante y juega por una estrella. El río muestra ondas cuando hay registros. El logro depende solo del juego.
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

Repositorio: [maverick1006/Mi-rio](https://github.com/maverick1006/Mi-rio). Todavía no se ha elegido una licencia. Revisa los archivos preparados con `git diff --cached --stat` antes de subirlos. El `.gitignore` excluye bases, archivos de entorno y datos familiares locales; revisa también que no se incluyan capturas ni exportaciones con información real.
