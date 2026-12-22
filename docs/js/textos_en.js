// Textos en inglés de la web: {texto en español: texto en inglés}. Los {} son los datos, en el
// mismo orden. Si cambias un texto en app.js, extraer.js o index.html, cámbialo también
// aquí: tests/test_idiomas.py avisa de los que faltan o sobran.
export const EN = {
  "{}_anonimizado.zip":
    "{}_anonymized.zip",
  "Copiar todo":
    "Copy all",
  "Copiado ✓":
    "Copied ✓",
  "Ese archivo no es una copia de tabla del anonimizador.":
    "That file is not a copy of an anonymizer table.",
  "<p class='error'>Suelta el ZIP descargado de Moodle.</p>":
    "<p class='error'>Drop the ZIP you downloaded from Moodle.</p>",
  "Se han borrado {} tabla(s) con más de {} días.":
    "{} table(s) older than {} days have been deleted.",
  "Cuando subas las notas, borra de tu carpeta de descargas el archivo _RELLENA.csv, el listado con nombres (si lo hay) y el ZIP de Moodle.":
    "Once you have uploaded the grades, delete the _FILLED.csv file, the list with names (if there is one) and the Moodle ZIP from your downloads folder.",
  "<span class=\"ok\">Tabla de correspondencia <b>{}</b> BORRADA. Desde ahora, las entregas y notas que recibió la IA son ANÓNIMAS: ya no se pueden relacionar con ningún alumno, ni siquiera por ti.</span>":
    "<span class=\"ok\">Matching table <b>{}</b> DELETED. From now on, the submissions and grades the AI received are ANONYMOUS: they can no longer be linked to any student, not even by you.</span>",
  "<span class='error'>[!] NO se ha borrado la tabla porque la IA devolvió códigos que no están en ella. Comprueba que es la tarea correcta.</span>":
    "<span class='error'>[!] The table has NOT been deleted because the AI returned codes that are not in it. Check that this is the right assignment.</span>",
  "<span class='aviso-txt'>Revisa las notas antes de subirlas: la calificación la decides tú.</span>":
    "<span class='aviso-txt'>Check the grades before uploading them: the final grade is your decision.</span>",
  "[!] {} alumno(s) sin nota de la IA: corrígelos a mano.":
    "[!] {} student(s) without a grade from the AI: grade them by hand.",
  "[!] Códigos de la IA que no están en la tabla: {}":
    "[!] Codes from the AI that are not in the table: {}",
  "Listado con nombres: se ha descargado <b>{}</b>":
    "List with names: <b>{}</b> has been downloaded",
  "notas_con_nombres_{}.csv":
    "grades_with_names_{}.csv",
  "SIN NOTA DE LA IA: corrígelo a mano":
    "NO GRADE FROM THE AI: grade it by hand",
  "<span class=\"error\">[!] Notas que no son un número sobre la calificación máxima (letras, 85%, 17/20...). NO se han puesto en la hoja: {}</span>":
    "<span class=\"error\">[!] Grades that are not a number out of the maximum grade (letters, 85%, 17/20...). They have NOT been written to the worksheet: {}</span>",
  "<span class='error'>[!] NO se ha borrado la tabla porque hay notas por corregir. Pide a la IA las notas solo con números, sobre la calificación máxima de la tarea, y repite este paso.</span>":
    "<span class='error'>[!] The code table has NOT been deleted because some grades need fixing. Ask the AI for grades as plain numbers, out of the assignment's maximum grade, and repeat this step.</span>",
  "<span class=\"error\">[!] Notas mayores que la calificación máxima de la tarea (¿la IA ha puntuado sobre otra escala?): {}</span>":
    "<span class=\"error\">[!] Grades above the maximum grade for the assignment (did the AI use a different scale?): {}</span>",
  "[!] No encontrados en la hoja de Moodle: {}":
    "[!] Not found in the Moodle worksheet: {}",
  "(La hoja no tiene columna de comentarios: activa «Comentarios de retroalimentación» en la tarea si los quieres.)":
    "(The worksheet has no comments column: turn on “Feedback comments” in the assignment if you want them.)",
  "<span class=\"ok\">Hoja de Moodle rellena ({} notas): se ha descargado <b>{}</b></span>":
    "<span class=\"ok\">Moodle grading worksheet filled in ({} grades): <b>{}</b> has been downloaded</span>",
  "<p class='error'>[X] La hoja de Moodle no tiene columna de calificación. No se ha borrado nada.</p>":
    "<p class='error'>[X] The Moodle grading worksheet has no grade column. Nothing has been deleted.</p>",
  "Tabla usada: <b>{}</b>":
    "Table used: <b>{}</b>",
  "Participante ":
    "Participant ",
  "<p class='error'>[X] No se ha elegido ninguna tabla. No se ha borrado nada.</p>":
    "<p class='error'>[X] No table was chosen. Nothing has been deleted.</p>",
  "Varias tablas encajan con estos códigos. Escribe el número de la tarea correcta:\n":
    "Several tables match these codes. Type the number of the correct assignment:\n",
  "<p class='error'>[X] Solo {} de {} códigos están en alguna tabla de este navegador: no parece la tarea correcta (¿ya pasaste estas notas?). No se ha borrado nada.</p>":
    "<p class='error'>[X] Only {} of {} codes are in any table in this browser: this doesn't look like the right assignment (have you already processed these grades?). Nothing has been deleted.</p>",
  "<p class='error'>[X] Ninguna tabla guardada en este navegador contiene estos códigos. ¿Anonimizaste la tarea en otro ordenador o navegador, o ya pasaste las notas?</p>":
    "<p class='error'>[X] No table saved in this browser contains these codes. Did you anonymize the assignment on another computer or browser, or have you already processed these grades?</p>",
  "<p class='error'>[X] No he encontrado notas con códigos (A123). Pide a la IA el archivo notas.csv con las columnas codigo;nota;comentario.</p>":
    "<p class='error'>[X] No grades with codes (A123) found. Ask the AI for a grades.csv file with the columns code;grade;comment.</p>",
  "<div class=\"aviso\"><b>Revisa a mano:</b><ul>{}</ul></div>":
    "<div class=\"aviso\"><b>Check by hand:</b><ul>{}</ul></div>",
  "<p class='aviso'>[!] Este ZIP no parece una descarga de Moodle (no hay carpetas de alumnos).</p>":
    "<p class='aviso'>[!] This ZIP doesn't look like a Moodle download (there are no student folders).</p>",
  "<p class=\"ok\">Listo: {} entregas, {} archivos.</p>\n    <table><tr><th>Código</th><th>Archivos</th><th>Datos anonimizados</th></tr>\n    {}</table>\n    {}\n    {}":
    "<p class=\"ok\">Done: {} submissions, {} files.</p>\n    <table><tr><th>Code</th><th>Files</th><th>Items anonymized</th></tr>\n    {}</table>\n    {}\n    {}",
  "<p>No se ha cambiado nada: la tabla anterior sigue guardada.</p>":
    "<p>Nothing has changed: the previous table is still saved.</p>",
  "Ya anonimizaste «{}» en este navegador.\n\nSi continúas, los alumnos reciben códigos NUEVOS y las notas que te dé la IA con los códigos anteriores ya no servirán.\n\n¿Anonimizarla de nuevo?":
    "You have already anonymized “{}” in this browser.\n\nIf you continue, students get NEW codes, and any grades the AI gives you with the old codes will no longer work.\n\nAnonymize it again?",
  "\n## Archivo {}: {}\n":
    "\n## File {}: {}\n",
  "Convirtiendo {} de {}…":
    "Converting {} of {}…",
  "# Entrega {}\n":
    "# Submission {}\n",
  "<p class='error'>[X] El ZIP es demasiado grande para la versión web: usa la versión de escritorio.</p>":
    "<p class='error'>[X] The ZIP is too large for the web version: use the desktop version.</p>",
  "<p class='error'>[X] No es un ZIP válido. Descarga otra vez las entregas desde Moodle.</p>":
    "<p class='error'>[X] This is not a valid ZIP file. Download the submissions from Moodle again.</p>",
  "Leyendo <b>{}</b>…":
    "Reading <b>{}</b>…",
  "PRIVADO_tabla_{}.json":
    "PRIVATE_table_{}.json",
  "<li><b>{}</b> · {} alumnos · {}\n    <button class=\"peq sec2\" data-copia=\"{}\">Guardar copia</button> <button class=\"peq\" data-borrar=\"{}\">Borrar</button></li>":
    "<li><b>{}</b> · {} students · {}\n    <button class=\"peq sec2\" data-copia=\"{}\">Save a copy</button> <button class=\"peq\" data-borrar=\"{}\">Delete</button></li>",
  "<p class='suave'>No hay ninguna tabla guardada en este navegador.</p>":
    "<p class='suave'>There are no tables saved in this browser.</p>",
  "error al convertir ({}{}{})":
    "conversion error ({}{}{})",
  "PDF protegido con contraseña: revísalo a mano":
    "password-protected PDF: check it by hand",
  "sin extensión":
    "no extension",
  "formato {} no convertido: revísalo a mano":
    "{} format not converted: check it by hand",
  "formato {} todavía no admitido en la versión web: usa la versión de escritorio o revísalo a mano":
    "{} format not supported in the web version yet: use the desktop version or check it by hand",
  "{} dañado, con contraseña, sospechoso o no admitido: revísalo a mano":
    "{} damaged, password-protected, suspicious or not supported: check it by hand",
  "formato antiguo de Office ({}) no admitido: pide al alumno que lo guarde como .docx/.pptx/.xlsx, o revísalo a mano":
    "old Office format ({}) not supported: ask the student to save it as .docx/.pptx/.xlsx, or check it by hand",
  "imagen leída con OCR: revisa el texto":
    "image read with OCR: check the text",
  "imagen omitida (OCR desactivado)":
    "image omitted (OCR turned off)",
  "imagen SVG no leída":
    "SVG image not read",
  "{} página(s) escaneada(s) sin leer (OCR desactivado)":
    "{} scanned page(s) not read (OCR turned off)",
  "{} página(s) leída(s) con OCR: revisa que el texto sea correcto":
    "{} page(s) read with OCR: check that the text is correct",
  "documento vacío":
    "empty document",
  " (OCR desactivado)":
    " (OCR turned off)",
  "{} imagen(es) omitida(s){}":
    "{} image(s) omitted{}",
  "{} imagen(es) leída(s) con OCR: revisa el texto":
    "{} image(s) read with OCR: check the text",
  "*[página {} escaneada: OCR desactivado]*":
    "*[page {} scanned: OCR turned off]*",
  "Página {} escaneada":
    "Scanned page {}",
  "hoja muy grande: solo se incluyen {} filas y {} columnas":
    "very large sheet: only {} rows and {} columns are included",
  "\n**Fórmulas** (con los nombres de función en inglés: SUM = SUMA):\n":
    "\n**Formulas** (with English function names):\n",
  "| fila | ":
    "| row | ",
  "*(hoja vacía)*\n":
    "*(empty sheet)*\n",
  "### Hoja: {}\n":
    "### Sheet: {}\n",
  "*Notas del orador:* {}\n":
    "*Speaker notes:* {}\n",
  "### Diapositiva {}\n":
    "### Slide {}\n",
  "\n> **{}** (texto obtenido por OCR, puede contener errores):\n>\n{}{}{}\n":
    "\n> **{}** (text obtained by OCR, may contain errors):\n>\n{}{}{}\n",
  "*[{} sin texto]*":
    "*[{} with no text]*",
  "Imagen":
    "Image",
  "*[imagen omitida]*":
    "*[image omitted]*",
  "00_todas_las_entregas.md":
    "00_all_submissions.md",
  "SIN_ALUMNO":
    "NO_STUDENT",
  "texto_en_linea.html":
    "online_text.html",
  "_RELLENA.csv":
    "_FILLED.csv",
  "envios_anonimos":
    "anonymous_submissions",
  "alumno;codigo;nota;comentario":
    "student;code;grade;comment",
  "Si cambias de idioma, la página se recarga y se pierde el texto que tienes en pantalla (la tabla no se borra). ¿Cambiar?":
    "If you switch language, the page reloads and the text on screen is lost (the table is not deleted). Switch?",
  "[TELEFONO]":
    "[PHONE]",
  "[ALUMNO]":
    "[STUDENT]",
  "[DNI]":
    "[ID NUMBER]",
  "[NIA]":
    "[STUDENT ID]",
};

// Elementos de index.html marcados con data-t (clave: su HTML en español)
export const EN_HTML = {
  "Anonimizador para Moodle · versión web":
    "Moodle Anonymizer · web version",
  "Anonimizador para Moodle":
    "Moodle Anonymizer",
  "Corrige con ayuda de una IA sin darle datos del alumnado · versión web":
    "Grade with the help of an AI without giving it student data · web version",
  "🔒 <b>Todo ocurre en este navegador.</b> La página solo carga sus propias piezas (el lector de PDF, el OCR…) desde este mismo sitio y tiene prohibido enviar nada a ningún otro: ni las entregas ni los nombres salen de tu ordenador.":
    "🔒 <b>Everything happens in this browser.</b> The page only loads its own parts (the PDF reader, the OCR…) from this same site and is not allowed to send anything anywhere else: neither the submissions nor the names leave your computer.",
  "📘 ¿Primera vez? Lee el <a href=\"https://github.com/jlcmes/MoodleAnonymizer/blob/main/TUTORIAL.md\" target=\"_blank\" rel=\"noopener\">tutorial paso a paso</a> (<a href=\"https://github.com/jlcmes/MoodleAnonymizer/blob/main/TUTORIAL_va.md\" target=\"_blank\" rel=\"noopener\">en valencià</a>) o la <a href=\"https://github.com/jlcmes/MoodleAnonymizer/blob/main/docs/guia-profesorado.md\" target=\"_blank\" rel=\"noopener\">guía completa</a> (<a href=\"https://github.com/jlcmes/MoodleAnonymizer/blob/main/docs/guia-professorat.md\" target=\"_blank\" rel=\"noopener\">en valencià</a>).":
    "📘 First time here? Read the <a href=\"https://github.com/jlcmes/MoodleAnonymizer/blob/main/TUTORIAL_en.md\" target=\"_blank\" rel=\"noopener\">step-by-step tutorial</a>.",
  "⚠️ <b>Versión en pruebas.</b> Funciona con las entregas descargadas de Moodle (incluida Aules, el Moodle de la GVA). Úsala bajo tu responsabilidad y revisa siempre el texto antes de subirlo a la IA.":
    "⚠️ <b>Beta version.</b> Works with submissions downloaded from Moodle. Use it at your own risk and always check the text before uploading it to the AI. ID and phone numbers are recognized in Spanish formats only: check any others by hand.",
  "1 · Anonimizar las entregas":
    "1 · Anonymize the submissions",
  "En Moodle, en la tarea, elige <b>Descargar todas las entregas</b>. Después suelta aquí el ZIP, sin descomprimirlo.":
    "In Moodle, open the assignment and choose <b>Download all submissions</b>. Then drop the ZIP here, without unpacking it.",
  "📦 <b>Suelta aquí el ZIP de Moodle</b><br>o haz clic para elegirlo":
    "📦 <b>Drop the Moodle ZIP here</b><br>or click to choose it",
  "<input type=\"checkbox\" id=\"ocr\" checked=\"\"> <b>Anonimizar también las imágenes y los PDF escaneados</b> (más lento, con OCR).<br><span class=\"suave\">Desmárcalo si las entregas son solo texto o no necesitas las capturas: irá mucho más rápido y las imágenes no se envían a la IA (se omiten).</span>":
    "<input type=\"checkbox\" id=\"ocr\" checked> <b>Anonymize images and scanned PDFs too</b> (slower, uses OCR).<br><span class=\"suave\">Untick this if the submissions are text only or you do not need the screenshots: it will be much faster, and images are not sent to the AI (they are omitted).</span>",
  "<input type=\"checkbox\" id=\"nia\"> Borrar también los números de 8 cifras (NIA)":
    "<input type=\"checkbox\" id=\"nia\"> Also remove 8-digit numbers (student IDs)",
  "Revisa el texto antes de subirlo":
    "Check the text before uploading it",
  "Esto es lo que verá la IA. Busca si se ha escapado algún nombre, sobre todo en las portadas. Si encuentras uno, bórralo aquí mismo antes de descargar.":
    "This is what the AI will see. Look for any name that may have slipped through, especially on cover pages. If you find one, delete it right here before downloading.",
  "Descargar 00_todas_las_entregas.md":
    "Download 00_all_submissions.md",
  "Copiar todo":
    "Copy all",
  "Descargar un archivo por alumno (ZIP)":
    "Download one file per student (ZIP)",
  "Sube a la IA ese archivo junto con el enunciado y la rúbrica, y pídele las notas en un archivo <code>notas.csv</code> con las columnas <code>codigo;nota;comentario</code>. Los cambios que hagas en el cuadro de texto se guardan en «00_todas_las_entregas.md» y en «Copiar todo», no en el ZIP por alumno.":
    "Upload that file to the AI together with the assignment instructions and the rubric, and ask for the grades in a <code>grades.csv</code> file with the columns <code>code;grade;comment</code>. Any changes you make in the text box are kept in “00_all_submissions.md” and in “Copy all”, but not in the one-file-per-student ZIP.",
  "2 · Preparar notas":
    "2 · Prepare grades",
  "Suelta aquí, a la vez, el <b>notas.csv</b> que te ha dado la IA y la <b>hoja de calificaciones</b> descargada de Moodle. Se descargará la hoja rellena, lista para subirla a Moodle, y se borrará la tabla de correspondencia.":
    "Drop here, together, the <b>grades.csv</b> file from the AI and the <b>grading worksheet</b> downloaded from Moodle. You will get the worksheet filled in, ready to upload to Moodle, and the matching table will be deleted.",
  "📝 <b>Suelta aquí notas.csv y la hoja de Moodle</b><br>o haz clic para elegirlos":
    "📝 <b>Drop grades.csv and the Moodle worksheet here</b><br>or click to choose them",
  "Tablas de correspondencia guardadas en este navegador":
    "Matching tables saved in this browser",
  "Relacionan cada código con su alumno. Solo existen en este navegador, se borran al preparar las notas y, si se olvidan, a los 30 días. Anonimiza y prepara las notas <b>en el mismo ordenador y con el mismo navegador</b>, <b>no uses una ventana privada o de incógnito</b> y no borres los datos de navegación entre los dos pasos: en esos casos la tabla se pierde.":
    "They link each code to its student. They exist only in this browser and are deleted when you prepare the grades or, if forgotten, after 30 days. Anonymize and prepare the grades <b>on the same computer and in the same browser</b>, <b>do not use a private or incognito window</b>, and do not clear your browsing data between the two steps: in those cases the table is lost.",
  "¿Vas a preparar las notas en otro ordenador o navegador? Usa <b>Guardar copia</b> y, en el otro, <button id=\"cargarCopia\" class=\"peq sec2\">Cargar copia</button>. La copia contiene los nombres: guárdala solo en tu ordenador o en el OneDrive del centro, y bórrala cuando termines.":
    "Preparing the grades on another computer or browser? Use <b>Save a copy</b> and, on the other one, <button id=\"cargarCopia\" class=\"peq sec2\">Load a copy</button>. The copy contains the names: keep it only on your computer or in your school’s storage, and delete it when you finish.",
  "Software libre (licencia MIT) · Creado por José Luis Cebrián Márquez con la ayuda de Claude (Anthropic)":
    "Free software (MIT license) · Created by José Luis Cebrián Márquez with the help of Claude (Anthropic)",
};
