# Anonimizador de Aules

![Versión](https://img.shields.io/badge/versión-0.2-orange)
![Estado](https://img.shields.io/badge/estado-en%20pruebas-red)
![Licencia](https://img.shields.io/badge/licencia-MIT-blue)
![Plataforma](https://img.shields.io/badge/plataforma-Windows%20%7C%20LliureX%2FLinux-lightgrey)

Herramienta para el profesorado que **seudonimiza las entregas de Aules** (el Moodle de la Conselleria d'Educació de la Comunitat Valenciana) antes de subirlas a una IA para que ayude a corregir, y que **devuelve después los nombres a las notas** para subirlas a Aules.

Todo el proceso se hace **en el ordenador del docente**. Ni las entregas originales ni la lista de alumnos salen de él.

> [!WARNING]
> **Versión 0.2 en pruebas.** No se ha probado lo suficiente en entornos reales. Úsala bajo tu propia responsabilidad, revisa siempre el resultado antes de subirlo a cualquier servicio y lee el [descargo de responsabilidad](#descargo-de-responsabilidad).
>
> Está pensada para **Aules (GVA)**. **No se ha probado en otras plataformas Moodle**, así que no se sabe cómo funcionará fuera de las plataformas de la GVA.

---

## Qué hace

```
Aules ──ZIP──▶ Anonimizar Aules ──.md con códigos──▶ IA ──notas.csv──▶ Preparar notas ──hoja rellena──▶ Aules
                     │                                                        ▲
                     └──────── tabla código-alumno (solo en local) ───────────┘
```

**Anonimizar Aules**
- Lee el ZIP de *Descargar todas las entregas* de una tarea de Aules.
- Convierte cada entrega a Markdown: `.docx`, `.odt`, `.rtf`, `.html`, `.pdf` con texto, código y texto plano (`.py`, `.java`, `.sql`, `.sh`, `.ps1`, `.xml`, `.json`…), y `.zip` dentro de la entrega.
- Sustituye por un **código aleatorio nuevo en cada tarea** (A473, A118…):
  - nombres y apellidos de los alumnos, con o sin tildes y en mayúsculas;
  - formas pegadas tipo usuario: `jperez`, `juan.perez`, `JuanPerez`;
  - el nombre de un compañero que aparezca en otra entrega.
- Cambia emails, DNI/NIE y teléfonos por `[EMAIL]`, `[DNI]` y `[TELEFONO]`.
- Quita las imágenes, que pueden mostrar nombres.
- Guarda la tabla código-alumno de esa tarea solo en local, en la carpeta `PRIVADO/`.

**Preparar notas**
- Lee el `notas.csv` que devuelve la IA (`codigo;nota;comentario`).
- Busca la tabla de esa tarea, vuelve a poner los nombres y rellena la **hoja de calificaciones fuera de línea** de Aules, lista para subirla.
- Al terminar, ofrece **borrar la tabla de correspondencia**.

## Requisitos

| | Windows | LliureX / Linux |
| --- | --- | --- |
| Sistema | Windows 10 u 11 | LliureX (probado el instalador en Ubuntu 24.04); otras distribuciones basadas en Ubuntu o Debian |
| Python | Lo instala el instalador (3.12) si no está | Python 3.9 o superior, que ya trae LliureX |
| Permisos | Usuario normal, sin administrador | Contraseña de administrador (`sudo`) solo si falta el paquete `python3-venv` |
| Internet | Solo durante la instalación (unos 80 MB) | Igual |

No hace falta saber programar. Dependencias de Python: [`pypandoc_binary`](https://pypi.org/project/pypandoc-binary/) (incluye Pandoc) y [`pymupdf4llm`](https://pypi.org/project/pymupdf4llm/).

## Instalación en Windows

1. Descarga el repositorio: botón **Code → Download ZIP**, o la última versión en *Releases*.
2. Descomprímelo, por ejemplo en `Documentos`.
3. Haz doble clic en **`instalar.bat`**. Si Windows muestra "Windows protegió su PC", pulsa *Más información → Ejecutar de todas formas*.
4. Cuando termine, verás en el Escritorio dos iconos: **Anonimizar Aules** y **Preparar notas**.

## Instalación en LliureX (y otras distribuciones Linux)

1. Descarga el ZIP del repositorio y descomprímelo en tu carpeta personal, por ejemplo en `Documents/anonimizador-aules` (clic derecho → *Extraer* → *Extraer aquí*).
2. Entra en la carpeta con el gestor de archivos (Dolphin), haz clic derecho en un espacio vacío y elige **Abrir un terminal aquí**. Si no aparece, pulsa `F4` en Dolphin.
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

**Cómo se usa en LliureX:** arrastra el ZIP sobre el icono del Escritorio. También puedes hacer **clic derecho en el ZIP → Abrir con → Anonimizar Aules**. Para *Preparar notas*, selecciona a la vez `notas.csv` y la hoja de Aules, y haz clic derecho → **Abrir con → Preparar notas**. Se abre una terminal (Konsole) con el progreso; pulsa Intro para cerrarla.

**Desinstalar en Linux:** borra la carpeta del programa (incluida `.venv`) y los archivos `anonimizar-aules.desktop` y `preparar-notas.desktop` de `~/.local/share/applications/` y del Escritorio.

## Uso

1. **Aules:** en la tarea, elige *Descargar todas las entregas*.
2. Arrastra el ZIP sobre **Anonimizar Aules**. Se abre la carpeta `…_anonimizado`.
3. Revisa `00_todas_las_entregas.md` y súbelo a la IA junto con el enunciado y la rúbrica. Pide las notas en este formato:
   ```
   Devuélveme un archivo notas.csv con columnas separadas por punto y coma:
   codigo;nota;comentario
   (nota sobre 10; comentario sin saltos de línea ni punto y coma; una fila por código)
   ```
4. **Aules:** en la tarea, elige *Descargar hoja de calificaciones*. Antes hay que activar en la configuración de la tarea la *Hoja de calificaciones fuera de línea* y los *Comentarios de retroalimentación*.
5. Arrastra **a la vez** `notas.csv` y la hoja de Aules sobre **Preparar notas**.
6. Revisa las notas y sube `…_RELLENA.csv` a Aules con *Subir hoja de calificaciones*.
7. Borra la tabla de correspondencia cuando el programa lo pregunte. Borra también el ZIP de Aules y el listado `notas_con_nombres_*.csv`.

Uso desde la línea de comandos:

```bat
:: Windows
py anonimizar_aules.py "Tarea 3-12345.zip" [--nia] [--dias 30] [-o carpeta_salida]
py preparar_notas.py notas.csv "Calificaciones-...-12345.csv"
```

```bash
# LliureX / Linux (desde la carpeta del programa)
./anonimizar.sh "Tarea 3-12345.zip"
./preparar_notas.sh notas.csv "Calificaciones-...-12345.csv"
# o directamente:
.venv/bin/python anonimizar_aules.py "Tarea 3-12345.zip" --nia
```

`--nia` borra también los números de 8 cifras. No está activado por defecto porque borraría valores legítimos, como `11111111` en ejercicios de redes.

## Limitaciones conocidas

- **No es infalible.** No detecta nombres de personas que no han entregado la tarea (familiares, alumnos de otros grupos), ni datos personales escritos de formas no previstas. **Revisa siempre el archivo antes de subirlo.**
- Los PDF escaneados o las fotos de papel no tienen texto: el programa avisa y no los convierte.
- No convierte `.doc` antiguos, `.pptx`, `.xlsx` ni `.rar`: avisa para que los revises a mano.
- Para separar nombre y apellidos supone el formato "Nombre Apellido1 Apellido2" o "Apellidos, Nombre".
- **Solo está pensada para Aules (GVA).** No se ha probado en otras plataformas Moodle: el formato del ZIP de entregas y de la hoja de calificaciones puede variar según la versión, la configuración y el idioma, así que no se sabe cómo funcionará fuera de las plataformas de la GVA.
- Incluso en Aules, el formato de la hoja de calificaciones puede cambiar con las actualizaciones. **Prueba primero con una tarea de ensayo.**
- En Linux, el instalador se ha probado en Ubuntu 24.04, pero **todavía no en un LliureX real**. Se agradecen los avisos de quien lo pruebe.

## Protección de datos

La herramienta **seudonimiza**, no anonimiza del todo. Mientras el docente conserva la tabla código-alumno, para él los datos siguen siendo personales (RGPD, art. 4.5 y considerando 26). Para quien recibe los datos sin la tabla, el TJUE admite que pueden no serlo si no puede reidentificar a la persona por medios razonables ([C-413/23 P, EDPS v SRB, 4-9-2025](https://curia.europa.eu/juris/documents.jsf?num=C-413/23%20P)). Por eso:

- la tabla se queda en local y se recomienda borrarla en cuanto las notas están en Aules (RGPD, art. 5.1.e);
- los códigos cambian en cada tarea, así que las entregas de un alumno no se pueden enlazar a lo largo del curso;
- la IA solo propone, y la calificación la decide el docente (Reglamento de IA 2024/1689, anexo III, punto 3.b).

Esta sección es orientativa y **no es asesoramiento jurídico**. Antes de usar la herramienta, el docente debe asegurarse de que su uso es conforme con las instrucciones de su administración educativa y de su centro. En la Generalitat Valenciana, el Delegado de Protección de Datos atiende en dpd@gva.es.

## Descargo de responsabilidad

Este software, en su **versión 0.2 en pruebas**, se proporciona **"tal cual", sin garantía de ningún tipo**, expresa o implícita, en los términos de la [licencia MIT](LICENSE).

- Es una **versión en pruebas**, publicada para que otros docentes la prueben y ayuden a mejorarla. Puede contener errores.
- **Quien lo usa lo hace bajo su exclusiva responsabilidad.** Le corresponde revisar el resultado antes de subirlo a cualquier servicio externo, comprobar las notas antes de publicarlas y cumplir la normativa de protección de datos y las instrucciones de su administración.
- El autor **no se hace responsable** de ningún daño, pérdida de datos, filtración de datos personales, calificación errónea, sanción ni de cualquier otra consecuencia derivada de su uso o de la imposibilidad de usarlo.
- Este proyecto es una iniciativa personal. **No es una herramienta oficial** ni está avalado por la Conselleria d'Educació, la Generalitat Valenciana ni ninguna otra administración, ni tiene relación con Moodle, Anthropic, OpenAI, Microsoft ni Google.
- No se ha probado en plataformas Moodle distintas de Aules (GVA); su uso en otras plataformas es experimental y queda bajo la responsabilidad de quien lo use.
- Ninguna parte de este repositorio constituye asesoramiento jurídico.

## Contribuir

Los avisos de errores y las propuestas de mejora son bienvenidos en *Issues*. Indica tu sistema (Windows o LliureX con su versión) y la plataforma Moodle. **No adjuntes nunca entregas reales, tablas de la carpeta `PRIVADO` ni datos de alumnos**: usa siempre datos inventados.

## Historial de versiones

- **0.2** (diciembre de 2026). Soporte para LliureX y Linux: instalador `instalar.sh` con entorno propio (`.venv`), lanzadores en el Escritorio y en *Abrir con*. Se abre la carpeta de resultados también en Linux. Aviso de que no se ha probado en plataformas Moodle distintas de Aules.
- **0.1** (diciembre de 2026). Primera versión en pruebas: anonimización con códigos aleatorios por tarea, conversión a Markdown, *Preparar notas* con la hoja de calificaciones de Aules e instalador automático para Windows.

## Licencia

[MIT](LICENSE) © 2026 José Luis Cebrián Márquez
