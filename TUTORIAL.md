# Tutorial: corregir una tarea de Aules con ayuda de la IA sin dar datos del alumnado

*[Versió en valencià](TUTORIAL_va.md) · [English version](TUTORIAL_en.md)*

Este tutorial sigue un ejemplo real de principio a fin: una práctica de 4 alumnos que se corrige con ayuda de una IA sin que la IA vea ningún nombre. No hace falta saber de informática.

![Los cinco pasos: Aules, Anonimizar Moodle, IA, Preparar notas y Aules](tutorial/00_flujo_es.png)

**La idea en una frase:** el programa quita los nombres antes de que la IA vea nada, y se los vuelve a poner a las notas al final. Los nombres nunca salen de tu ordenador.

> ⚠️ **Versión 1.3, en pruebas.** Úsala bajo tu responsabilidad y revisa siempre lo que subes a la IA. El ejemplo usa Aules, pero sirve igual para cualquier Moodle; el formato puede variar según la versión, así que haz antes una prueba.

> 💻 **¿No puedes instalar programas?** Usa la **versión web**: la página https://jlcmes.github.io/MoodleAnonymizer/ hace lo mismo dentro del navegador, sin instalar nada y sin enviar nada a internet. Los pasos son los mismos; en vez de arrastrar los archivos sobre los iconos del Escritorio, los arrastras sobre la página, y el texto anonimizado lo ves en la propia página y lo descargas con un botón. Hay que anonimizar y preparar las notas en el mismo ordenador y navegador, y **no en una ventana privada o de incógnito** (al cerrarla se perdería la tabla). La web no puede borrar el ZIP de Aules: bórralo tú.

---

## El ejemplo

- **Tarea:** «Práctica 3 Redes», de 1º SMR.
- **Alumnado:** 4 alumnos inventados para el ejemplo. Han entregado un Word con una captura de pantalla, un PDF, un documento de LibreOffice y un PowerPoint.
- **Qué necesitas:** un ordenador con Windows 10 u 11 o con LliureX, y una IA para corregir (Claude, ChatGPT, Gemini…).

Con más alumnos o con otros tipos de archivo se hace exactamente igual.

---

## Antes de empezar: instalar (solo la primera vez)

### En Windows

1. Descarga **`anonimizador-moodle-v1.3-windows.zip`** de la página de [Releases](../../releases/latest).
2. Clic derecho sobre el ZIP → **Extraer todo…** → **Extraer**. Es importante descomprimirlo: si lo abres sin extraer, no funciona.
3. En la carpeta extraída, doble clic en **`instalar.bat`**.
   - Si aparece *«Windows protegió su PC»*, pulsa **Más información** y luego **Ejecutar de todas formas**.
4. La ventana lo hace todo sola: instala Python si no lo tienes, descarga los componentes (unos 300 MB) y crea los iconos. Puede tardar unos 10 minutos. **No la cierres** hasta que ponga **LISTO**; entonces pulsa cualquier tecla para cerrarla.

![Instalador terminado](tutorial/01_instalador.png)

Al terminar tendrás dos iconos nuevos en el Escritorio: **Anonimizar Moodle** y **Preparar notas**.

### En LliureX

1. Descarga **`anonimizador-moodle-v1.3-linux.zip`** de [Releases](../../releases/latest) y descomprímelo en tu carpeta personal, por ejemplo en *Documentos* (clic derecho → **Extraer aquí**).
2. Entra en la carpeta, clic derecho en un hueco → **Abrir terminal aquí** o una opción parecida (o pulsa **F4** en Dolphin).
3. Escribe `bash instalar.sh` y pulsa Intro. Si te pide la contraseña, es la de tu usuario (al escribirla no se ve nada).
4. Cuando ponga **LISTO**, tendrás los mismos dos iconos en el Escritorio. Si preguntan si son de confianza, elige **Confiar y ejecutar**.

> No funciona en ordenadores del centro que no dejan instalar programas. Usa tu ordenador personal o la versión web.
>
> **No muevas ni borres la carpeta del programa** después de instalarlo: los iconos la usan, y dentro guarda (en la subcarpeta `PRIVADO`) la tabla que relaciona códigos y nombres.

---

## Paso 1 · Descarga las entregas de Aules

1. Entra en la tarea de Aules y abre la lista de entregas.
2. En el menú de acciones, elige **Descargar todas las entregas**.
3. Se descarga un ZIP en tu carpeta **Descargas**. **No lo descomprimas.**

En el ejemplo, el ZIP se llama `SMR1-Práctica 3 Redes-48213.zip`.

## Paso 2 · Anonimiza

**Arrastra el ZIP** y suéltalo encima del icono **Anonimizar Moodle**:

![Arrastrar el ZIP sobre Anonimizar Moodle](tutorial/02_escritorio.png)

Primero te hace una pregunta: **¿Leer las imágenes?** Si las entregas tienen capturas de pantalla, fotos o PDF escaneados que necesitas corregir, pulsa **Intro** (sí): se anonimizan también, pero tarda más. Si son solo texto o no te hacen falta, escribe **n** y pulsa Intro: irá mucho más rápido y las imágenes no se envían a la IA (se omiten).

Se abre una ventana que muestra cada alumno con **su código** y cuántos datos le ha quitado. Al final pregunta si borras el ZIP original: responde **s** y pulsa Intro (las entregas siguen en Aules). Después pulsa cualquier tecla para cerrar la ventana.

![El anonimizador ha terminado](tutorial/03_anonimizar.png)

Cada alumno recibe un **código aleatorio** (A338, A614…), distinto en cada tarea. Qué código es de quién lo sabe solo tu ordenador.

> **Anonimiza cada tarea una sola vez.** Si vuelves a arrastrar el mismo ZIP antes de terminar, el programa te pregunta antes: si aceptas, se generan códigos nuevos y los que ya tiene la IA dejan de servir.

## Paso 3 · Echa un vistazo antes de subir nada

Al terminar se abre sola una carpeta nueva, junto al ZIP:

![Carpeta con las entregas anonimizadas](tutorial/04_carpeta_es.png)

- **`00_todas_las_entregas.md`**: todas las entregas juntas. Es el que subirás a la IA.
- **`A338.md`, `A614.md`…**: una entrega por alumno, por si prefieres subirlas por separado.

Así queda la entrega de Lucía, la alumna de ejemplo:

![Antes y después de anonimizar](tutorial/05_antes_despues_es.png)

- Su nombre, su email y su usuario de Windows han desaparecido, **también el que salía dentro de la captura de pantalla**.
- La captura no se envía: se envía solo su texto.
- Si un alumno nombra a un compañero que también ha entregado la tarea (*«He trabajado con Hugo»*), Hugo también se cambia por su código.

**Ábrelo y repásalo por encima** (en Windows, clic derecho → *Abrir con* → *Bloc de notas*; en LliureX, con Kate). Mira sobre todo las portadas. El programa no puede saber el nombre de alguien que no ha entregado la tarea, como un familiar o un alumno de otro grupo, ni un apodo que no esté en Moodle (*Paco* por *Francisco*).

## Paso 4 · Pide a la IA que corrija

Abre tu IA y adjunta tres cosas:

1. el archivo **`00_todas_las_entregas.md`**,
2. el **enunciado** de la tarea,
3. tu **rúbrica** o criterios de corrección.

Después copia y pega este mensaje:

```
Te adjunto el enunciado, la rúbrica y las entregas anonimizadas de la tarea.
Cada entrega va identificada por un código (A338, A614...).
Corrige cada entrega según la rúbrica y devuélveme un archivo notas.csv
con estas tres columnas, separadas por punto y coma:
codigo;nota;comentario
- nota: solo un número sobre 10, con hasta dos decimales (sin letras ni %).
- comentario: dos o tres frases para el alumno, en tono cercano,
  sin saltos de línea y sin punto y coma.
Una fila por código, todos los códigos. Al final, aparte del archivo,
resume los errores que se repiten en varios alumnos.
```

La IA te devolverá un archivo **`notas.csv`**. Descárgalo. En el ejemplo, contiene algo así:

```
codigo;nota;comentario
A642;9;Muy bien: la IP fija y la máscara están correctas y la captura lo demuestra...
A338;6,5;Buen trabajo con la IP, pero en una red /24 hay 254 direcciones útiles...
A823;8;Respuestas correctas y bien explicadas. Te ha faltado incluir la captura...
A614;7;Has comprobado la conexión con ping, ¡bien! Falta indicar la máscara...
```

Comprueba que hay una fila por cada alumno. Si la IA te muestra la tabla en pantalla en vez de darte un archivo, pídele que te lo dé como archivo descargable; si no puede, copia el texto en el Bloc de notas (o en Kate) y guárdalo como `notas.csv`.

> **La IA solo propone.** Lee sus notas y comentarios con criterio: la nota la pones tú.

## Paso 5 · Descarga la hoja de calificaciones de Aules

Esta hoja es la que permite subir todas las notas de golpe.

1. **Solo la primera vez:** en la configuración de la tarea, en **Tipos de retroalimentación**, activa **Hoja de calificaciones fuera de línea** y **Comentarios de retroalimentación**.
2. En la lista de entregas, en el menú de acciones, elige **Descargar hoja de calificaciones**.

Se descarga un archivo como `Calificaciones-SMR1-Práctica 3 Redes-48213.csv`, con los nombres de tus alumnos y las notas en blanco.

## Paso 6 · Vuelve a poner los nombres

Selecciona **los dos archivos a la vez** (`notas.csv` y la hoja de Aules: haz clic en uno y, con la tecla **Ctrl** pulsada, clic en el otro) y **arrástralos sobre el icono Preparar notas**:

![Arrastrar los dos archivos sobre Preparar notas](tutorial/08_preparar_arrastrar.png)

![Preparar notas ha terminado](tutorial/06_preparar_notas.png)

El programa hace dos cosas:

1. **Rellena la hoja de Aules** con la nota y el comentario de cada alumno, ya con su nombre. El resultado se llama `…_RELLENA.csv`.
2. **Destruye la tabla que relaciona códigos y nombres.** Desde ese momento, lo que tiene la IA es totalmente anónimo: nadie, ni siquiera tú, puede saber de quién era cada entrega.

## Paso 7 · Revisa y sube las notas a Aules

Abre el archivo `…_RELLENA.csv` con Excel o LibreOffice y repásalo (LibreOffice muestra primero una ventana de importación: pulsa **Aceptar**). **Ciérralo sin guardar cambios**: si lo guardas, Excel o LibreOffice pueden cambiarle el formato y Aules podría no aceptarlo.

![La hoja de calificaciones rellena](tutorial/07_hoja_rellena.png)

Si estás de acuerdo, vuelve a Aules y, en el menú de acciones de la tarea, elige **Subir hoja de calificaciones**. Sube el archivo `…_RELLENA.csv` y confirma. Las notas y los comentarios aparecen en Aules, cada uno en su alumno.

Si quieres cambiar alguna nota, cámbiala directamente en Aules después de subir la hoja.

## Paso 8 · Limpia

Cuando las notas ya estén en Aules, borra de tu carpeta **Descargas**:

- el archivo `…_RELLENA.csv` (tiene nombres y notas),
- el listado `notas_con_nombres_….csv`, si el programa lo ha creado,
- el ZIP de Aules, si no lo borraste en el paso 2.

La carpeta `_anonimizado` puedes conservarla o borrarla: ya no contiene nada que identifique a nadie.

---

## Preguntas frecuentes

**¿Puedo usar esto según la normativa de protección de datos?**
La herramienta está pensada para cumplirla: a la IA solo le llega texto sin datos personales, y la tabla de correspondencia se destruye al terminar. La explicación completa, con la normativa, está en la [guía para el profesorado](docs/guia-profesorado.md#base-legal). Ante cualquier duda, consulta al Delegado de Protección de Datos de la Generalitat: dpd@gva.es.

**¿Y si en el archivo veo un nombre que se ha escapado?**
No lo subas así. Bórralo a mano en el archivo (o cámbialo por `[ALUMNO]`), guárdalo y súbelo después.

**¿Lee fotos y PDF escaneados?**
Sí, lee el texto impreso y las capturas de pantalla. La letra escrita a mano la lee mal: esas entregas corrígelas tú.

**¿Qué archivos acepta?**
Word, LibreOffice, PDF, PowerPoint, Excel, LibreOffice Calc, código, fotos y comprimidos ZIP, RAR o 7z. No acepta los formatos antiguos de Office (`.doc`, `.ppt`, `.xls`): el programa te avisa.

**¿Qué IA uso?**
Cualquiera que te deje adjuntar archivos. Con tu cuenta `@edu.gva.es`, Copilot funciona bajo el contrato de la Conselleria; con otras (Claude, ChatGPT, Gemini…) con tu cuenta personal, sube solo los archivos anonimizados. Si tu IA tiene la opción de no usar tus conversaciones para entrenar, desactívala.

**¿Y si la tarea tiene muchos alumnos?**
Con grupos grandes la IA puede cortar la respuesta o saltarse alumnos. Súbele las entregas por tandas (los archivos `A338.md`, `A614.md`… de la carpeta) y pídele un `notas.csv` por tanda. Al final arrastra todos los `notas.csv` a la vez, junto con la hoja de Aules, sobre Preparar notas.

**¿Y las notas con decimales?**
Valen con coma o con punto (6,5 o 6.5): el programa las escribe como las espera Aules. Lo que no hace es cambiar la escala: si la calificación máxima de la tarea en Aules no es 10 (por ejemplo, 100), pide a la IA la nota sobre esa máxima.

**¿Puedo volver a corregir la misma tarea con la IA?**
Sí, pero tienes que anonimizarla otra vez desde el paso 2, porque la tabla ya no existe y los códigos serán nuevos.

**¿Necesito internet?**
Solo para instalar (o, en la versión web, para abrir la página) y para hablar con la IA. El anonimizador y Preparar notas funcionan sin conexión.

---

## Problemas frecuentes

| Qué pasa | Qué hacer |
| --- | --- |
| *«Windows protegió su PC»* | **Más información** → **Ejecutar de todas formas**. |
| *«Primero descomprime el ZIP»* | Clic derecho sobre el ZIP → **Extraer todo** y vuelve a ejecutar el instalador. |
| *«No encuentro Python»* | Ejecuta primero el instalador. |
| Al hacer doble clic en un icono sale *«Arrastra…»* | Los iconos no se abren con doble clic: hay que **arrastrar** los archivos encima. |
| *«Este ZIP no parece una descarga de Aules»* | Descarga otra vez las entregas con **Descargar todas las entregas**, sin descomprimir el ZIP. |
| *«Notas mayores que la calificación máxima»* | La IA ha puntuado sobre otra escala (por ejemplo, sobre 10 en una tarea sobre 100). Pídele las notas sobre la escala de la tarea, o corrígelas en Aules. |
| *«Notas que no son un número»* | La IA ha puesto letras, porcentajes o notas como 17/20. Esos alumnos se quedan sin nota en la hoja y la tabla no se borra. Pide las notas otra vez solo con números y repite el paso. |
| *«Revisa a mano»* | Hay archivos que conviene mirar: textos leídos de imágenes o formatos que no ha podido leer. Corrige esos a mano. |
| *«No he encontrado notas con códigos»* | La IA no ha devuelto el formato pedido. Pídele otra vez el `notas.csv` con las columnas `codigo;nota;comentario`. |
| *«Ninguna tabla de PRIVADO contiene estos códigos»* o *«No hay ninguna tabla en la carpeta PRIVADO»* | Ya se usó Preparar notas con esta tarea, la anonimizaste otra vez después de corregir, o has instalado una versión nueva en otra carpeta. Empieza de nuevo desde el paso 2. |
| Al subir la hoja, Aules no cambia algunas notas | Esas notas se habían modificado en Aules después de descargar la hoja. Sube otra vez el mismo `…_RELLENA.csv` marcando la casilla que permite actualizar los registros modificados más recientemente en Aules, o pon esas notas a mano. No repitas Preparar notas: la tabla ya se ha borrado. |

Más detalles en la [guía para el profesorado](docs/guia-profesorado.md).

---

*Creado por José Luis Cebrián Márquez con la ayuda de [Claude](https://claude.ai) (Anthropic). Licencia MIT.*
