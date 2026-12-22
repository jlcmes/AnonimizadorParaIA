# Tutorial: corregir una tasca d'Aules amb ajuda de la IA sense donar dades de l'alumnat

*[Versión en castellano](TUTORIAL.md) · [English version](TUTORIAL_en.md)*

Este tutorial seguix un exemple real de principi a fi: una pràctica de 4 alumnes que es corregix amb ajuda d'una IA sense que la IA veja cap nom. No cal saber d'informàtica.

![Els cinc passos: Aules, Anonimizar Moodle, IA, Preparar notas i Aules](tutorial/00_flujo_va.png)

**La idea en una frase:** el programa lleva els noms abans que la IA veja res, i els torna a posar a les notes al final. Els noms no ixen mai del teu ordinador.

> ⚠️ **Versió 1.3, en proves.** Utilitza-la sota la teua responsabilitat i revisa sempre el que puges a la IA. L'exemple usa Aules, però servix igual per a qualsevol Moodle; el format pot variar segons la versió, així que fes abans una prova.

Els noms de les icones (*Anonimizar Moodle*, *Preparar notas*) i els missatges del programa estan en castellà; en este tutorial els escrivim tal com apareixen en pantalla.

> 💻 **No pots instal·lar programes?** Usa la **versió web**: la pàgina https://jlcmes.github.io/MoodleAnonymizer/ fa el mateix dins del navegador, sense instal·lar res i sense enviar res a internet. Els passos són els mateixos; en compte d'arrossegar els fitxers sobre les icones de l'Escriptori, els arrossegues sobre la pàgina, i el text anonimitzat el veus en la mateixa pàgina i el descarregues amb un botó. Cal anonimitzar i preparar les notes en el mateix ordinador i navegador, i **no en una finestra privada o d'incògnit** (en tancar-la es perdria la taula). La web no pot esborrar el ZIP d'Aules: esborra'l tu.

---

## L'exemple

- **Tasca:** «Pràctica 3 Xarxes», de 1r SMR.
- **Alumnat:** 4 alumnes inventats per a l'exemple. Han lliurat un Word amb una captura de pantalla, un PDF, un document de LibreOffice i un PowerPoint.
- **Què necessites:** un ordinador amb Windows 10 o 11 o amb LliureX, i una IA per a corregir (Claude, ChatGPT, Gemini…).

Amb més alumnes o amb altres tipus de fitxer es fa exactament igual.

---

## Abans de començar: instal·lar (només la primera vegada)

### En Windows

1. Descarrega **`anonimizador-moodle-v1.3-windows.zip`** de la pàgina de [Releases](../../releases/latest).
2. Clic dret sobre el ZIP → **Extraer todo…** → **Extraer** (si el teu Windows està en valencià, **Extrau-ho tot…** → **Extrau**). És important descomprimir-lo: si l'obris sense extraure'l, no funciona.
3. En la carpeta extreta, doble clic en **`instalar.bat`**.
   - Si apareix l'avís «Windows protegió su PC» («Windows ha protegit l'ordinador»), prem **Más información** (*Més informació*) i després **Ejecutar de todas formas** (*Executa igualment*).
4. La finestra ho fa tot a soles: instal·la Python si no el tens, descarrega els components (uns 300 MB) i crea les icones. Pot tardar uns 10 minuts. **No la tanques** fins que pose **LISTO**; aleshores prem qualsevol tecla per a tancar-la.

![Instal·lador acabat](tutorial/01_instalador.png)

En acabar tindràs dues icones noves a l'Escriptori: **Anonimizar Moodle** i **Preparar notas**.

### En LliureX

1. Descarrega **`anonimizador-moodle-v1.3-linux.zip`** de [Releases](../../releases/latest) i descomprimix-lo en la teua carpeta personal, per exemple en *Documents* (clic dret → **Extrau ací**).
2. Entra en la carpeta, clic dret en un buit → **Obri un terminal ací** o una opció semblant (o prem **F4** en Dolphin).
3. Escriu `bash instalar.sh` i prem Intro. Si et demana la contrasenya, és la del teu usuari (en escriure-la no es veu res).
4. Quan pose **LISTO**, tindràs les mateixes dues icones a l'Escriptori. Si pregunten si són de confiança, tria **Confia i executa**.

> No funciona en ordinadors del centre que no deixen instal·lar programes. Usa el teu ordinador personal o la versió web.
>
> **No moges ni esborres la carpeta del programa** després d'instal·lar-lo: les icones la usen, i dins guarda (en la subcarpeta `PRIVADO`) la taula que relaciona codis i noms.

---

## Pas 1 · Descarrega els lliuraments d'Aules

1. Entra en la tasca d'Aules i obri la llista de lliuraments.
2. En el menú d'accions, tria l'opció per a **descarregar tots els lliuraments** (en castellà, *Descargar todas las entregas*).
3. Es descarrega un ZIP en la teua carpeta **Baixades**. **No el descomprimisques.**

En l'exemple, el ZIP es diu `SMR1-Práctica 3 Redes-48213.zip`.

## Pas 2 · Anonimitza

**Arrossega el ZIP** i deixa'l anar damunt de la icona **Anonimizar Moodle**:

![Arrossegar el ZIP sobre Anonimizar Moodle](tutorial/02_escritorio.png)

Primer et fa una pregunta: **¿Leer las imágenes?** (llegir les imatges). Si els lliuraments tenen captures de pantalla, fotos o PDF escanejats que necessites corregir, prem **Intro** (sí): també s'anonimitzen, però tarda més. Si només són text o no et fan falta, escriu **n** i prem Intro: anirà molt més ràpid i les imatges no s'envien a la IA (s'ometen).

S'obri una finestra que mostra cada alumne amb **el seu codi** i quantes dades li ha llevat. Al final pregunta si esborres el ZIP original: respon **s** i prem Intro (els lliuraments continuen en Aules). Després prem qualsevol tecla per a tancar la finestra.

![L'anonimitzador ha acabat](tutorial/03_anonimizar.png)

Cada alumne rep un **codi aleatori** (A338, A614…), diferent en cada tasca. Quin codi és de qui només ho sap el teu ordinador.

> **Anonimitza cada tasca una sola vegada.** Si tornes a arrossegar el mateix ZIP abans d'acabar, el programa et pregunta abans: si acceptes, es generen codis nous i els que ja té la IA deixen de servir.

## Pas 3 · Dona-hi un colp d'ull abans de pujar res

En acabar s'obri a soles una carpeta nova, al costat del ZIP:

![Carpeta amb els lliuraments anonimitzats](tutorial/04_carpeta_va.png)

- **`00_todas_las_entregas.md`**: tots els lliuraments junts. És el que pujaràs a la IA.
- **`A338.md`, `A614.md`…**: un lliurament per alumne, per si prefereixes pujar-los per separat.

Així queda el lliurament de Lucía, l'alumna d'exemple:

![Abans i després d'anonimitzar](tutorial/05_antes_despues_va.png)

- El seu nom, el seu correu i el seu usuari de Windows han desaparegut, **també el que eixia dins de la captura de pantalla**.
- La captura no s'envia: s'envia només el seu text.
- Si un alumne anomena un company que també ha lliurat la tasca («He trabajado con Hugo»), Hugo també es canvia pel seu codi.

**Obri'l i repassa'l per damunt** (en Windows, clic dret → *Obri amb* → *Bloc de notes*; en LliureX, amb Kate). Mira sobretot les portades. El programa no pot saber el nom d'algú que no ha lliurat la tasca, com un familiar o un alumne d'un altre grup, ni un malnom que no estiga en Moodle (*Paco* per *Francisco*).

## Pas 4 · Demana a la IA que corregisca

Obri la teua IA i adjunta tres coses:

1. el fitxer **`00_todas_las_entregas.md`**,
2. l'**enunciat** de la tasca,
3. la teua **rúbrica** o criteris de correcció.

Després copia i apega este missatge:

```
T'adjunte l'enunciat, la rúbrica i els lliuraments anonimitzats de la tasca.
Cada lliurament està identificat per un codi (A338, A614...).
Corregix cada lliurament segons la rúbrica i torna'm un fitxer notas.csv
amb estes tres columnes, separades per punt i coma, amb estos noms exactes:
codigo;nota;comentario
- nota: només un número sobre 10, amb fins a dos decimals (sense lletres ni %).
- comentario: dues o tres frases per a l'alumne, en valencià i en to proper,
  sense salts de línia i sense punt i coma.
Una fila per codi, tots els codis. Al final, a banda del fitxer,
resumix els errors que es repetixen en diversos alumnes.
```

Deixa les capçaleres de les columnes en castellà (`codigo;nota;comentario`), que és el que espera Preparar notas.

La IA et tornarà un fitxer **`notas.csv`**. Descarrega'l. En l'exemple, conté una cosa així:

```
codigo;nota;comentario
A642;9;Molt bé: la IP fixa i la màscara són correctes i la captura ho demostra...
A338;6,5;Bon treball amb la IP, però en una xarxa /24 hi ha 254 adreces útils...
A823;8;Respostes correctes i ben explicades. T'ha faltat incloure la captura...
A614;7;Has comprovat la connexió amb ping, molt bé! Falta indicar la màscara...
```

Comprova que hi ha una fila per cada alumne. Si la IA et mostra la taula en pantalla en compte de donar-te un fitxer, demana-li que te'l done com a fitxer descarregable; si no pot, copia el text en el Bloc de notes (o en Kate) i guarda'l com a `notas.csv`.

> **La IA només proposa.** Llig les seues notes i comentaris amb criteri: la nota la poses tu.

## Pas 5 · Descarrega el full de qualificacions d'Aules

Este full és el que permet pujar totes les notes de colp.

1. **Només la primera vegada:** en la configuració de la tasca, en els tipus de retroacció, activa el **full de qualificacions fora de línia** i els **comentaris de retroacció** (en castellà, *Hoja de calificaciones fuera de línea* i *Comentarios de retroalimentación*).
2. En la llista de lliuraments, en el menú d'accions, tria l'opció per a **descarregar el full de qualificacions** (*Descargar hoja de calificaciones*).

Es descarrega un fitxer com `Calificaciones-SMR1-Práctica 3 Redes-48213.csv`, amb els noms dels teus alumnes i les notes en blanc.

## Pas 6 · Torna a posar els noms

Selecciona **els dos fitxers alhora** (`notas.csv` i el full d'Aules: fes clic en un i, amb la tecla **Ctrl** premuda, clic en l'altre) i **arrossega'ls sobre la icona Preparar notas**:

![Arrossegar els dos fitxers sobre Preparar notas](tutorial/08_preparar_arrastrar.png)

![Preparar notas ha acabat](tutorial/06_preparar_notas.png)

El programa fa dues coses:

1. **Ompli el full d'Aules** amb la nota i el comentari de cada alumne, ja amb el seu nom. El resultat es diu `…_RELLENA.csv`.
2. **Destruïx la taula que relaciona codis i noms.** Des d'eixe moment, el que té la IA és totalment anònim: ningú, ni tan sols tu, pot saber de qui era cada lliurament.

## Pas 7 · Revisa i puja les notes a Aules

Obri el fitxer `…_RELLENA.csv` amb Excel o LibreOffice i repassa'l (LibreOffice mostra primer una finestra d'importació: prem **D'acord**). **Tanca'l sense guardar els canvis**: si el guardes, Excel o LibreOffice poden canviar-li el format i Aules podria no acceptar-lo.

![El full de qualificacions omplit](tutorial/07_hoja_rellena.png)

Si estàs d'acord, torna a Aules i, en el menú d'accions de la tasca, tria l'opció per a **pujar el full de qualificacions** (*Subir hoja de calificaciones*). Puja el fitxer `…_RELLENA.csv` i confirma. Les notes i els comentaris apareixen en Aules, a cada alumne.

Si vols canviar alguna nota, canvia-la directament en Aules després de pujar el full.

## Pas 8 · Neteja

Quan les notes ja estiguen en Aules, esborra de la teua carpeta **Baixades**:

- el fitxer `…_RELLENA.csv` (té noms i notes),
- el llistat `notas_con_nombres_….csv`, si el programa l'ha creat,
- el ZIP d'Aules, si no l'has esborrat en el pas 2.

La carpeta `_anonimizado` pots conservar-la o esborrar-la: ja no conté res que identifique ningú.

---

## Preguntes freqüents

**Puc usar açò d'acord amb la normativa de protecció de dades?**
L'eina està pensada per a complir-la: a la IA només li arriba text sense dades personals, i la taula de correspondència es destruïx en acabar. L'explicació completa, amb la normativa, està en la [guia per al professorat](docs/guia-professorat.md#base-legal). Davant de qualsevol dubte, consulta el Delegat de Protecció de Dades de la Generalitat: dpd@gva.es.

**I si en el fitxer veig un nom que s'ha escapat?**
No el pugues així. Esborra'l a mà en el fitxer (o canvia'l per `[ALUMNO]`), guarda'l i puja'l després.

**Llig fotos i PDF escanejats?**
Sí, llig el text imprés i les captures de pantalla. La lletra escrita a mà la llig malament: eixos lliuraments corregix-los tu.

**Quins fitxers accepta?**
Word, LibreOffice, PDF, PowerPoint, Excel, LibreOffice Calc, codi, fotos i comprimits ZIP, RAR o 7z. No accepta els formats antics d'Office (`.doc`, `.ppt`, `.xls`): el programa t'avisa.

**Quina IA utilitze?**
Qualsevol que et deixe adjuntar fitxers. Amb el teu compte `@edu.gva.es`, Copilot funciona sota el contracte de la Conselleria; amb altres (Claude, ChatGPT, Gemini…) i el teu compte personal, puja només els fitxers anonimitzats. Si la teua IA té l'opció de no usar les teues converses per a entrenar, desactiva-la.

**I si la tasca té molts alumnes?**
Amb grups grans, la IA pot tallar la resposta o saltar-se alumnes. Puja-li els lliuraments per tandes (els fitxers `A338.md`, `A614.md`… de la carpeta) i demana-li un `notas.csv` per tanda. Al final arrossega tots els `notas.csv` alhora, junt amb el full d'Aules, sobre Preparar notas.

**I les notes amb decimals?**
Valen amb coma o amb punt (6,5 o 6.5): el programa les escriu com les espera Aules. El que no fa és canviar l'escala: si la qualificació màxima de la tasca en Aules no és 10 (per exemple, 100), demana a la IA la nota sobre eixa màxima.

**Puc tornar a corregir la mateixa tasca amb la IA?**
Sí, però has d'anonimitzar-la una altra vegada des del pas 2, perquè la taula ja no existix i els codis seran nous.

**Necessite internet?**
Només per a instal·lar (o, en la versió web, per a obrir la pàgina) i per a parlar amb la IA. L'anonimitzador i Preparar notas funcionen sense connexió.

---

## Problemes freqüents

Els missatges del programa apareixen en castellà; ací els tens tal com ixen en pantalla.

| Què passa | Què has de fer |
| --- | --- |
| *«Windows protegió su PC»* | **Más información** → **Ejecutar de todas formas** (*Més informació* → *Executa igualment*). |
| *«Primero descomprime el ZIP»* | Clic dret sobre el ZIP → **Extraer todo** (*Extrau-ho tot*) i torna a executar l'instal·lador. |
| *«No encuentro Python»* | Executa primer l'instal·lador. |
| En fer doble clic en una icona ix *«Arrastra…»* | Les icones no s'obrin amb doble clic: cal **arrossegar** els fitxers damunt. |
| *«Este ZIP no parece una descarga de Aules»* | Torna a descarregar els lliuraments amb l'opció de descarregar-los tots, sense descomprimir el ZIP. |
| *«Notas mayores que la calificación máxima»* | La IA ha puntuat sobre una altra escala (per exemple, sobre 10 en una tasca sobre 100). Demana-li les notes sobre l'escala de la tasca, o corregix-les en Aules. |
| *«Notas que no son un número»* | La IA ha posat lletres, percentatges o notes com 17/20. Eixos alumnes es queden sense nota en el full i la taula no s'esborra. Demana les notes una altra vegada només amb números i repetix el pas. |
| *«Revisa a mano»* | Hi ha fitxers que convé mirar: textos llegits d'imatges o formats que no ha pogut llegir. Corregix-los a mà. |
| *«No he encontrado notas con códigos»* | La IA no ha tornat el format demanat. Torna a demanar-li el `notas.csv` amb les columnes `codigo;nota;comentario`. |
| *«Ninguna tabla de PRIVADO contiene estos códigos»* o *«No hay ninguna tabla en la carpeta PRIVADO»* | Ja s'ha usat Preparar notas amb esta tasca, l'has anonimitzada una altra vegada després de corregir, o has instal·lat una versió nova en una altra carpeta. Comença de nou des del pas 2. |
| En pujar el full, Aules no canvia algunes notes | Eixes notes s'havien modificat en Aules després de descarregar el full. Puja una altra vegada el mateix `…_RELLENA.csv` marcant la casella que permet actualitzar els registres modificats més recentment en Aules, o posa eixes notes a mà. No repetisques Preparar notas: la taula ja s'ha esborrat. |

Més detalls en la [guia per al professorat](docs/guia-professorat.md).

---

*Creat per José Luis Cebrián Márquez amb l'ajuda de [Claude](https://claude.ai) (Anthropic). Llicència MIT.*
