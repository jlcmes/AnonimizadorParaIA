# -*- coding: utf-8 -*-
"""Textos en inglés del programa: {texto en español: texto en inglés}.
Los {} son los datos, en el mismo orden. Si cambias un texto en el código, cámbialo
también aquí: tests/test_idiomas.py avisa de los que faltan o sobran."""

EN = {
    "ZIP original borrado.":
      "Original ZIP deleted.",
    "¿Borrar {}?":
      "Delete {}?",
    "(las entregas siguen en Moodle).":
      "(the submissions are still in Moodle).",
    "\nEl ZIP original de Moodle contiene los nombres y ya no hace falta":
      "\nThe original Moodle ZIP contains the names and is no longer needed",
    "\nConsejo: abre 00_todas_las_entregas.md y échale un vistazo rápido antes de subirlo.":
      "\nTip: open 00_all_submissions.md and take a quick look before uploading it.",
    "    Descárgalo otra vez con 'Descargar todas las entregas', sin descomprimirlo.":
      "    Download it again with 'Download all submissions', without unpacking it.",
    "\n[!] Este ZIP no parece una descarga de Moodle (no hay carpetas de alumnos).":
      "\n[!] This ZIP doesn't look like a Moodle download (there are no student folders).",
    "\nRevisa a mano:":
      "\nCheck by hand:",
    "Tabla privada código-alumno (NO la subas): {}":
      "Private code-student table (do NOT upload it): {}",
    "Archivos para subir a la IA: {}":
      "Files to upload to the AI: {}",
    "\nListo: {} entregas, {} archivos.":
      "\nDone: {} submissions, {} files.",
    "  {}: {} archivo(s), {} dato(s) anonimizado(s)":
      "  {}: {} file(s), {} item(s) anonymized",
    "\n## Archivo {}: {}\n":
      "\n## File {}: {}\n",
    "# Entrega {}\n":
      "# Submission {}\n",
    "No se ha cambiado nada.":
      "Nothing has changed.",
    "¿Anonimizarla de nuevo?":
      "Anonymize it again?",
    "    NUEVOS y las notas que te dé la IA con los códigos anteriores ya no servirán.":
      "    and any grades the AI gives you with the old codes will no longer work.",
    "\n[!] Esta tarea ya se había anonimizado. Si continúas, los alumnos reciben códigos":
      "\n[!] This assignment has already been anonymized. If you continue, students get NEW codes",
    "[X] No puedo abrir {} como ZIP ({}). Descarga otra vez las entregas desde Moodle.":
      "[X] Cannot open {} as a ZIP ({}). Download the submissions from Moodle again.",
    "[X] La carpeta de salida {} ya existe y no es de una anonimización anterior: elige otra.":
      "[X] The output folder {} already exists and is not from a previous anonymization: choose another one.",
    "No encuentro: {}":
      "Cannot find: {}",
    "-> Imágenes: se omiten (más rápido).":
      "-> Images: omitted (faster).",
    "-> Imágenes: se leen con OCR.":
      "-> Images: read with OCR.",
    "¿Leer las imágenes?":
      "Read the images?",
    "Si respondes que no, las imágenes no se envían a la IA: se omiten.":
      "If you answer no, images are not sent to the AI: they are omitted.",
    "\n¿Anonimizar también las IMÁGENES y los PDF escaneados? Es más lento (OCR).":
      "\nAnonymize IMAGES and scanned PDFs too? It is slower (OCR).",
    "Anonimizador para Moodle v{} (en pruebas)":
      "Moodle Anonymizer v{} (beta)",
    "Borra también cualquier número de 8 cifras (NIA)":
      "Also removes any 8-digit number (student ID)",
    "Leer imágenes y PDF escaneados sin preguntar":
      "Read images and scanned PDFs without asking",
    "No leer imágenes ni PDF escaneados (más rápido; las imágenes se omiten)":
      "Do not read images or scanned PDFs (faster; images are omitted)",
    "Borra las tablas privadas con más de N días (por defecto 30; 0 = no borrar)":
      "Deletes private tables older than N days (default 30; 0 = never delete)",
    "Carpeta de salida (por defecto, junto al ZIP)":
      "Output folder (by default, next to the ZIP)",
    "ZIP descargado de Moodle (o carpeta ya descomprimida)":
      "ZIP downloaded from Moodle (or a folder already unpacked)",
    "Anonimiza entregas de Moodle y las pasa a Markdown.":
      "Anonymizes Moodle submissions and converts them to Markdown.",
    "[X] El ZIP es demasiado grande al descomprimirlo (o está manipulado).":
      "[X] The ZIP is too large when unpacked (or has been tampered with).",
    "(borrada)":
      "(deleted)",
    "\nBorrando {} tabla(s) de correspondencia con más de {} días:":
      "\nDeleting {} matching table(s) older than {} days:",
    "Demasiados alumnos en una sola tarea (máximo 900).":
      "Too many students in a single assignment (maximum 900).",
    "error al convertir ({}{}: {}{})":
      "conversion error ({}{}: {}{})",
    "formato {} no convertido: revísalo a mano":
      "{} format not converted: check it by hand",
    "{} dañado, con contraseña o sospechoso: revísalo a mano":
      "{} damaged, password-protected or suspicious: check it by hand",
    "{} no abierto: falta un descompresor (en LliureX ejecuta de nuevo instalar.sh; en Windows instala 7-Zip)":
      "{} not opened: no unpacking tool found (on Linux run the installer again; on Windows install 7-Zip)",
    "imagen leída con OCR: revisa el texto":
      "image read with OCR: check the text",
    "imagen SVG no leída":
      "SVG image not read",
    "*[imagen SVG omitida]*\n":
      "*[SVG image omitted]*\n",
    "imagen no leída: OCR no instalado":
      "image not read: OCR is not installed",
    "*[imagen omitida]*\n":
      "*[image omitted]*\n",
    "imagen omitida (OCR desactivado)":
      "image omitted (OCR turned off)",
    "formato antiguo de Office ({}) no admitido: pide al alumno que lo guarde como .docx/.pptx/.xlsx, o revísalo a mano":
      "old Office format ({}) not supported: ask the student to save it as .docx/.pptx/.xlsx, or check it by hand",
    "documento vacío":
      "empty document",
    "hoja muy grande: solo se incluyen {} filas y {} columnas":
      "very large sheet: only {} rows and {} columns are included",
    "| fila | ":
      "| row | ",
    "*(hoja vacía)*\n":
      "*(empty sheet)*\n",
    "### Hoja: {}\n":
      "### Sheet: {}\n",
    "\n**Fórmulas** (Excel las guarda con nombres en inglés: SUM = SUMA):\n":
      "\n**Formulas** (Excel stores them with English function names):\n",
    "*Notas del orador:* {}\n":
      "*Speaker notes:* {}\n",
    "*[imagen omitida]*":
      "*[image omitted]*",
    "### Diapositiva {}\n":
      "### Slide {}\n",
    "{} página(s) leída(s) con OCR: revisa que el texto sea correcto":
      "{} page(s) read with OCR: check that the text is correct",
    "Página {} escaneada":
      "Scanned page {}",
    "{} página(s) escaneada(s): OCR no instalado, ejecuta de nuevo el instalador":
      "{} scanned page(s): OCR is not installed, run the installer again",
    "{} página(s) escaneada(s) sin leer (OCR desactivado)":
      "{} scanned page(s) not read (OCR turned off)",
    "PDF protegido con contraseña: revísalo a mano":
      "password-protected PDF: check it by hand",
    "\n> **{}** (texto obtenido por OCR, puede contener errores):\n>\n{}{}{}\n":
      "\n> **{}** (text obtained by OCR, may contain errors):\n>\n{}{}{}\n",
    "*[{} sin texto]*":
      "*[{} with no text]*",
    "Imagen":
      "Image",
    "(si lo hay) y el ZIP de Moodle de tu carpeta de descargas.":
      "(if there is one) and the Moodle ZIP from your downloads folder.",
    "Cuando subas las notas, borra también el archivo _RELLENA.csv, el listado con nombres":
      "Once you have uploaded the grades, also delete the _FILLED.csv file, the list with names",
    "ya no se pueden relacionar con ningún alumno, ni siquiera por ti.":
      "they can no longer be linked to any student, not even by you.",
    "Desde ahora, las entregas y notas que recibió la IA son ANÓNIMAS:":
      "From now on, the submissions and grades the AI received are ANONYMOUS:",
    "\nTabla de correspondencia {} BORRADA (sobrescrita y eliminada).":
      "\nMatching table {} DELETED (overwritten and removed).",
    "    Comprueba que es la tarea correcta y vuelve a ejecutar Preparar notas.":
      "    Check that this is the right assignment and run Prepare grades again.",
    "\n[!] NO se ha borrado la tabla porque la IA devolvió códigos que no están en ella.":
      "\n[!] The table has NOT been deleted because the AI returned codes that are not in it.",
    "\nRevisa las notas antes de subirlas: la calificación la decides tú.":
      "\nCheck the grades before uploading them: the final grade is your decision.",
    "[!] {} alumno(s) sin nota de la IA: corrígelos a mano (están en {}).":
      "[!] {} student(s) without a grade from the AI: grade them by hand (they are in {}).",
    "Listado con nombres: {}":
      "List with names: {}",
    "SIN NOTA DE LA IA: corrígelo a mano":
      "NO GRADE FROM THE AI: grade it by hand",
    "   [!] Notas que no son un número sobre la calificación máxima (letras, 85%, 17/20...).":
        "   [!] Grades that are not a number out of the maximum grade (letters, 85%, 17/20...).",
    "       NO se han puesto en la hoja: ":
        "       They have NOT been written to the worksheet: ",
    "\n[!] NO se ha borrado la tabla porque hay notas por corregir (mira los avisos de arriba).":
        "\n[!] The code table has NOT been deleted because some grades need fixing (see the warnings above).",
    "    Pide a la IA las notas solo con números, sobre la calificación máxima de la":
        "    Ask the AI for grades as plain numbers, out of the assignment's maximum",
    "    tarea, y vuelve a ejecutar Preparar notas.":
        "    grade, and run Prepare grades again.",
    "       sobre otra escala?): ":
      "       use a different scale?): ",
    "   [!] Notas mayores que la calificación máxima de la tarea (¿la IA ha puntuado":
      "   [!] Grades above the maximum grade for the assignment (did the AI",
    "   [!] No encontrados en la hoja de Moodle:":
      "   [!] Not found in the Moodle worksheet:",
    "   (La hoja no tiene columna de comentarios: activa 'Comentarios de retroalimentación' en la tarea si los quieres.)":
      "   (The worksheet has no comments column: turn on 'Feedback comments' in the assignment if you want them.)",
    "Hoja de Moodle rellena ({} notas): {}":
      "Moodle grading worksheet filled in ({} grades): {}",
    "[X] La hoja de Moodle no tiene columna de calificación. No se ha borrado nada.":
      "[X] The Moodle grading worksheet has no grade column. Nothing has been deleted.",
    "[!] Códigos de la IA que no están en la tabla:":
      "[!] Codes from the AI that are not in the table:",
    "Participante {}":
      "Participant {}",
    "Tabla usada: {}":
      "Table used: {}",
    "[X] No he encontrado notas con códigos (A123) en los archivos.":
      "[X] No grades with codes (A123) found in the files.",
    "[!] {}: no encuentro códigos tipo A123. Lo ignoro.":
      "[!] {}: no codes like A123 found. Ignoring it.",
    "[!] No encuentro {}":
      "[!] Cannot find {}",
    "Arrastra encima el archivo de notas de la IA (y, si quieres, la hoja de calificaciones de Moodle).":
      "Drag the AI's grades file (and, if you like, the Moodle grading worksheet) onto this icon.",
    "Preparar notas v{} (en pruebas)":
      "Prepare grades v{} (beta)",
    "[X] No puedo escribir {} ({}). Si está abierto en Excel o LibreOffice, ciérralo y repite. No se ha borrado nada.":
      "[X] Cannot write {} ({}). If it is open in Excel or LibreOffice, close it and try again. Nothing has been deleted.",
    "[X] No se eligió ninguna tabla.":
      "[X] No table was chosen.",
    "Varias tablas encajan con estos códigos. ¿Cuál es la de esta tarea?":
      "Several tables match these codes. Which one is for this assignment?",
    "[X] Solo {} de {} códigos están en alguna tabla de PRIVADO: no parece la tarea correcta (¿ya pasaste estas notas?). No se ha borrado nada.":
      "[X] Only {} of {} codes are in any private table: this doesn't look like the right assignment (have you already processed these grades?). Nothing has been deleted.",
    "[X] Ninguna tabla de PRIVADO contiene estos códigos. ¿Es la tarea correcta?":
      "[X] No table in the private folder contains these codes. Is this the right assignment?",
    "[X] No hay ninguna tabla en la carpeta PRIVADO. ¿Ya la borraste?":
      "[X] There are no tables in the private folder. Have you already deleted it?",
    " (S/n): ":
      " (Y/n): ",
    " (s/N): ":
      " (y/N): ",
    "_anonimizado":
      "_anonymized",
    "00_todas_las_entregas.md":
      "00_all_submissions.md",
    "SIN_ALUMNO":
      "NO_STUDENT",
    "texto_en_linea.html":
      "online_text.html",
    "PRIVADO":
      "PRIVATE",
    "sin nombre":
      "unnamed",
    "sin extensión":
      "no extension",
    "_RELLENA.csv":
      "_FILLED.csv",
    "notas_con_nombres_{}.csv":
      "grades_with_names_{}.csv",
    "envios_anonimos":
      "anonymous_submissions",
    "alumno;codigo;nota;comentario":
      "student;code;grade;comment",
    "Idioma del programa: es o en (por defecto, el del ordenador)":
      "Program language: es or en (by default, your computer's)",
    "[TELEFONO]":
      "[PHONE]",
    "[ALUMNO]":
      "[STUDENT]",
    "[DNI]":
      "[ID NUMBER]",
    "[NIA]":
      "[STUDENT ID]",
}
