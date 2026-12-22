# Anonimizador de Aules

![Versión](https://img.shields.io/badge/versión-1.1-orange)
![Estado](https://img.shields.io/badge/estado-en%20pruebas-red)
![Licencia](https://img.shields.io/badge/licencia-MIT-blue)
![Plataforma](https://img.shields.io/badge/plataforma-Windows%20%7C%20LliureX%2FLinux-lightgrey)

Herramienta para el profesorado que **anonimiza las entregas de Aules** (el Moodle de la Conselleria d'Educació de la Comunitat Valenciana) antes de subirlas a una IA para que ayude a corregir, y que **devuelve después los nombres a las notas** para subirlas a Aules.

**Seudonimiza durante la corrección y anonimiza al terminar.** Mientras corriges, cada alumno tiene un código aleatorio, y solo tú, en tu ordenador, guardas la tabla que dice quién es quién. Cuando devuelves los nombres a las notas, el programa destruye esa tabla. A partir de ese momento, las entregas y las notas que recibió la IA son **anónimas**: nadie, ni siquiera tú, puede relacionarlas con ningún alumno.

Todo el proceso se hace **en el ordenador del docente**. Ni las entregas originales ni la lista de alumnos salen de él.

> [!WARNING]
> **Versión 1.1 en pruebas.** No se ha probado lo suficiente en entornos reales. Úsala bajo tu propia responsabilidad, revisa siempre el resultado antes de subirlo a cualquier servicio y lee el [descargo de responsabilidad](#descargo-de-responsabilidad).
>
> Está pensada para **Aules (GVA)**. **No se ha probado en otras plataformas Moodle**, así que no se sabe cómo funcionará fuera de las plataformas de la GVA.

### Versión web (sin instalar nada) · en pruebas

**Dirección: https://jlcmes.github.io/AnonimizadorParaIA/**

La carpeta `docs/` contiene una versión que funciona **en el navegador**, sin instalar nada: se publica con GitHub Pages (*Settings → Pages → Deploy from a branch → main → /docs*). Todo se procesa en el navegador del docente: la página solo puede cargar sus propios archivos desde su mismo sitio y tiene prohibido enviar nada a ningún otro (cabecera *Content-Security-Policy* con `connect-src 'self'` y `form-action 'none'`).

Hace lo mismo que la versión de escritorio: lee el ZIP de Aules con Word, LibreOffice, PowerPoint, PDF, Excel, Calc, código, imágenes y comprimidos ZIP, RAR o 7z; lee con OCR las imágenes y las páginas escaneadas ([Tesseract.js](https://github.com/naptha/tesseract.js), en castellano y valenciano); y hace *Preparar notas*. Además, muestra el resultado en pantalla para revisarlo y corregirlo antes de descargarlo. Lo único que no puede hacer es borrar el ZIP de Aules de tu ordenador: bórralo tú al terminar.

La tabla de correspondencia se guarda solo en ese navegador: hay que anonimizar y preparar las notas en el mismo ordenador y navegador, o usar **Guardar copia** y **Cargar copia** para pasarla a otro. **No uses una ventana privada o de incógnito**, y no borres los datos de navegación entre los dos pasos: la tabla se perdería. La primera vez que se usa el OCR, la página carga unos 7 MB (el lector y los idiomas), que el navegador guarda para las siguientes veces.

### Tutorial paso a paso

Un ejemplo completo con capturas, de principio a fin y sin tecnicismos: **[leer el tutorial](TUTORIAL.md)** o **[descargarlo en PDF](Tutorial_anonimizador_aules.pdf)**.
En valencià: **[llegir el tutorial](TUTORIAL_va.md)** o **[descarregar-lo en PDF](Tutorial_anonimizador_aules_va.pdf)**.

Para más detalle (todas las opciones, la base legal y los problemas frecuentes): guía para el profesorado [en castellano](docs/guia-profesorado.md) · [en valencià](docs/guia-professorat.md).

---

## Qué hace

```
Aules ──ZIP──▶ Anonimizar Aules ──.md con códigos──▶ IA ──notas.csv──▶ Preparar notas ──hoja rellena──▶ Aules
                     │                                                        ▲
                     └──────── tabla código-alumno (solo en local) ───────────┘
```

**Anonimizar Aules**
- Lee el ZIP de *Descargar todas las entregas* de una tarea de Aules.
- Convierte cada entrega a Markdown: `.docx`, `.odt`, `.rtf`, `.html`, `.pdf`, `.pptx` (con las notas del orador), `.xlsx` y `.ods` de LibreOffice Calc (valores de cada hoja y lista de fórmulas), código y texto plano (`.py`, `.java`, `.sql`, `.sh`, `.ps1`, `.xml`, `.json`…), imágenes, y comprimidos `.zip`, `.rar` y `.7z` dentro de la entrega.
- **Lee con OCR, en local** ([RapidOCR](https://github.com/RapidAI/RapidOCR)), los PDF escaneados, las fotos y las capturas de pantalla que hay dentro de los Word, LibreOffice y PowerPoint. Las imágenes nunca se envían: solo su texto, anonimizado. En el texto del OCR, los nombres se buscan también de forma aproximada (por ejemplo "Mufioz" en lugar de "Muñoz"), porque el OCR se equivoca en alguna letra.
- Sustituye por un **código aleatorio nuevo en cada tarea** (A473, A118…):
  - nombres y apellidos de los alumnos, con o sin tildes y en mayúsculas;
  - formas pegadas tipo usuario: `jperez`, `juan.perez`, `JuanPerez`;
  - el nombre de un compañero que aparezca en otra entrega.
- Cambia emails, DNI/NIE y teléfonos por `[EMAIL]`, `[DNI]` y `[TELEFONO]`.
- No copia ninguna imagen a la salida, porque pueden mostrar nombres o caras.
- Guarda la tabla código-alumno de esa tarea solo en local, en la carpeta `PRIVADO/`, dentro de la carpeta del programa (en Linux, con permisos solo para tu usuario).
- Borra automáticamente las tablas con más de 30 días y ofrece borrar el ZIP original de Aules.

**Preparar notas**
- Lee el `notas.csv` que devuelve la IA (`codigo;nota;comentario`).
- Busca la tabla de esa tarea, vuelve a poner los nombres y rellena la **hoja de calificaciones fuera de línea** de Aules, lista para subirla.
- Al terminar, **borra automáticamente la tabla de correspondencia**: la sobrescribe con datos aleatorios y la elimina. Solo la conserva si la IA ha devuelto códigos que no están en la tabla, que es señal de que se ha elegido mal la tarea.
- Si algún alumno se queda sin nota o no aparece en la hoja de Aules, genera además un listado con nombres para que no se pierda nada al borrar la tabla.

## Descarga

Descarga el ZIP de tu sistema desde la página de **[Releases](../../releases/latest)**:

| Sistema | Archivo |
| --- | --- |
| Windows 10 / 11 | `anonimizador-aules-v1.1-windows.zip` |
| LliureX y otras distribuciones Linux | `anonimizador-aules-v1.1-linux.zip` |

Cada ZIP trae solo lo de su sistema. No hace falta descargar el repositorio entero (*Code → Download ZIP*); eso es para quien quiera ver o modificar el código.

## Requisitos

| | Windows | LliureX / Linux |
| --- | --- | --- |
| Sistema | Windows 10 u 11 | LliureX (probado el instalador en Ubuntu 24.04); otras distribuciones basadas en Ubuntu o Debian |
| Python | Lo instala el instalador (3.12) si no está | Python 3.9 o superior, que ya trae LliureX |
| Permisos | Usuario normal, sin administrador | Contraseña de administrador (`sudo`) solo si falta algún paquete del sistema (`python3-venv` o el descompresor de RAR) |
| Internet y disco | Solo durante la instalación: unos 300 MB de descarga y 700 MB en disco (el OCR es lo que más ocupa) | Igual |
| Archivos `.rar` | Los abre el `tar` que trae Windows 10/11; si alguno falla, instala [7-Zip](https://www.7-zip.org/) | El instalador añade `libarchive-tools` si no hay descompresor |

No hace falta saber programar. Dependencias de Python: [`pypandoc_binary`](https://pypi.org/project/pypandoc-binary/) (incluye Pandoc) y [`pymupdf4llm`](https://pypi.org/project/pymupdf4llm/).

## Instalación en Windows

1. Descarga `anonimizador-aules-v1.1-windows.zip` desde [Releases](../../releases/latest).
2. Descomprímelo, por ejemplo en `Documentos`: botón derecho → *Extraer todo…*
3. Haz doble clic en **`instalar.bat`**. Si Windows muestra "Windows protegió su PC", pulsa *Más información → Ejecutar de todas formas*.
4. Cuando termine, verás en el Escritorio dos iconos: **Anonimizar Aules** y **Preparar notas**.

## Instalación en LliureX (y otras distribuciones Linux)

1. Descarga `anonimizador-aules-v1.1-linux.zip` desde [Releases](../../releases/latest) y descomprímelo en tu carpeta personal, por ejemplo en `Documents` (clic derecho → *Extraer* → *Extraer aquí*).
2. Entra en la carpeta con el gestor de archivos (Dolphin), haz clic derecho en un espacio vacío y elige **Abrir terminal aquí** (o una opción parecida). Si no aparece, pulsa `F4` en Dolphin.
3. Escribe esto y pulsa Intro:
   ```bash
   bash instalar.sh
   ```
4. Si te pide la contraseña, es la de tu usuario de LliureX. Mientras la escribes no se ve nada en pantalla; es normal.
5. El instalador:
   - comprueba Python;
   - crea un entorno propio dentro de la carpeta (`.venv`), sin tocar el Python del sistema;
   - instala los componentes;
   - crea los lanzadores **Anonimizar Aules** y **Preparar notas** en el menú de aplicaciones y en el Escritorio.
6. Si el Escritorio muestra los iconos con un aviso o pregunta si son de confianza, elige **Marcar como ejecutable** o **Confiar y ejecutar**.

> [!NOTE]
> En los ordenadores del aula gestionados por el centro puede que tu usuario no tenga permisos de administrador. Si falta `python3-venv`, pide al coordinador TIC que lo instale (`sudo apt install python3-venv`) o usa tu portátil.

**Cómo se usa en LliureX:** arrastra el ZIP sobre el icono del Escritorio. También puedes hacer **clic derecho en el ZIP → Abrir con → Anonimizar Aules**. Para *Preparar notas*, selecciona a la vez `notas.csv` y la hoja de Aules (con la tecla `Ctrl` pulsada mientras haces clic en cada uno), y haz clic derecho → **Abrir con → Preparar notas**. Se abre una terminal (Konsole) con el progreso; pulsa Intro para cerrarla.

**Desinstalar en Linux:** borra la carpeta del programa (incluida `.venv`) y los archivos `anonimizar-aules.desktop` y `preparar-notas.desktop` de `~/.local/share/applications/` y del Escritorio.

**Actualizar a una versión nueva (Windows y Linux):** descomprime la nueva en otra carpeta y ejecuta su instalador; los iconos pasan a usar la nueva. Las tablas de las tareas que tengas a medias se quedan en la carpeta `PRIVADO` de la versión anterior: termina antes esas tareas con *Preparar notas* o copia esa carpeta `PRIVADO` dentro de la nueva.

## Uso

El [tutorial](TUTORIAL.md) ([valencià](TUTORIAL_va.md)) sigue estos pasos con un ejemplo y capturas; la guía para el profesorado ([castellano](docs/guia-profesorado.md) · [valencià](docs/guia-professorat.md)) explica cada opción con más detalle.


1. **Aules:** en la tarea, elige *Descargar todas las entregas*.
2. Arrastra el ZIP sobre **Anonimizar Aules**. Se abre la carpeta `…_anonimizado`. No vuelvas a anonimizar la misma tarea mientras esperas las notas de la IA: se generarían códigos nuevos y los que tiene la IA dejarían de servir.
3. Revisa `00_todas_las_entregas.md` y súbelo a la IA junto con el enunciado y la rúbrica. Pide las notas en este formato:
   ```
   Devuélveme un archivo notas.csv con columnas separadas por punto y coma:
   codigo;nota;comentario
   (nota sobre 10; comentario sin saltos de línea ni punto y coma; una fila por código)
   ```
   El programa no cambia la escala: si la calificación máxima de la tarea en Aules no es 10, pide la nota sobre esa máxima.
4. **Aules:** en la tarea, elige *Descargar hoja de calificaciones*. Antes hay que activar en la configuración de la tarea la *Hoja de calificaciones fuera de línea* y los *Comentarios de retroalimentación*.
5. Arrastra **a la vez** `notas.csv` y la hoja de Aules sobre **Preparar notas**. Si has corregido por tandas, puedes arrastrar varios `notas.csv` junto con la hoja.
6. Revisa las notas (sin guardar cambios en el archivo) y sube `…_RELLENA.csv` a Aules con *Subir hoja de calificaciones*.
7. *Preparar notas* ya ha borrado la tabla de correspondencia. Cuando hayas subido las notas, borra el archivo `…_RELLENA.csv`, el listado `notas_con_nombres_*.csv` si se ha creado, y el ZIP de Aules si no lo borraste al anonimizar.

> [!IMPORTANT]
> Una vez ejecutado *Preparar notas*, la tabla ya no existe. Si necesitas corregir otra vez la misma tarea con la IA, vuelve a anonimizarla desde el principio: se generan códigos nuevos.

Uso desde la línea de comandos, desde la carpeta descomprimida:

```bat
:: Windows  (--dias 0: no borrar las tablas antiguas)
py anonimizar_aules.py "Tarea 3-12345.zip" [--con-ocr | --sin-ocr] [--nia] [--dias 30] [-o carpeta_salida]
py preparar_notas.py notas.csv "Calificaciones-...-12345.csv"
```

```bash
# LliureX / Linux
./anonimizar.sh "Tarea 3-12345.zip"
./preparar_notas.sh notas.csv "Calificaciones-...-12345.csv"
# o directamente:
.venv/bin/python anonimizar_aules.py "Tarea 3-12345.zip" --nia
```

Al empezar, el programa pregunta si se anonimizan también las imágenes y los PDF escaneados (OCR, más lento). `--con-ocr` y `--sin-ocr` responden por adelantado; con `--sin-ocr` las imágenes se omiten.

`--nia` borra también los números de 8 cifras. No está activado por defecto porque borraría valores legítimos, como `11111111` en ejercicios de redes.

## Limitaciones conocidas

- **No es infalible.** No detecta nombres de personas que no han entregado la tarea (familiares, alumnos de otros grupos), ni datos personales escritos de formas no previstas. **Revisa siempre el archivo antes de subirlo.**
- **OCR:** lee bien texto impreso y capturas de pantalla, pero **muy mal la letra manuscrita**. El texto del OCR puede tener errores; la IA lo recibe marcado como tal. Cada página escaneada tarda unos segundos.
- El texto de las imágenes de un Word o un PowerPoint aparece en su sitio, pero sin la imagen: un esquema o un diagrama sin texto no se puede corregir así.
- **No acepta formatos antiguos de Office** (`.doc`, `.ppt`, `.xls`): avisa para que pidas al alumno el formato actual o lo revises a mano.
- De las hojas de cálculo (Excel y LibreOffice Calc) incluye como máximo 200 filas y 30 columnas por hoja. No incluye gráficos ni imágenes de la hoja, y las fórmulas aparecen con los nombres de función en inglés, que es como las guardan los dos programas (`SUM` = `SUMA`).
- Los `.rar` con contraseña, dañados o con enlaces sospechosos no se abren: avisa.
- **El OCR es opcional:** al empezar, el programa pregunta si se leen las imágenes (en la web, una casilla). Si no hacen falta, va mucho más rápido y las imágenes se omiten.
- Para separar nombre y apellidos supone el formato "Nombre Apellido1 Apellido2" o "Apellidos, Nombre".
- **Solo está pensada para Aules (GVA).** No se ha probado en otras plataformas Moodle: el formato del ZIP de entregas y de la hoja de calificaciones puede variar según la versión, la configuración y el idioma, así que no se sabe cómo funcionará fuera de las plataformas de la GVA.
- Incluso en Aules, el formato de la hoja de calificaciones puede cambiar con las actualizaciones. **Prueba primero con una tarea de ensayo.**
- En Linux, el instalador se ha probado en Ubuntu 24.04, pero **todavía no en un LliureX real**. Se agradecen los avisos de quien lo pruebe.

## Protección de datos

El proceso tiene dos fases:

| Fase | Estado de los datos que tiene la IA | Por qué |
| --- | --- | --- |
| Durante la corrección | **Seudonimizados** | Existe la tabla código-alumno, aunque solo en el ordenador del docente (RGPD, art. 4.5 y considerando 26). Para la IA, que no tiene la tabla, el TJUE admite que pueden no ser datos personales si no puede reidentificar a nadie por medios razonables ([C-413/23 P, EDPS v SRB, 4-9-2025](https://curia.europa.eu/juris/documents.jsf?num=C-413/23%20P)) |
| Al terminar (*Preparar notas*) | **Anónimos** | La tabla se destruye. Los códigos eran aleatorios y distintos en cada tarea, así que ya no existe ninguna forma de relacionar las entregas y las notas que recibió la IA con ningún alumno. Los datos anónimos quedan fuera del RGPD (considerando 26) |

Lo que decide si los datos son seudónimos o anónimos no es el orden de los códigos, sino que exista o no la tabla. Por eso, desde la versión 0.3:

- **destruye la tabla en cuanto se devuelven los nombres a las notas**. La sobrescribe con datos aleatorios y la borra, así que desde ese momento nadie, ni el propio docente, puede relacionar los códigos con los alumnos (RGPD, art. 5.1.e);
- borra automáticamente cualquier tabla olvidada con más de 30 días;
- usa códigos aleatorios distintos en cada tarea, así que las entregas de un alumno no se pueden enlazar a lo largo del curso;
- guarda la tabla solo en local y, en Linux, con permisos solo para el usuario;
- ofrece borrar el ZIP original de Aules, que contiene los nombres, en cuanto se ha anonimizado;
- deja que la IA solo proponga: la calificación la decide el docente (Reglamento de IA 2024/1689, anexo III, punto 3.b).

Límites de esta protección:

- El anonimato depende de que **el contenido** de las entregas no identifique al autor: un nombre que el programa no ha detectado o detalles personales lo romperían, con tabla o sin ella. Por eso hay que revisar el archivo antes de subirlo.
- Las notas que subes a Aules, lógicamente, llevan el nombre del alumno: lo que queda anónimo es lo que tiene la IA.
- En discos SSD, sobrescribir un archivo no garantiza que se destruya físicamente. Para eso, usa el cifrado de disco del sistema: BitLocker en Windows o LUKS en Linux.

Esta sección es orientativa y **no es asesoramiento jurídico**. Antes de usar la herramienta, el docente debe asegurarse de que su uso es conforme con las instrucciones de su administración educativa y de su centro. En la Generalitat Valenciana, el Delegado de Protección de Datos atiende en dpd@gva.es.

## Descargo de responsabilidad

Este software, en su **versión 1.1 en pruebas**, se proporciona **"tal cual", sin garantía de ningún tipo**, expresa o implícita, en los términos de la [licencia MIT](LICENSE).

- Es una **versión en pruebas**, publicada para que otros docentes la prueben y ayuden a mejorarla. Puede contener errores.
- **Quien lo usa lo hace bajo su exclusiva responsabilidad.** Le corresponde revisar el resultado antes de subirlo a cualquier servicio externo, comprobar las notas antes de publicarlas y cumplir la normativa de protección de datos y las instrucciones de su administración.
- El autor **no se hace responsable** de ningún daño, pérdida de datos, filtración de datos personales, calificación errónea, sanción ni de cualquier otra consecuencia derivada de su uso o de la imposibilidad de usarlo.
- Este proyecto es una iniciativa personal. **No es una herramienta oficial** ni está avalado por la Conselleria d'Educació, la Generalitat Valenciana ni ninguna otra administración, ni tiene relación con Moodle, Anthropic, OpenAI, Microsoft ni Google.
- No se ha probado en plataformas Moodle distintas de Aules (GVA); su uso en otras plataformas es experimental y queda bajo la responsabilidad de quien lo use.
- Ninguna parte de este repositorio constituye asesoramiento jurídico.

## Estructura del repositorio

```
anonimizador-aules/
├── src/                     Código común (Python)
│   ├── anonimizar_aules.py
│   └── preparar_notas.py
├── windows/                 Instalador y lanzadores de Windows + LEEME
│   ├── instalar.bat
│   ├── anonimizar.bat
│   └── preparar_notas.bat
├── linux/                   Instalador y lanzadores de LliureX/Linux + LEEME
│   ├── instalar.sh
│   ├── anonimizar.sh
│   └── preparar_notas.sh
├── docs/
│   ├── guia-profesorado.md  Guía paso a paso para el profesorado (castellano)
│   └── guia-professorat.md  Guia pas a pas per al professorat (valencià)
├── tutorial/                Imágenes del tutorial
├── TUTORIAL.md, TUTORIAL_va.md               Tutorial con un ejemplo completo
├── Tutorial_anonimizador_aules*.pdf          El tutorial en PDF
├── herramientas/
│   ├── crear_releases.py    Genera los ZIP de Windows y Linux en dist/
│   └── crear_pdf_tutorial.py  Genera los PDF del tutorial
├── README.md
└── LICENSE
```

Los lanzadores funcionan igual desde el repositorio (buscan el código en `../src`) que desde el ZIP de la release (lo buscan en su misma carpeta).

**Para publicar una versión nueva:** cambia `__version__` en los dos archivos de `src/` y ejecuta `python3 herramientas/crear_releases.py`. Los dos ZIP aparecen en `dist/`, listos para adjuntarlos a la release.

## Contribuir

Los avisos de errores y las propuestas de mejora son bienvenidos en *Issues*. Indica tu sistema (Windows o LliureX con su versión) y la plataforma Moodle. **No adjuntes nunca entregas reales, tablas de la carpeta `PRIVADO` ni datos de alumnos**: usa siempre datos inventados.

## Historial de versiones

- **1.1** (diciembre de 2026, en pruebas). El profesor elige si se anonimizan las imágenes y los PDF escaneados (OCR, más lento): casilla en la versión web y pregunta al empezar en la de escritorio (`--con-ocr` / `--sin-ocr` para no preguntar). Si no se leen, las imágenes se omiten y no llegan a la IA.
- **1.0** (diciembre de 2026, en pruebas). Revisión completa antes de publicar, por un docente y por un especialista en programación: más casos de nombres detectados (minúsculas seguidas, letras de otros alfabetos, «l·l», nombres pegados en archivos), alumnos con el mismo nombre ya no se mezclan (se usa el número de participante de Aules), hoja de Aules más flexible (columnas en otro orden, guardada con «;», en valenciano), límites contra comprimidos maliciosos, instaladores más robustos, batería de pruebas automáticas (`tests/`) y documentación revisada en castellano y valenciano. Escritorio y web pasan a llamarse igual: versión 1.0.
- **Versión web 0.7** y **escritorio 0.5.2** (diciembre de 2026, en pruebas). La web ya lee imágenes y PDF escaneados (OCR), Excel, Calc, RAR y 7z, y permite guardar y cargar una copia de la tabla. **Corrección de privacidad (web y escritorio):** cuando el OCR pierde las barras de una ruta (`C:\\Users\\jperez` leído como `lUsersjperez`), el usuario del alumno no se detectaba; ahora sí.
- **Versión web 0.6** (diciembre de 2026, en pruebas). Primera versión para el navegador en `docs/`: anonimizar (ZIP, Word, Writer, PowerPoint, PDF con texto) y Preparar notas, sin instalar nada.
- **0.5.1** (diciembre de 2026). **Corrección de privacidad:** los nombres de archivo en minúsculas (por ejemplo `entrega_marta.odt`) conservaban el nombre del alumno; ahora se anonimizan. Tutorial ilustrado con un ejemplo completo, en castellano y valenciano.
- **0.5** (diciembre de 2026). PowerPoint (`.pptx`, con notas del orador). Excel (`.xlsx`) y LibreOffice Calc (`.ods`), con valores y fórmulas. OCR local con RapidOCR para PDF escaneados, fotos y capturas dentro de los documentos, con búsqueda aproximada de nombres en el texto del OCR. Comprimidos `.rar` y `.7z` dentro de las entregas (sin seguir enlaces simbólicos). **Corrección importante:** los ZIP creados sin la marca UTF-8 hacían que los nombres con tilde no se reconocieran; ahora se leen bien. Opción `--sin-ocr`.
- **0.4** (diciembre de 2026). Windows y Linux en carpetas separadas (`windows/`, `linux/`) con el código común en `src/`. La release incluye un ZIP para cada sistema. Nuevo script `herramientas/crear_releases.py`.
- **0.3** (diciembre de 2026). Anonimiza al terminar: *Preparar notas* destruye la tabla de correspondencia al terminar (sobrescritura y borrado). Se borran automáticamente las tablas de más de 30 días. Se ofrece borrar el ZIP original de Aules. En Linux, la carpeta PRIVADO tiene permisos solo para el usuario. El listado con nombres solo se genera si hace falta.
- **0.2** (diciembre de 2026). Soporte para LliureX y Linux: instalador `instalar.sh` con entorno propio (`.venv`), lanzadores en el Escritorio y en *Abrir con*. Se abre la carpeta de resultados también en Linux. Aviso de que no se ha probado en plataformas Moodle distintas de Aules.
- **0.1** (diciembre de 2026). Primera versión en pruebas: anonimización con códigos aleatorios por tarea, conversión a Markdown, *Preparar notas* con la hoja de calificaciones de Aules e instalador automático para Windows.

## Licencia

[MIT](LICENSE) © 2026 José Luis Cebrián Márquez
