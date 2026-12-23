<p align="center">
  <strong>Language:</strong>
  <a href="README.md">English</a> |
  <a href="README.ko.md">한국어</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.ja.md">日本語</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.ru.md">Русский</a>
</p>

Este documento es una traducción automática con IA de la versión en inglés. Si hay diferencias, prevalece la versión en inglés.

# AVD

<p align="center">
  <a href="https://github.com/metapbl/AVD/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/metapbl/AVD?style=flat-square"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue?style=flat-square"></a>
  <a href="#requisitos"><img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white"></a>
  <a href="#requisitos"><img alt="Platform: Windows | macOS" src="https://img.shields.io/badge/platform-Windows_%7C_macOS-lightgrey?style=flat-square"></a>
</p>

Un descargador de vídeo y audio en Python basado en yt-dlp — compatible con YouTube y más de 1000 sitios.

## Funciones

AV Downloader es una aplicación de escritorio (PySide6) que pone [yt-dlp](https://github.com/yt-dlp/yt-dlp) detrás de una ventana, para descargar sin usar la línea de comandos.

- Descargas de vídeo y audio (MP3/M4A) con los metadatos y la miniatura incrustados en el archivo
- Una ventana de calidad: mejor calidad, máxima compatibilidad (H.264 + AAC), cada resolución, MP3 o M4A; recuerda tu última elección
- Varias descargas a la vez con cola, y progreso, velocidad y tiempo restante en directo
- Listas de reproducción: elige solo los elementos que quieras (hasta 500)
- Normalización del volumen MP3 (ReplayGain sin pérdidas) con el paquete incluido `gaindb`
- Cookies de inicio de sesión (Firefox o cookies.txt) para vídeos que tu propia cuenta puede ver, como los que tienen restricción de edad
- Enlaces desde el portapapeles, Ctrl+V, arrastrar y soltar, o varias líneas a la vez
- Temas oscuro y claro; seis idiomas (English, 한국어, 简体中文, 日本語, Español, Русский)
- Mantiene yt-dlp actualizado por sí misma y nunca sobrescribe un archivo con el mismo nombre

## Capturas de pantalla

<table>
  <tr><th>Claro</th><th>Oscuro</th></tr>
  <tr>
    <td><img alt="Ventana principal: cuatro descargas — una al 42 %, una completada con los botones Abrir y Reproducir, un error con Reintentar y Detalles, y una en espera en la cola (Claro)" src="docs/images/main-light-v5.png"></td>
    <td><img alt="Ventana principal: cuatro descargas — una al 42 %, una completada con los botones Abrir y Reproducir, un error con Reintentar y Detalles, y una en espera en la cola (Oscuro)" src="docs/images/main-dark-v5.png"></td>
  </tr>
  <tr>
    <td><img alt="Ventana de calidad: filas de mejor calidad, máxima compatibilidad, cada resolución, MP3 y M4A con resolución, códec y tamaño (Claro)" src="docs/images/format-light-v5.png"></td>
    <td><img alt="Ventana de calidad: filas de mejor calidad, máxima compatibilidad, cada resolución, MP3 y M4A con resolución, códec y tamaño (Oscuro)" src="docs/images/format-dark-v5.png"></td>
  </tr>
</table>

Generadas con datos de ejemplo por `tools/make_screenshots.py`; las pantallas muestran la interfaz en inglés.

## Requisitos

- **Windows 11** (la versión publicada es para Windows x64). **macOS 14 o posterior**: compila la app en tu Mac con un solo comando o ejecútala desde el código fuente (PySide6 6.12 necesita macOS 14). No se distribuye una app de macOS ya hecha. La ejecución desde el código fuente también se comprobó en macOS 13 con PySide6 6.11.3. Linux no es compatible: allí no funciona abrir la carpeta de descargas.
- **ffmpeg / ffprobe** en el PATH — para combinar, convertir a MP3/M4A e incrustar etiquetas.
- **Node.js** en el PATH — opcional en general, pero necesario para YouTube, que obliga a yt-dlp a resolver un desafío de JavaScript ([yt-dlp EJS](https://github.com/yt-dlp/yt-dlp/wiki/EJS)). Deno o Bun también sirven.
- **Python 3.12 o posterior** — solo para ejecutar desde el código fuente.

Instalar ffmpeg y Node.js en Windows:

```powershell
winget install Gyan.FFmpeg
winget install OpenJS.NodeJS
```

Esto instala ambos y los añade al PATH; abre una terminal nueva después. Las [compilaciones de Gyan](https://www.gyan.dev/ffmpeg/builds/) son otra forma de obtener ffmpeg.

En macOS, el comando de compilación de más abajo los instala por ti. Para ejecutar desde el código fuente en un Mac con Apple Silicon, instálalos con [Homebrew](https://brew.sh):

```bash
brew install ffmpeg node
```

Esto instala ffmpeg, ffprobe y Node.js y los pone en el PATH. En un Mac con Intel, Homebrew no tiene compilaciones listas y tarda horas en compilarlas; descarga ffmpeg y ffprobe de [evermeet.cx](https://evermeet.cx/ffmpeg/) y Node.js de [nodejs.org](https://nodejs.org/).

## Instalación

### Versión publicada (Windows x64)

1. Descarga `AVD-v{versión}-win64.zip` desde [Releases](https://github.com/metapbl/AVD/releases) y descomprímelo donde quieras. Obtendrás una carpeta `AVD`.
2. Instala ffmpeg y Node.js (consulta [Requisitos](#requisitos)). No están incluidos.
3. Ejecuta `AVD\AVD.exe`. No hace falta Python.

Los ajustes se guardan en `config.json` junto a `AVD.exe`, así que si mueves la carpeta, los ajustes se mueven con ella.

### App para macOS (compilada en tu Mac)

No hay una app de macOS ya hecha. Este comando la compila en tu Mac a partir de la última versión publicada:

- Necesita macOS 14 o posterior.
- Puede pedir la contraseña del Mac (para instalar Python y Node.js) y abrir una ventana para instalar las Command Line Tools de Apple; pulsa **Instalar**.
- En un Mac con Apple Silicon sin ffmpeg, instala primero [Homebrew](https://brew.sh).
- La primera vez tarda varios minutos.

```bash
curl -fsSL https://raw.githubusercontent.com/metapbl/AVD/main/tools/build_macos.sh | bash
```

Instala solo lo que falta — Python 3.13 de python.org y Node.js de nodejs.org tras comprobar sus firmas, y ffmpeg (Homebrew en Apple Silicon; en Intel, archivos de evermeet.cx comprobados con un SHA-256 fijo, guardados en `~/Library/Application Support/AVD/bin`) —, compila la última versión publicada y abre `AVD.app` desde `/Applications` (o `~/Applications`). La configuración se guarda en `~/Library/Application Support/AVD`. Para actualizar, vuelve a ejecutar el comando; la configuración se conserva. La app no está firmada y es para el Mac que la compiló. Puedes leer el script antes: [tools/build_macos.sh](tools/build_macos.sh)

### Desde el código fuente

Windows (PowerShell):

```powershell
git clone https://github.com/metapbl/AVD.git
cd AVD
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
```

macOS (Terminal):

```bash
git clone https://github.com/metapbl/AVD.git
cd AVD
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
```

Esto crea un entorno virtual e instala en él los paquetes de la aplicación.

## Inicio rápido

Windows:

```powershell
venv\Scripts\python main.py
```

macOS:

```bash
venv/bin/python main.py
```

Se abre una ventana titulada **AV Downloader** con su versión, en el idioma de tu sistema, con una lista vacía y una indicación para añadir enlaces. Copia el enlace de un vídeo, pulsa **Ctrl+V** en la ventana, elige una calidad y pulsa **Descargar**. El archivo se guarda en tu carpeta `Downloads`; cuando termina, **Abrir carpeta** lo muestra.

## Uso

- **Añadir enlaces** — el botón **Añadir enlaces**, Ctrl+V, o arrastra los enlaces a la ventana. Cada enlace abre la ventana de calidad por turnos; un enlace de lista de reproducción abre una lista para elegir.
- **Calidad** — *Mejor calidad (automática)* deja elegir a yt-dlp; *Máxima compatibilidad* elige un MP4 H.264 + AAC que se reproduce casi en cualquier sitio; MP3 y M4A guardan solo el audio.
- **Ajustes** — carpeta de destino, número de descargas simultáneas (se recomienda 1–3), cookies de inicio de sesión, normalización del volumen MP3, comprobación automática de actualizaciones de yt-dlp, idioma y tema. Los cambios se aplican al pulsar **Guardar**, sin reiniciar.
- **Archivos** — nunca se sobrescribe un archivo con el mismo nombre; el nuevo se guarda como `Title (1).mp4`. Durante la descarga aparece una carpeta de trabajo `.avd_*` en la carpeta de destino, que desaparece cuando termina el elemento. Las carpetas de trabajo que quedan tras un cierre inesperado se eliminan un día después, al iniciar la aplicación.
- **Ayuda** — el botón **Ayuda** o F1 abre una breve guía de cada función dentro de la app. En macOS también se abre desde el menú **Ayuda** de la barra de menús; ⇧⌘/ abre ese menú. Puede quedarse abierta mientras usas la ventana principal.

## Cookies de inicio de sesión

Los vídeos que requieren una cuenta con sesión iniciada, como los que tienen restricción de edad, se pueden descargar con las cookies de tu propia cuenta. Actívalo en **Ajustes > Cookies de inicio de sesión**; está desactivado por defecto.

- **Leer de Firefox** — inicia sesión en el sitio (YouTube u otros) en Firefox y elige esta opción. Es la forma más sencilla.
- **Archivo cookies.txt** — para Chrome, Edge y otros navegadores, exporta las cookies a un archivo y elígelo. En Windows, Chrome y Edge cifran las cookies para su propio uso, así que no se pueden leer directamente.

Cómo crear cookies.txt (Chrome, Edge):

1. Instala la extensión **Get cookies.txt LOCALLY** desde la Chrome Web Store (la que recomienda la documentación de yt-dlp). Algunas extensiones con nombres parecidos han enviado cookies a otros sitios, así que comprueba el nombre con cuidado.
2. Abre una **ventana privada (Incógnito/InPrivate)** e inicia sesión en el sitio. Las cookies de una ventana normal las sustituye pronto el sitio, y el archivo exportado deja de servir.
3. En esa ventana, pulsa la extensión y usa **Export** para exportar las cookies del sitio; después cierra la ventana privada.
4. En AVD, elige el archivo con **Examinar** junto a **Archivo cookies.txt**.

Conviene saber:

- cookies.txt contiene tu inicio de sesión. No lo compartas y bórralo cuando termines.
- AVD no copia ni guarda cookies y nunca modifica tu cookies.txt. En los ajustes solo se guardan el método elegido y la ruta del archivo.
- Descargar mucho en poco tiempo con una cuenta con sesión iniciada puede hacer que el sitio limite esa cuenta.
- El contenido protegido con DRM no se descarga, ni siquiera con cookies ([Política de distribución](#política-de-distribución)).

## Estado del proyecto

- Desarrollado y probado en **Windows 11**, tanto desde el código fuente como con la versión publicada. Cada cambio ejecuta una batería de pruebas automáticas (pytest).
- **macOS**: el comando de compilación se comprobó en una máquina virtual (Intel macOS 26, VMware) y en runners de GitHub Actions (macOS 15, Apple Silicon e Intel); la ejecución desde el código fuente, en una máquina virtual (Intel macOS 13, VMware). macOS 14 no se ha probado. No hay una app de macOS ya hecha.
- La interfaz en coreano es la original. El inglés es una traducción con IA revisada por el desarrollador; 简体中文, 日本語, Español y Русский son traducciones automáticas con IA. Las correcciones son bienvenidas (ver abajo).
- Lo desarrolla una sola persona con asistentes de IA. Las funciones aún cambian entre versiones; consulta [CHANGELOG.md](CHANGELOG.md).

## Ayuda y contribuciones

- **Preguntas y errores** — abre una [issue](https://github.com/metapbl/AVD/issues). Si es un error de descarga, incluye el texto de **Detalles** del elemento que falló.
- **Pull requests** — las correcciones de traducción y los arreglos pequeños son bienvenidos. Para cambios mayores, abre primero una issue para acordar el enfoque.
- **Antes de enviar un pull request**, ejecuta las pruebas y el linter:

  Windows:

  ```powershell
  venv\Scripts\python -m pip install -r requirements-dev.txt
  venv\Scripts\python -m pytest
  venv\Scripts\ruff check .
  ```

  macOS:

  ```bash
  venv/bin/python -m pip install -r requirements-dev.txt
  venv/bin/python -m pytest
  venv/bin/ruff check .
  ```

  Esto instala las herramientas de desarrollo, ejecuta todas las pruebas y revisa el estilo del código; los tres comandos deben terminar sin errores.
- **Las traducciones** están en `i18n/avd_{idioma}.ts` y se pueden editar con Qt Linguist (`pyside6-linguist` del entorno virtual). Después de editarlas, regenera los archivos `.qm`. Windows:

  ```powershell
  venv\Scripts\python tools/update_translations.py
  ```

  macOS:

  ```bash
  venv/bin/python tools/update_translations.py
  ```

  Esto actualiza los archivos `.ts` a partir del código y regenera los `.qm`; confirma ambos.
- Las reglas del proyecto y las notas de diseño están en [AGENTS.md](AGENTS.md) y [docs/](docs/) (en coreano).

## Seguridad

Informa de las vulnerabilidades de forma privada a través de GitHub: pestaña **Security** del repositorio → **Report a vulnerability**. No abras una issue pública para ellas.

## Política de distribución

**Distribución gratuita.** El autor distribuye AVD gratis como código abierto en GitHub y no lo vende ni ofrece ediciones de pago. Esto solo describe cómo lo distribuye el autor y no añade ninguna restricción a las licencias de abajo.

**Sin elusión de DRM.** No se añadirán funciones que ayuden a eludir DRM (medidas técnicas de protección) o a acceder sin permiso a contenido de pago o restringido, y las peticiones de funciones se juzgan según esta política. Las [cookies de inicio de sesión](#cookies-de-inicio-de-sesión) son para contenido que tu propia cuenta ya puede ver; eso no es acceso no autorizado, y el contenido protegido con DRM sigue sin descargarse.

## Descargo de responsabilidad

Usa esta herramienta para estudio personal y copias de seguridad. Cumplir las condiciones de uso de cada sitio y la ley de derechos de autor es tu responsabilidad; úsala solo dentro de lo que permite la ley y bajo tu propio riesgo.

Este software se ofrece "tal cual", **sin ninguna garantía**, incluidas las garantías implícitas de comerciabilidad o idoneidad para un fin concreto (las cláusulas de ausencia de garantía de MIT y de LGPL-2.1).

## Créditos

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — el motor de descarga
- [PySide6](https://doc.qt.io/qtforpython-6/) (Qt for Python) — la interfaz gráfica
- [requests](https://requests.readthedocs.io/) — miniaturas y comprobación de actualizaciones
- [psutil](https://pypi.org/project/psutil/) — detener los procesos hijos de ffmpeg/Node al cancelar
- [numpy](https://numpy.org/) — análisis del volumen en `gaindb`
- [GainDB](https://github.com/metapbl/GainDB) — normalización del volumen MP3, derivada de mp3gain

## Licencia

AVD usa una licencia por carpeta.

- **AVD en sí** — `MIT`. Consulta [LICENSE](LICENSE) para el texto y [NOTICE](NOTICE) para los avisos de copyright y de terceros.
- **El paquete incluido `gaindb/`** — `LGPL-2.1-or-later`. Contiene código adaptado de mp3gain (LGPL-2.1-or-later), así que se distribuye en las mismas condiciones. Consulta [gaindb/LICENSE](gaindb/LICENSE), [gaindb/NOTICE](gaindb/NOTICE) y [gaindb/THIRD_PARTY_LICENSES](gaindb/THIRD_PARTY_LICENSES). Original: <https://github.com/metapbl/GainDB> (versión incluida 1.6.1).

AVD solo llama a las funciones públicas de `gaindb.api`, así que es una "obra que usa la biblioteca" según la §5 de la LGPL-2.1 y su licencia MIT no se ve afectada — igual que al usar PySide6 (LGPLv3) mediante enlace dinámico. Dónde obtener el código fuente de PySide6 y Qt está en la sección de PySide6 de [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES). Para cumplir la LGPL, la versión publicada mantiene `gaindb/` como archivos `.py` normales que puedes sustituir por tu propia versión, y cada versión en GitHub incluye el archivo de código fuente de su etiqueta.
