# Anonimizador para Moodle: guía para el profesorado

Versión 1.3 (en pruebas) · Diciembre de 2026 · [Volver al README](../README.md) · [Guia en valencià](guia-professorat.md)

## Para qué sirve

El paquete trae dos herramientas. **Anonimizar Moodle** quita los nombres y datos personales de las entregas antes de que las subas a una IA para que te ayude a corregir: le das el ZIP de Aules y en un minuto tienes las entregas en texto, con un código aleatorio por alumno (A473, A118…) distinto en cada tarea. **Preparar notas** hace el camino de vuelta: coge las notas que propone la IA, les vuelve a poner el nombre de cada alumno y rellena la hoja de calificaciones de Aules.

**Seudonimiza mientras corriges y anonimiza al terminar.** Cuando Preparar notas devuelve los nombres a las notas, destruye la tabla de correspondencia. Desde ese momento, lo que recibió la IA es anónimo.

Por qué hace falta: con la cuenta corporativa `@edu.gva.es`, Copilot funciona bajo el contrato de la Conselleria con Microsoft. Con otras IA (Claude, ChatGPT, Gemini) usadas con tu cuenta personal no hay contrato, así que solo debes subir trabajos **sin datos que identifiquen al alumno**.

Todo el proceso se hace en tu ordenador. Ni las entregas originales ni la lista de alumnos salen de él.

Versión 1.3, en pruebas: úsala bajo tu responsabilidad. La guía usa como ejemplo Aules, el Moodle de la GVA, pero sirve para Moodle en general. El formato puede variar según la versión y la configuración: **haz antes una prueba con una tarea de ensayo**.

## Qué necesitas

- Un ordenador con LliureX o con **Windows 10 u 11**, mejor el tuyo personal. Los equipos gestionados por la Conselleria pueden bloquear la instalación.
- **Conexión a internet**, solo durante la instalación (se descargan unos 300 MB), y unos 700 MB libres en el disco.
- El ZIP de tu sistema, descargado de la página de Releases del repositorio en GitHub: `anonimizador-moodle-v1.3-windows.zip` o `anonimizador-moodle-v1.3-linux.zip`.
- No necesitas saber programar ni instalar nada a mano: el instalador lo hace todo.
- Si no puedes instalar nada, usa la [versión web](#versión-web-sin-instalar-nada).

## Instalación en Windows (solo la primera vez)

Tardas unos 10 minutos (se descargan unos 300 MB, sobre todo por el OCR) y no tienes que escribir nada. Si ya tenías una versión anterior, descomprime la nueva y ejecuta su instalador; antes, termina con Preparar notas las tareas que tengas a medias (o copia la carpeta PRIVADO de la versión anterior dentro de la nueva), porque sus tablas se quedan en la carpeta antigua.

1. **Descomprime el ZIP.** Botón derecho sobre *anonimizador-moodle-v1.3-windows.zip* → *Extraer todo…* → elige *Documentos* → *Extraer*. No lo ejecutes desde dentro del ZIP sin descomprimir: no funcionará.
2. **Abre la carpeta** *anonimizador-moodle-v1.3-windows* que se ha creado.
3. **Doble clic en `instalar.bat`.**
4. Si aparece **"Windows protegió su PC"**, pulsa *Más información* → *Ejecutar de todas formas*. Sale porque el archivo viene de internet; es normal.
5. Se abre una **ventana negra**. Espera sin cerrarla. Verás tres pasos:
   1. Busca Python y, si no lo tienes, lo descarga e instala solo.
   2. Instala los componentes que leen Word, LibreOffice, PDF, PowerPoint y Excel, y el OCR.
   3. Crea en el Escritorio dos iconos: **Anonimizar Moodle** y **Preparar notas**.
6. Cuando ponga **LISTO**, pulsa una tecla para cerrar.

Si en algún paso sale un mensaje con **\[X\]**, mira la sección *Problemas frecuentes*.

## Instalación en LliureX

También funciona en LliureX y en otras distribuciones basadas en Ubuntu o Debian (el instalador se ha probado en Ubuntu 24.04, pero todavía no en un LliureX real). Solo hay que escribir una orden en la terminal, una vez.

1. **Descomprime el ZIP** en tu carpeta personal, por ejemplo en *Documents*: clic derecho → *Extraer* → *Extraer aquí*.
2. Entra en la carpeta *anonimizador-moodle-v1.3-linux* con Dolphin, haz clic derecho en un hueco y elige **Abrir terminal aquí** (o una opción parecida). Si no aparece, pulsa **F4**.
3. Escribe `bash instalar.sh` y pulsa Intro.
4. Si te pide la contraseña, es la de tu usuario de LliureX. Al escribirla no se ve nada; es normal.
5. Espera a que ponga **LISTO** y pulsa Intro.

Se crean los lanzadores **Anonimizar Moodle** y **Preparar notas** en el Escritorio y en el menú. Si el Escritorio pregunta si son de confianza, márcalos como ejecutables. Para usarlos, arrastra el archivo sobre el icono, o haz clic derecho en el archivo → **Abrir con** → *Anonimizar Moodle* o *Preparar notas*. Se abre una terminal con el progreso.

En los ordenadores del aula puede que tu usuario no tenga permisos de administrador. Si el instalador pide instalar *python3-venv* y no puedes, pide al coordinador TIC que lo instale o usa tu portátil.

## Descargar las entregas de Aules

1. Entra en la tarea de Aules.
2. Abre la lista de entregas (*Ver todas las entregas* o *Entregas*, según la versión).
3. En el menú de acciones elige **Descargar todas las entregas**.
4. Se descarga un ZIP en tu carpeta *Descargas*. **No lo descomprimas**: el programa lo usa tal cual.

Truco: si activas **Envíos anónimos** en la configuración de la tarea (apartado *Calificación*) antes de que empiecen las entregas, Aules ya las descarga como "Participante 123456". El programa también las acepta y las llama P123456.

## Anonimizar las entregas

1. **Arrastra el ZIP** de Aules y suéltalo encima del icono **Anonimizar Moodle** del Escritorio.
   Primero pregunta **«¿Leer las imágenes?»**: pulsa Intro (sí) si hay capturas, fotos o PDF escaneados que necesitas corregir; escribe **n** si no hacen falta (mucho más rápido; las imágenes se omiten y no llegan a la IA). En la versión web es la casilla «Anonimizar también las imágenes».
2. Se abre una ventana negra que muestra cada alumno con su código y cuántos datos ha quitado. Al final pregunta si quieres borrar el ZIP original: responde **s** y pulsa Intro (las entregas siguen en Aules).
3. Al terminar se abre sola una carpeta llamada como el ZIP terminada en **\_anonimizado**, junto al ZIP. Contiene:
   - **A473.md, A118.md…**: la entrega de cada alumno, en texto.
   - **00\_todas\_las\_entregas.md**: todas juntas en un solo archivo.
4. Si la ventana muestra **"Revisa a mano"**, son archivos que conviene mirar: imágenes y páginas escaneadas leídas con OCR (comprueba que el texto sea correcto) o archivos que no se han podido convertir, como formatos antiguos de Office (.doc, .ppt, .xls) o comprimidos dañados. Estos últimos corrígelos tú directamente en Aules.
5. **Abre 00\_todas\_las\_entregas.md** con el Bloc de notas en Windows (botón derecho → *Abrir con* → *Bloc de notas*) o con Kate en LliureX y repásalo por encima. Busca si queda algún nombre, sobre todo en las portadas.

Puedes soltar varios ZIP a la vez, de distintas tareas. Cada uno genera su propia carpeta.

**Anonimiza cada tarea una sola vez.** Si vuelves a soltar el mismo ZIP antes de pasar las notas, se generan códigos nuevos, se sustituye la tabla y los códigos que ya tiene la IA dejan de servir.

## Corregir con la IA

Sube a la IA **solo los archivos de la carpeta \_anonimizado**: el archivo 00\_todas\_las\_entregas.md o los A473.md, A118.md… que quieras. Adjunta también el enunciado y la rúbrica. Después escribe algo así:

```
Te adjunto el enunciado, la rúbrica y las entregas anonimizadas de la tarea.
Cada entrega va identificada por un código (A473, A118...).
Corrige cada entrega según la rúbrica y devuélveme un archivo notas.csv
con estas tres columnas, separadas por punto y coma:
codigo;nota;comentario
- nota: solo un número sobre 10, con hasta dos decimales (sin letras ni %).
- comentario: dos o tres frases para el alumno, en tono cercano,
  sin saltos de línea y sin punto y coma.
Una fila por código, todos los códigos. Al final, aparte del archivo,
resume los errores que se repiten en varios alumnos.
```

La IA solo **propone**. Revisa sus notas y comentarios antes de ponerlos: la evaluación la decides tú.

- **Qué IA usar:** cualquiera que deje adjuntar archivos. Con la cuenta `@edu.gva.es`, Copilot está cubierto por el contrato de la Conselleria; con otras, sube solo lo anonimizado y, si la IA tiene la opción de no usar tus conversaciones para entrenar, desactívala.
- **Escala de la nota:** el programa no la cambia. Si la calificación máxima de la tarea en Aules no es 10, pide la nota sobre esa máxima. Los decimales pueden ir con coma o con punto.
- **Grupos grandes:** la IA puede cortar la respuesta o saltarse alumnos. Súbele los A473.md, A118.md… por tandas y pide un notas.csv por tanda; después arrastra todos los notas.csv a la vez, junto con la hoja, sobre Preparar notas.
- Si la IA te muestra la tabla en pantalla en vez de darte un archivo, cópiala en el Bloc de notas (o en Kate) y guárdala como notas.csv.

## Pasar las notas a Aules

Lo hace **Preparar notas**, sin copiar nada a mano. La primera vez activa en la configuración de la tarea, en *Tipos de retroalimentación*, la **Hoja de calificaciones fuera de línea** y los **Comentarios de retroalimentación**.

1. Descarga el **notas.csv** que te ha dado la IA.
2. En la lista de entregas de Aules, elige **Descargar hoja de calificaciones** en el menú de acciones.
3. Selecciona los dos archivos a la vez (clic en uno y, con la tecla **Ctrl** pulsada, clic en el otro) y **arrástralos sobre el icono Preparar notas**.
4. Junto a la hoja de Aules aparece el archivo **…\_RELLENA.csv**, con la nota y el comentario de cada alumno. Ábrelo con Excel o LibreOffice para revisarlo y **ciérralo sin guardar**: si lo guardas, puede cambiar de formato y Aules podría no aceptarlo. Si quieres cambiar una nota, hazlo en Aules después de subir la hoja.
5. En ese momento el programa **destruye la tabla de correspondencia**: la sobrescribe y la borra. Solo la conserva si hay algo por corregir: códigos que no están en la tabla (señal de que has elegido mal la tarea) o notas que no son un número o pasan de la máxima.
6. **Revisa las notas.** Si un alumno se ha quedado sin nota o no aparece en la hoja, el programa crea además **notas\_con\_nombres\_….csv** para que no se pierda nada: ponle la nota a mano en Aules.
7. En Aules elige **Subir hoja de calificaciones**, sube el archivo \_RELLENA.csv y confirma.

Si no usas la hoja de Aules, arrastra solo notas.csv: obtienes el listado con nombres, pones las notas a mano y la tabla se borra igualmente.

Como la tabla ya no existe, si tienes que volver a corregir la misma tarea con la IA, **anonimízala otra vez desde el principio**: se generan códigos nuevos.

## Cuándo se borra la tabla de correspondencia

La tabla se **destruye sola** al ejecutar Preparar notas. Mientras existe, las entregas anonimizadas y lo que te ha devuelto la IA se pueden relacionar con cada alumno; en cuanto se borra, ya no puede relacionarlas nadie, ni siquiera tú.

- **Cómo se borra:** el programa sobrescribe el archivo con datos aleatorios antes de eliminarlo, para que no se pueda recuperar con programas de recuperación de archivos.
- **Tablas olvidadas:** si anonimizas una tarea y nunca ejecutas Preparar notas, Anonimizar Moodle borra esa tabla automáticamente pasados 30 días.
- **El ZIP de Aules:** al terminar de anonimizar, el programa ofrece borrarlo, porque contiene los nombres y las entregas siguen en Aules.
- **Dónde está:** en la carpeta PRIVADO, dentro de la carpeta del programa. Por eso no debes mover ni borrar esa carpeta mientras tengas tareas a medias.
- **En LliureX**, la carpeta PRIVADO solo la puede abrir tu usuario.

Lo que tienes que borrar tú cuando hayas subido las notas: el archivo `…_RELLENA.csv` y, si se creó, `notas_con_nombres_….csv`. Nunca subas a una IA nada de la carpeta PRIVADO.

Un límite: en discos SSD, sobrescribir un archivo no garantiza destruirlo físicamente. Si tu equipo tiene el disco cifrado (BitLocker en Windows, cifrado de disco en LliureX), esa protección ya está cubierta.

## Versión web (sin instalar nada)

Si no puedes instalar programas, la página https://jlcmes.github.io/MoodleAnonymizer/ hace lo mismo dentro del navegador. Todo se procesa en tu ordenador: la página no puede enviar nada a ningún otro sitio.

1. **Anonimizar:** suelta el ZIP de Aules en el primer recuadro. El texto anonimizado aparece en la propia página: repásalo y, si ves un nombre, bórralo ahí mismo. Después pulsa **Descargar 00\_todas\_las\_entregas.md** y súbelo a la IA.
2. **Preparar notas:** suelta a la vez notas.csv y la hoja de Aules en el segundo recuadro. Se descarga el \_RELLENA.csv y se borra la tabla.
3. La web **no puede borrar el ZIP de Aules**: bórralo tú de *Descargas*.

La tabla de correspondencia se guarda **en ese navegador**. Por eso:

- Anonimiza y prepara las notas en el mismo ordenador y con el mismo navegador. Si vas a cambiar de equipo, usa **Guardar copia** y, en el otro, **Cargar copia**; esa copia lleva los nombres, así que bórrala al terminar.
- **No uses una ventana privada o de incógnito** ni borres los datos de navegación entre los dos pasos: la tabla se perdería y tendrías que empezar de nuevo.
- Las tablas olvidadas se borran solas a los 30 días, igual que en la versión de escritorio.

## Qué quita y qué no

| En la entrega aparece… | Qué hace el programa |
| --- | --- |
| Nombre o apellidos de un alumno (con o sin tildes, en mayúsculas) | Lo cambia por su código de esa tarea: \[A473\] |
| Nombre de un compañero que también ha entregado | Lo cambia por el código del compañero |
| Nombre que comparten dos alumnos (dos "Pablo") | Lo cambia por \[ALUMNO\] |
| Usuario o nombre pegado: jperez, juan.perez, JuanPerez | Lo cambia por el código |
| Email, DNI o NIE, teléfono | \[EMAIL\], \[DNI\], \[TELEFONO\] |
| Palabra común en minúscula ("la mesa" aunque alguien se apellide Mesa) | La deja tal cual |
| Imágenes y capturas de pantalla | Lee su texto con OCR en tu ordenador y lo anonimiza; la imagen no se envía nunca |
| PDF escaneado o foto de un papel | Lo lee con OCR (desde la v0.5) y te avisa para que revises el texto. La letra manuscrita la lee mal |
| Formatos antiguos de Office: .doc, .ppt y .xls (los .pptx, .xlsx, .ods, .rar y .7z sí se leen desde la v0.5) | No los convierte; te avisa |
| Nombres de gente que no ha entregado la tarea (familiares, alumnos de otro grupo) | **No los detecta**: revísalo tú |
| Apodos que no están en Moodle (*Paco* por *Francisco*) y nombres sueltos en minúsculas | **No los detecta**: revísalo tú |

Los números de 8 cifras (NIA) no se quitan por defecto, porque el programa borraría también cosas como 11111111 en ejercicios de redes. Lo más sencillo es pedir al alumnado que no ponga el NIA en los trabajos.

## Base legal

La herramienta **seudonimiza durante la corrección y anonimiza al terminar**. Mientras corriges existe la tabla código-alumno, solo en tu ordenador, y los datos están seudonimizados. Al ejecutar Preparar notas la tabla se destruye: los códigos eran aleatorios y distintos en cada tarea, así que las entregas y las notas que recibió la IA pasan a ser **anónimas** y ya nadie, ni siquiera tú, puede relacionarlas con un alumno. Lo único que lo impediría es que el propio contenido de una entrega identifique al autor; por eso hay que revisar el archivo antes de subirlo.

| Norma | Qué establece | Cómo lo aplica la herramienta |
| --- | --- | --- |
| [RGPD (Reglamento UE 2016/679)](https://eur-lex.europa.eu/eli/reg/2016/679/oj), art. 4.5 y considerando 26 | Define la seudonimización: datos que solo se atribuyen a una persona con información adicional guardada aparte. Los datos seudonimizados siguen siendo personales; los anónimos, no | La tabla código-alumno es esa información adicional: se guarda aparte, en tu equipo, y nunca sale de él |
| RGPD, art. 5.1.c (minimización) | Solo se tratan los datos necesarios para la finalidad | A la IA solo le llega el contenido de la entrega, sin nombre, email, DNI, teléfono ni imágenes |
| RGPD, art. 5.1.e (limitación del plazo de conservación) | Los datos identificables se conservan solo el tiempo necesario | La tabla se destruye al devolver los nombres a las notas; las olvidadas, a los 30 días |
| RGPD, arts. 25 y 32 | Protección de datos desde el diseño; la seudonimización figura como medida técnica adecuada | Todo el proceso se hace en local, antes de que nada salga del equipo |
| [TJUE, asunto C-413/23 P, EDPS v SRB](https://curia.europa.eu/juris/documents.jsf?num=C-413/23%20P) (4-9-2025) | Un dato seudonimizado puede no ser personal para quien lo recibe si no puede reidentificar a la persona por medios razonables | La IA recibe códigos aleatorios sin la tabla. Los códigos cambian en cada tarea, así que no se pueden enlazar las entregas de un alumno a lo largo del curso |
| CEPD, Directrices 01/2025 sobre seudonimización (borrador) | Criterio más estricto que el del TJUE: el dato seudonimizado sigue siendo personal | Por prudencia: revisar el archivo antes de subirlo y no subir entregas con datos sensibles (salud, situación familiar) |
| [LOE, disposición adicional 23ª](https://www.boe.es/buscar/act.php?id=BOE-A-2006-7899) | Los centros pueden tratar los datos del alumnado necesarios para su función educativa; el profesorado tiene deber de sigilo | Corregir y evaluar es función educativa; el deber de sigilo es el motivo de no ceder datos identificables a terceros sin contrato |
| [Resolución de 28 de junio de 2018](https://portal.edu.gva.es/blogs/s1/wp-content/uploads/sites/73/2024/07/DLFE-1564885.pdf), Subsecretaría de la Conselleria | Instrucciones de protección de datos en los centros públicos de la Comunitat Valenciana | La Conselleria es la responsable del tratamiento. Con la cuenta `@edu.gva.es`, Copilot funciona bajo su contrato; las IA sin contrato solo reciben datos seudonimizados |
| [Reglamento de IA (UE) 2024/1689](https://ai-act-service-desk.ec.europa.eu/es/ai-act/annex-3), anexo III, punto 3.b | Considera de alto riesgo los sistemas de IA destinados a evaluar resultados de aprendizaje | La IA solo propone. Las notas las revisa, decide y sube el docente |

Esta sección es orientativa y no es asesoramiento jurídico. Ante cualquier duda, consulta al Delegado de Protección de Datos de la Generalitat: dpd@gva.es.

## Problemas frecuentes

| Qué ves | Qué hacer |
| --- | --- |
| «Esta tarea ya se había anonimizado» / «Ya anonimizaste…» | Has vuelto a soltar el mismo ZIP. Si ya enviaste las entregas a la IA, responde que **no**: si aceptas, los códigos cambian y las notas de la IA ya no servirán. |
| «Solo N de M códigos están en alguna tabla» | Las notas no son de esta tarea, o ya pasaste estas notas. No se ha borrado nada: comprueba que has elegido el notas.csv correcto. |
| «No puedo escribir … ciérralo y repite» | Tienes abierta la hoja en Excel o LibreOffice. Ciérrala y vuelve a arrastrar los archivos. |
| «Notas mayores que la calificación máxima» | La IA ha puntuado sobre otra escala. Pídele las notas sobre la escala de la tarea o corrígelas en Aules. |
| «[!] No se pudo instalar el OCR» (instalador) | El programa funciona, pero no leerá imágenes ni PDF escaneados. Vuelve a ejecutar el instalador más tarde o usa la versión web. |
| «El ZIP es demasiado grande para la versión web» | Usa la versión de escritorio, o descarga las entregas de Aules en varias tandas. |
| "Windows protegió su PC" | *Más información* → *Ejecutar de todas formas* |
| "Primero descomprime el ZIP" | Botón derecho sobre el ZIP → *Extraer todo…* y ejecuta instalar.bat desde la carpeta extraída |
| "\[X\] No se pudo instalar Python" | Instálalo a mano desde [python.org/downloads](https://www.python.org/downloads/) marcando **Add python.exe to PATH**, y vuelve a ejecutar instalar.bat |
| La instalación se bloquea o pide contraseña de administrador | El equipo está gestionado y no deja instalar. Usa tu ordenador personal o habla con el coordinador TIC |
| "\[X\] Fallo la instalación de componentes" | Comprueba la conexión a internet y vuelve a ejecutar instalar.bat |
| "No encuentro Python" | Ejecuta primero instalar.bat |
| "Arrastra el ZIP encima" o "Arrastra encima…" | Has hecho doble clic en el icono. Hay que arrastrar los archivos y soltarlos encima |
| "Este ZIP no parece una descarga de Aules" | Descárgalo otra vez con *Descargar todas las entregas*, sin descomprimirlo ni modificarlo |
| "No he encontrado notas con códigos (A123)" | La IA no devolvió el formato pedido. Pídele de nuevo el archivo notas.csv con columnas codigo;nota;comentario |
| "Ninguna tabla de PRIVADO contiene estos códigos" o "No hay ninguna tabla en la carpeta PRIVADO" | La tabla ya se borró, anonimizaste la tarea otra vez después de corregir (los códigos cambian) o has instalado una versión nueva en otra carpeta. Vuelve a anonimizar y a corregir |
| "Varias tablas encajan" | Escribe el número de la tabla con el nombre de la tarea correcta |
| "No encontrados en la hoja de Aules" | Esos alumnos no están en la hoja: pon su nota a mano en Aules |
| La hoja no tiene comentarios | Activa *Comentarios de retroalimentación* en la tarea y descarga la hoja otra vez |
| Al subir la hoja, Aules no cambia algunas notas | Esas notas se modificaron en Aules después de descargar la hoja. Sube otra vez el mismo \_RELLENA.csv marcando la casilla que permite actualizar los registros modificados más recientemente en Aules, o pon esas notas a mano. No repitas *Preparar notas*: la tabla ya se ha borrado |
| Aules no acepta el archivo \_RELLENA.csv | Comprueba que subes el \_RELLENA.csv tal como lo creó el programa, sin haberlo guardado con Excel o LibreOffice |
| El icono del Escritorio dejó de funcionar | Has movido la carpeta del programa. Vuelve a ejecutar el instalador (instalar.bat o instalar.sh) desde su nuevo sitio |
| El antivirus avisa | Permite el archivo: es un programa de texto que puedes abrir y leer con el Bloc de notas |
