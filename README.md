# Moodle Anonymizer · Anonimizador para Moodle

![Version](https://img.shields.io/badge/version-1.3-orange)
![Status](https://img.shields.io/badge/status-beta-red)
![License](https://img.shields.io/badge/license-MIT-blue)
![Platform](https://img.shields.io/badge/platform-Web%20%7C%20Windows%20%7C%20Linux-lightgrey)

**[English](#english) · [Castellano](#castellano) · [Valencià](#valencià)**

---

## English

A tool for teachers that **anonymizes the submissions of a Moodle assignment** before you upload them to an AI for help with grading, and then **puts the names back on the grades** so you can upload them to Moodle.

**It pseudonymizes while you grade and anonymizes when you finish.** While you are grading, each student has a random code, and only you, on your own computer, keep the table that says who is who. When you put the names back on the grades, the program destroys that table. From then on, the submissions and grades the AI received are **anonymous**: nobody, not even you, can link them to a student.

Everything happens **on the teacher's computer**. Neither the original submissions nor the class list ever leave it.

> [!WARNING]
> **Version 1.3, beta.** It has not been tested enough in real settings. Use it at your own risk, always check the result before uploading it to any service, and read the [disclaimer](#disclaimer).
>
> It works with the submissions ZIP and the grading worksheet that Moodle downloads. It was created for Aules, the Moodle used by schools in the Valencian Community (Spain). Moodle sites can differ in version, settings and language, so **try it first with a practice assignment**.

### Web version (nothing to install)

**https://jlcmes.github.io/MoodleAnonymizer/**

It runs entirely in your browser, in English, Spanish or Valencian: the language is chosen from your browser's main language, and you can change it with the buttons at the top. The page can only load its own files from its own site and is not allowed to send anything anywhere else (*Content-Security-Policy* with `connect-src 'self'` and `form-action 'none'`).

The matching table is kept only in that browser. Anonymize and prepare the grades on the same computer and in the same browser, or use **Save a copy** and **Load a copy** to move it to another one. **Do not use a private or incognito window**, and do not clear your browsing data between the two steps: the table would be lost. The first time you use OCR, the page loads about 7 MB.

### How to use it

1. **Moodle:** in the assignment, choose *Download all submissions*. Do not unpack the ZIP.
2. Drop the ZIP on **1 · Anonymize the submissions**. Untick the images box if you do not need OCR: it is much faster.
3. **Check the text**, download `00_all_submissions.md`, and upload it to the AI with the assignment instructions and the rubric. Ask for the grades in this format:
   ```
   Give me a grades.csv file with columns separated by semicolons:
   code;grade;comment
   (grade: only a number out of 10, no letters or %; comments without line breaks or semicolons; one row per code)
   ```
   The program does not change the scale: if the maximum grade in Moodle is not 10, ask for grades out of that maximum.
4. **Moodle:** in the assignment, choose *Download grading worksheet*. First turn on *Offline grading worksheet* and *Feedback comments* in the assignment settings.
5. Drop `grades.csv` and the worksheet **together** on **2 · Prepare grades**. You get the worksheet filled in (`…_FILLED.csv`), and the matching table is deleted.
6. Check the grades and upload the file with *Upload grading worksheet*.
7. Delete the `_FILLED.csv` file, the list with names (if one was created) and the Moodle ZIP.

> [!IMPORTANT]
> Do not anonymize the same assignment again while you wait for the AI's grades: new codes would be created and the AI's codes would no longer work.

📘 **Step-by-step tutorial with pictures:** [read it here](TUTORIAL_en.md) or [download it as a PDF](Tutorial_moodle_anonymizer_en.pdf).

### What it does

- Converts each submission to Markdown: Word, LibreOffice, HTML, PDF, PowerPoint (with speaker notes), Excel and Calc (values and formulas), code and plain text, images, and `.zip`, `.rar` and `.7z` files inside the submission. The desktop version also reads `.rtf`.
- **Reads images and scanned pages with OCR, locally.** Images are never sent: only their text, anonymized. In OCR text, names are also matched approximately, because OCR gets some letters wrong.
- Replaces with a **random code, new for each assignment** (A473, A118…): students' first and last names, with or without accents; username-like forms such as `jsmith`, `smithj` or `john.smith`; common spelling variants (O'Brien / OBrien, Müller / Mueller, van der Berg / vanderberg); names written in Chinese, Arabic, Hindi and other scripts, as they appear in Moodle; and a classmate's name when it appears in another submission.
- Replaces email addresses, Spanish ID numbers, US Social Security numbers written with dashes, and phone numbers in the usual formats with `[EMAIL]`, `[ID NUMBER]` and `[PHONE]`.
- Fills in the Moodle grading worksheet and then destroys the matching table. It keeps the table only if something needs fixing: codes that are not in it, or grades that are not a number or are above the maximum.
- Automatically deletes tables older than 30 days.

### Desktop version

Download the ZIP for your system from [Releases](../../releases/latest) and unpack it:

| System | File | Install |
| --- | --- | --- |
| Windows 10 / 11 | `moodle-anonymizer-v1.3-windows.zip` | Double-click **`install.bat`**. If you see "Windows protected your PC", choose *More info → Run anyway* |
| Linux (Ubuntu, Debian and similar) | `moodle-anonymizer-v1.3-linux.zip` | Open a terminal in the folder and type `bash install.sh` |

It installs Python if needed (Windows) and its components (about 300 MB), and creates two Desktop icons: **Anonymize submissions** and **Prepare grades**. Then drag the Moodle ZIP onto the first one, and `grades.csv` together with the grading worksheet onto the second. Do not move or delete the folder: the icons use it.

```bash
# from the unpacked folder (Windows: py instead of .venv/bin/python)
.venv/bin/python anonimizar_aules.py "Assignment 3-12345.zip" --lang en [--con-ocr | --sin-ocr] [--nia] [--dias 30] [-o folder]
.venv/bin/python preparar_notas.py grades.csv "Grades-Assignment 3-12345.csv" --lang en
```

`--con-ocr` / `--sin-ocr`: read images, or skip them. `--nia`: also remove 8-digit numbers. `--dias`: delete tables older than that many days (0 = never).

### Known limitations

- **It is not infallible.** It does not detect the names of people who did not submit the assignment (relatives, students from other groups) or personal data written in unexpected ways. **Always check the file before uploading it.**
- **Nicknames and other spellings are not detected**: if Moodle says *William* and he signs as *Bill*, "Bill" stays. The same goes for a name written in a different alphabet from the one in Moodle.
- **Single names in lower case are left alone** (*emily*), and so are very short usernames (*kle*), because they could be ordinary words. The opposite also happens: if a student is called *Mark* or *May*, those words are replaced when they start with a capital letter.
- **ID and phone numbers:** it recognizes Spanish IDs, US Social Security numbers with dashes, and phone numbers with the usual separators or an international prefix. It does not remove student numbers, dates of birth or addresses.
- **Grades must be plain numbers.** Letter grades (B+), percentages and marks on another scale are not copied to the worksheet: the program tells you which ones.
- To separate first and last names it assumes "First Last1 Last2" or "Last, First". The particles it ignores (*de*, *van*, *von*…) are mostly Spanish and European.
- **OCR** reads printed text and screenshots well, but handwriting very badly. The web version's OCR is set up for Spanish and Catalan/Valencian; it also reads English, with more mistakes.
- A diagram without text inside a document cannot be graded this way.
- Old Office formats (`.doc`, `.ppt`, `.xls`) are not accepted. Spreadsheets are limited to 200 rows and 30 columns per sheet, without charts.

### Data protection

| Stage | Status of the data the AI has | Why |
| --- | --- | --- |
| While grading | **Pseudonymized** | The code-student table exists, though only on the teacher's computer (GDPR, Art. 4(5) and Recital 26) |
| When finished (*Prepare grades*) | **Anonymous** | The table is destroyed. The codes were random and different for each assignment, so they can no longer be linked to any student. Anonymous data falls outside the GDPR (Recital 26) |

This depends on **the content** of the submissions not identifying the author, which is why you must check the file before uploading it. On SSD drives, overwriting a file does not guarantee that it is physically destroyed: use disk encryption (BitLocker, LUKS). The AI only makes suggestions: the grade is the teacher's decision.

This section is for guidance and **is not legal advice**. Before using the tool, make sure its use complies with the law in your country and the rules of your school.

### Disclaimer

This software, in its **beta version 1.3**, is provided **"as is", without warranty of any kind**, express or implied, under the terms of the [MIT license](LICENSE).

- **You use it entirely at your own risk.** It is your responsibility to check the result before uploading it to any external service, to check the grades before publishing them, and to comply with data protection law and your school's instructions.
- The author **accepts no liability** for any damage, data loss, leak of personal data, wrong grade, penalty or any other consequence of using it or being unable to use it.
- This is a personal project. **It is not an official tool**, it is not endorsed by any public administration, and it has no connection with Moodle, Anthropic, OpenAI, Microsoft or Google.

### Contributing

Bug reports and suggestions are welcome in *Issues*. Say which system and which Moodle version you use. **Never attach real submissions, tables from the private folder or student data**: always use made-up data.

There is a single program for all languages. The code is written in Spanish and the translations are in `src/textos_en.py`, `docs/js/textos_en.js` and `docs/js/textos_va.js`; `tests/test_idiomas.py` fails if any of them falls out of date.

**License:** [MIT](LICENSE) © 2026 José Luis Cebrián Márquez

---

## Castellano

Herramienta para el profesorado que **anonimiza las entregas de una tarea de Moodle** (incluida **Aules**, el Moodle de la Conselleria d'Educació de la Comunitat Valenciana) antes de subirlas a una IA para que ayude a corregir, y que **devuelve después los nombres a las notas** para subirlas a Moodle. En esta página, donde pone «Aules» sirve igual cualquier Moodle.

**Seudonimiza durante la corrección y anonimiza al terminar.** Mientras corriges, cada alumno tiene un código aleatorio, y solo tú, en tu ordenador, guardas la tabla que dice quién es quién. Cuando devuelves los nombres a las notas, el programa destruye esa tabla. A partir de ese momento, las entregas y las notas que recibió la IA son **anónimas**: nadie, ni siquiera tú, puede relacionarlas con ningún alumno.

Todo el proceso se hace **en el ordenador del docente**. Ni las entregas originales ni la lista de alumnos salen de él.

> [!WARNING]
> **Versión 1.3 en pruebas.** No se ha probado lo suficiente en entornos reales. Úsala bajo tu propia responsabilidad, revisa siempre el resultado antes de subirlo a cualquier servicio y lee el [descargo de responsabilidad](#descargo-de-responsabilidad).
>
> Funciona con el ZIP de entregas y la hoja de calificaciones que descarga Moodle. Se creó para Aules (GVA); cada Moodle puede cambiar en versión, configuración e idioma, así que **prueba primero con una tarea de ensayo**.

#### Versión web (sin instalar nada) · en pruebas

**Dirección: https://jlcmes.github.io/MoodleAnonymizer/**

La carpeta `docs/` contiene una versión que funciona **en el navegador**, sin instalar nada: se publica con GitHub Pages (*Settings → Pages → Deploy from a branch → main → /docs*). Todo se procesa en el navegador del docente: la página solo puede cargar sus propios archivos desde su mismo sitio y tiene prohibido enviar nada a ningún otro (cabecera *Content-Security-Policy* con `connect-src 'self'` y `form-action 'none'`).

Está en castellano, valenciano e inglés: se pone sola en el idioma principal del navegador y se puede cambiar con los botones de arriba.

Hace lo mismo que la versión de escritorio: lee el ZIP de Aules con Word, LibreOffice, PowerPoint, PDF, Excel, Calc, código, imágenes y comprimidos ZIP, RAR o 7z; lee con OCR las imágenes y las páginas escaneadas ([Tesseract.js](https://github.com/naptha/tesseract.js), en castellano y valenciano); y hace *Preparar notas*. Además, muestra el resultado en pantalla para revisarlo y corregirlo antes de descargarlo. Lo único que no puede hacer es borrar el ZIP de Aules de tu ordenador: bórralo tú al terminar.

La tabla de correspondencia se guarda solo en ese navegador: hay que anonimizar y preparar las notas en el mismo ordenador y navegador, o usar **Guardar copia** y **Cargar copia** para pasarla a otro. **No uses una ventana privada o de incógnito**, y no borres los datos de navegación entre los dos pasos: la tabla se perdería. La primera vez que se usa el OCR, la página carga unos 7 MB (el lector y los idiomas), que el navegador guarda para las siguientes veces.

#### Tutorial paso a paso

Un ejemplo completo con capturas, de principio a fin y sin tecnicismos: **[leer el tutorial](TUTORIAL.md)** o **[descargarlo en PDF](Tutorial_anonimizador_moodle.pdf)**.
En valencià: **[llegir el tutorial](TUTORIAL_va.md)** o **[descarregar-lo en PDF](Tutorial_anonimizador_moodle_va.pdf)**.

Para más detalle (todas las opciones, la base legal y los problemas frecuentes): guía para el profesorado [en castellano](docs/guia-profesorado.md) · [en valencià](docs/guia-professorat.md).

---

### Qué hace

```
Aules ──ZIP──▶ Anonimizar Moodle ──.md con códigos──▶ IA ──notas.csv──▶ Preparar notas ──hoja rellena──▶ Aules
                     │                                                        ▲
                     └──────── tabla código-alumno (solo en local) ───────────┘
```

**Anonimizar Moodle**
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
- Al terminar, **borra automáticamente la tabla de correspondencia**: la sobrescribe con datos aleatorios y la elimina. Solo la conserva si hay algo por corregir: códigos que no están en la tabla (señal de que se ha elegido mal la tarea) o notas que no son un número o pasan de la máxima.
- Si algún alumno se queda sin nota o no aparece en la hoja de Aules, genera además un listado con nombres para que no se pierda nada al borrar la tabla.

### Descarga

Descarga el ZIP de tu sistema desde la página de **[Releases](../../releases/latest)**:

| Sistema | Archivo |
| --- | --- |
| Windows 10 / 11 | `anonimizador-moodle-v1.3-windows.zip` |
| LliureX y otras distribuciones Linux | `anonimizador-moodle-v1.3-linux.zip` |

Cada ZIP trae solo lo de su sistema. No hace falta descargar el repositorio entero (*Code → Download ZIP*); eso es para quien quiera ver o modificar el código.

### Requisitos

| | Windows | LliureX / Linux |
| --- | --- | --- |
| Sistema | Windows 10 u 11 | LliureX (probado el instalador en Ubuntu 24.04); otras distribuciones basadas en Ubuntu o Debian |
| Python | Lo instala el instalador (3.12) si no está | Python 3.9 o superior, que ya trae LliureX |
| Permisos | Usuario normal, sin administrador | Contraseña de administrador (`sudo`) solo si falta algún paquete del sistema (`python3-venv` o el descompresor de RAR) |
| Internet y disco | Solo durante la instalación: unos 300 MB de descarga y 700 MB en disco (el OCR es lo que más ocupa) | Igual |
| Archivos `.rar` | Los abre el `tar` que trae Windows 10/11; si alguno falla, instala [7-Zip](https://www.7-zip.org/) | El instalador añade `libarchive-tools` si no hay descompresor |

No hace falta saber programar. Dependencias de Python: [`pypandoc_binary`](https://pypi.org/project/pypandoc-binary/) (incluye Pandoc) y [`pymupdf4llm`](https://pypi.org/project/pymupdf4llm/).

### Instalación en Windows

1. Descarga `anonimizador-moodle-v1.3-windows.zip` desde [Releases](../../releases/latest).
2. Descomprímelo, por ejemplo en `Documentos`: botón derecho → *Extraer todo…*
3. Haz doble clic en **`instalar.bat`**. Si Windows muestra "Windows protegió su PC", pulsa *Más información → Ejecutar de todas formas*.
4. Cuando termine, verás en el Escritorio dos iconos: **Anonimizar Moodle** y **Preparar notas**.

### Instalación en LliureX (y otras distribuciones Linux)

1. Descarga `anonimizador-moodle-v1.3-linux.zip` desde [Releases](../../releases/latest) y descomprímelo en tu carpeta personal, por ejemplo en `Documents` (clic derecho → *Extraer* → *Extraer aquí*).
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
   - crea los lanzadores **Anonimizar Moodle** y **Preparar notas** en el menú de aplicaciones y en el Escritorio.
6. Si el Escritorio muestra los iconos con un aviso o pregunta si son de confianza, elige **Marcar como ejecutable** o **Confiar y ejecutar**.

> [!NOTE]
> En los ordenadores del aula gestionados por el centro puede que tu usuario no tenga permisos de administrador. Si falta `python3-venv`, pide al coordinador TIC que lo instale (`sudo apt install python3-venv`) o usa tu portátil.

**Cómo se usa en LliureX:** arrastra el ZIP sobre el icono del Escritorio. También puedes hacer **clic derecho en el ZIP → Abrir con → Anonimizar Moodle**. Para *Preparar notas*, selecciona a la vez `notas.csv` y la hoja de Aules (con la tecla `Ctrl` pulsada mientras haces clic en cada uno), y haz clic derecho → **Abrir con → Preparar notas**. Se abre una terminal (Konsole) con el progreso; pulsa Intro para cerrarla.

**Desinstalar en Linux:** borra la carpeta del programa (incluida `.venv`) y los archivos `anonimizar-moodle.desktop` y `preparar-notas.desktop` de `~/.local/share/applications/` y del Escritorio.

**Actualizar a una versión nueva (Windows y Linux):** descomprime la nueva en otra carpeta y ejecuta su instalador; los iconos pasan a usar la nueva. Las tablas de las tareas que tengas a medias se quedan en la carpeta `PRIVADO` de la versión anterior: termina antes esas tareas con *Preparar notas* o copia esa carpeta `PRIVADO` dentro de la nueva.

### Uso

El [tutorial](TUTORIAL.md) ([valencià](TUTORIAL_va.md)) sigue estos pasos con un ejemplo y capturas; la guía para el profesorado ([castellano](docs/guia-profesorado.md) · [valencià](docs/guia-professorat.md)) explica cada opción con más detalle.


1. **Aules:** en la tarea, elige *Descargar todas las entregas*.
2. Arrastra el ZIP sobre **Anonimizar Moodle**. Se abre la carpeta `…_anonimizado`. No vuelvas a anonimizar la misma tarea mientras esperas las notas de la IA: se generarían códigos nuevos y los que tiene la IA dejarían de servir.
3. Revisa `00_todas_las_entregas.md` y súbelo a la IA junto con el enunciado y la rúbrica. Pide las notas en este formato:
   ```
   Devuélveme un archivo notas.csv con columnas separadas por punto y coma:
   codigo;nota;comentario
   (nota: solo un número sobre 10; comentario sin saltos de línea ni punto y coma; una fila por código)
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

### Limitaciones conocidas

- **No es infalible.** No detecta nombres de personas que no han entregado la tarea (familiares, alumnos de otros grupos), ni datos personales escritos de formas no previstas. **Revisa siempre el archivo antes de subirlo.**
- **No detecta apodos ni otras formas del nombre** que no estén en Moodle (*Paco* si en Moodle es *Francisco*), ni un nombre escrito en otro alfabeto. Tampoco un nombre suelto en minúsculas (*rosa*), porque puede ser una palabra corriente.
- **Las notas tienen que ser números.** Las letras, los porcentajes y las notas sobre otra escala no se pasan a la hoja: el programa dice cuáles son.
- **OCR:** lee bien texto impreso y capturas de pantalla, pero **muy mal la letra manuscrita**. El texto del OCR puede tener errores; la IA lo recibe marcado como tal. Cada página escaneada tarda unos segundos.
- El texto de las imágenes de un Word o un PowerPoint aparece en su sitio, pero sin la imagen: un esquema o un diagrama sin texto no se puede corregir así.
- **No acepta formatos antiguos de Office** (`.doc`, `.ppt`, `.xls`): avisa para que pidas al alumno el formato actual o lo revises a mano.
- De las hojas de cálculo (Excel y LibreOffice Calc) incluye como máximo 200 filas y 30 columnas por hoja. No incluye gráficos ni imágenes de la hoja, y las fórmulas aparecen con los nombres de función en inglés, que es como las guardan los dos programas (`SUM` = `SUMA`).
- Los `.rar` con contraseña, dañados o con enlaces sospechosos no se abren: avisa.
- **El OCR es opcional:** al empezar, el programa pregunta si se leen las imágenes (en la web, una casilla). Si no hacen falta, va mucho más rápido y las imágenes se omiten.
- Para separar nombre y apellidos supone el formato "Nombre Apellido1 Apellido2" o "Apellidos, Nombre".
- **Cada Moodle puede ser distinto:** el formato del ZIP de entregas y de la hoja de calificaciones puede variar según la versión, la configuración y el idioma. Reconoce las hojas en castellano, valenciano e inglés.
- Incluso en Aules, el formato de la hoja de calificaciones puede cambiar con las actualizaciones. **Prueba primero con una tarea de ensayo.**
- En Linux, el instalador se ha probado en Ubuntu 24.04, pero **todavía no en un LliureX real**. Se agradecen los avisos de quien lo pruebe.

### Protección de datos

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

### Descargo de responsabilidad

Este software, en su **versión 1.3 en pruebas**, se proporciona **"tal cual", sin garantía de ningún tipo**, expresa o implícita, en los términos de la [licencia MIT](LICENSE).

- Es una **versión en pruebas**, publicada para que otros docentes la prueben y ayuden a mejorarla. Puede contener errores.
- **Quien lo usa lo hace bajo su exclusiva responsabilidad.** Le corresponde revisar el resultado antes de subirlo a cualquier servicio externo, comprobar las notas antes de publicarlas y cumplir la normativa de protección de datos y las instrucciones de su administración.
- El autor **no se hace responsable** de ningún daño, pérdida de datos, filtración de datos personales, calificación errónea, sanción ni de cualquier otra consecuencia derivada de su uso o de la imposibilidad de usarlo.
- Este proyecto es una iniciativa personal. **No es una herramienta oficial** ni está avalado por la Conselleria d'Educació, la Generalitat Valenciana ni ninguna otra administración, ni tiene relación con Moodle, Anthropic, OpenAI, Microsoft ni Google.
- Ninguna parte de este repositorio constituye asesoramiento jurídico.

### Estructura del repositorio

```
anonimizador-moodle/
├── src/                     Código común (Python)
│   ├── anonimizar_aules.py
│   ├── preparar_notas.py
│   ├── palabras_comunes.py  Palabras corrientes del inglés, para no confundirlas con usuarios
│   └── idioma.py, textos_en.py   Idioma y textos en inglés
├── windows-en/, linux-en/   Lo mismo en inglés: se generan con crear_instaladores_en.py
├── windows/                 Instalador y lanzadores de Windows + LEEME
│   ├── instalar.bat
│   ├── anonimizar.bat
│   └── preparar_notas.bat
├── linux/                   Instalador y lanzadores de LliureX/Linux + LEEME
│   ├── instalar.sh
│   ├── anonimizar.sh
│   └── preparar_notas.sh
├── docs/                    Versión web (js/textos_en.js y js/textos_va.js: traducciones) y guías
│   ├── guia-profesorado.md  Guía paso a paso para el profesorado (castellano)
│   └── guia-professorat.md  Guia pas a pas per al professorat (valencià)
├── tutorial/                Imágenes del tutorial
├── TUTORIAL.md, TUTORIAL_va.md               Tutorial con un ejemplo completo
├── Tutorial_anonimizador_moodle*.pdf          El tutorial en PDF
├── herramientas/
│   ├── crear_releases.py    Genera los ZIP de Windows y Linux en dist/, en español y en inglés
│   ├── crear_instaladores_en.py  Genera los instaladores en inglés a partir de los españoles
│   ├── crear_imagenes_tutorial.py  Dibuja las imágenes del tutorial
│   └── crear_pdf_tutorial.py  Genera los PDF del tutorial
├── README.md
└── LICENSE
```

Los lanzadores funcionan igual desde el repositorio (buscan el código en `../src`) que desde el ZIP de la release (lo buscan en su misma carpeta).

**Para publicar una versión nueva:** cambia `__version__` en los dos archivos de `src/` y ejecuta `python3 herramientas/crear_releases.py`. Los cuatro ZIP (español e inglés) aparecen en `dist/`, listos para adjuntarlos a la release.

### Contribuir

Los avisos de errores y las propuestas de mejora son bienvenidos en *Issues*. Indica tu sistema (Windows o LliureX con su versión) y la plataforma Moodle. **No adjuntes nunca entregas reales, tablas de la carpeta `PRIVADO` ni datos de alumnos**: usa siempre datos inventados.

### Historial de versiones

- **1.3** (diciembre de 2026, en pruebas). Revisión con nombres de alumnado de todo el mundo, probada con una clase inventada de 84 alumnos. **Corrección importante en *Preparar notas*:** si los comentarios de la IA llevaban muchas comas, podía poner como nota el número del código; ya no. Si hay notas que no son un número (B+, 85%, 17/20) o que pasan de la máxima, avisa y **no borra la tabla**, para poder repetir. **Corrección de privacidad:** reconoce muchas más formas de los nombres: O'Brien / OBrien, Müller / Mueller, Wałęsa / Walesa, van der Berg / vanderberg, usuarios como `smithj`, apellidos muy cortos (Le, Do, Ng) y nombres en chino, árabe o hindi. También teléfonos de otros países. Confunde menos palabras corrientes con nombres. El icono del Escritorio pasa a llamarse *Anonimizar Moodle*. Tutorial en inglés.
- **1.2** (diciembre de 2026, en pruebas). En inglés: la web está en castellano, valenciano e inglés (según el idioma del navegador) y el programa de escritorio en castellano e inglés (`--lang`), con instaladores propios en cada idioma. Un solo código para todos los idiomas, con pruebas que avisan si falta una traducción. Se presenta para Moodle en general y reconoce las hojas de calificaciones de un Moodle en inglés.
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

### Licencia

[MIT](LICENSE) © 2026 José Luis Cebrián Márquez

---

## Valencià

Ferramenta per al professorat que **anonimitza els lliuraments d'una tasca de Moodle** (inclosa **Aules**, el Moodle de la Conselleria d'Educació) abans de pujar-los a una IA perquè ajude a corregir, i que **torna després els noms a les notes** per a pujar-les a Moodle.

Mentre corregeixes, cada alumne té un codi aleatori i només tu, en el teu ordinador, guardes la taula que diu qui és qui. En tornar els noms a les notes, el programa destruïx eixa taula i el que va rebre la IA queda **anònim**. Tot es fa **en l'ordinador del docent**.

> [!WARNING]
> **Versió 1.3, en proves.** Usa-la sota la teua responsabilitat, revisa sempre el resultat abans de pujar-lo a cap servei i llig el [descàrrec de responsabilitat](#descargo-de-responsabilidad) (en castellà). Fes primer una prova amb una tasca d'assaig.

- **Versió web, sense instal·lar res i en valencià:** https://jlcmes.github.io/MoodleAnonymizer/
- **Tutorial pas a pas:** [llegir-lo](TUTORIAL_va.md) o [descarregar-lo en PDF](Tutorial_anonimizador_moodle_va.pdf)
- **Guia completa:** [guia per al professorat](docs/guia-professorat.md)
- **Versió d'escriptori** (Windows i LliureX): [Releases](../../releases/latest). El programa d'escriptori està en castellà i en anglés.

### Com s'usa

1. **Moodle:** en la tasca, tria *Descarregar tots els lliuraments*.
2. Solta el ZIP en **1 · Anonimitzar els lliuraments** i revisa el text.
3. Puja'l a la IA amb l'enunciat i la rúbrica, i demana-li un `notas.csv` amb les columnes `codigo;nota;comentario`.
4. **Moodle:** descarrega el full de qualificacions de la tasca.
5. Solta alhora `notas.csv` i el full en **2 · Preparar notes**.
6. Revisa les notes i puja a Moodle el full emplenat.

**Llicència:** [MIT](LICENSE) © 2026 José Luis Cebrián Márquez
