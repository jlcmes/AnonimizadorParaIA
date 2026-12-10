# Anonimitzador d'Aules: guia per al professorat

Versió 0.5 (en proves) · Desembre de 2026 · [Tornar al README](../README.md) · [Guía en castellano](guia-profesorado.md)

## Per a què servix

El paquet porta dues eines. **Anonimizar Aules** lleva els noms i les dades personals dels lliuraments abans que els puges a una IA perquè t'ajude a corregir: li dones el ZIP d'Aules i en un minut tens els lliuraments en text, amb un codi aleatori per alumne (A473, A118…) diferent en cada tasca. **Preparar notas** fa el camí de tornada: agafa les notes que proposa la IA, els torna a posar el nom de cada alumne i ompli el full de qualificacions d'Aules.

**Pseudonimitza mentre corregixes i anonimitza en acabar.** Quan Preparar notas torna a posar els noms a les notes, destruïx la taula de correspondència. Des d'eixe moment, el que va rebre la IA és anònim.

Per què fa falta: amb el compte corporatiu `@edu.gva.es`, Copilot funciona sota el contracte de la Conselleria amb Microsoft. Amb altres IA (Claude, ChatGPT, Gemini) usades amb el teu compte personal no hi ha contracte, així que només has de pujar treballs **sense dades que identifiquen l'alumne**.

Tot el procés es fa en el teu ordinador. Ni els lliuraments originals ni la llista d'alumnes n'ixen.

Versió 0.5, en proves: utilitza-la sota la teua responsabilitat. Està pensada per a Aules i **no s'ha provat en altres plataformes Moodle**, així que no se sap com funcionarà fora de les de la GVA.

Els noms de les icones (*Anonimizar Aules*, *Preparar notas*) i els missatges del programa estan en castellà; en esta guia els escrivim tal com apareixen en pantalla.

## Què necessites

- Un ordinador amb LliureX o amb **Windows 10 o 11**, millor el teu personal. Els equips gestionats per la Conselleria poden bloquejar la instal·lació.
- **Connexió a internet**, només durant la instal·lació (es descarreguen uns 300 MB).
- El ZIP del teu sistema, descarregat de la pàgina de Releases del repositori en GitHub: `anonimizador-aules-v0.5-windows.zip` o `anonimizador-aules-v0.5-linux.zip`.
- No necessites saber programar ni instal·lar res a mà: l'instal·lador ho fa tot.

## Instal·lació en Windows (només la primera vegada)

Tardes uns 10 minuts (es descarreguen uns 300 MB, sobretot per l'OCR) i no has d'escriure res. Si ja tenies una versió anterior, torna a executar l'instal·lador de la nova.

1. **Descomprimix el ZIP.** Botó dret sobre *anonimizador-aules-v0.5-windows.zip* → *Extraure-ho tot…* → tria *Documents* → *Extrau*. No l'executes des de dins del ZIP sense descomprimir: no funcionarà.
2. **Obri la carpeta** *anonimizador-aules-v0.5-windows* que s'ha creat.
3. **Doble clic en `instalar.bat`.**
4. Si apareix l'avís de **Windows protegint l'ordinador** («Windows protegió su PC» en castellà), prem *Més informació* → *Executa igualment* (*Más información* → *Ejecutar de todas formas*). Ix perquè el fitxer ve d'internet; és normal.
5. S'obri una **finestra negra**. Espera sense tancar-la. Voràs tres passos:
   1. Busca Python i, si no el tens, el descarrega i l'instal·la a soles.
   2. Instal·la els components que lligen Word, LibreOffice, PDF, PowerPoint i Excel, i l'OCR.
   3. Crea a l'Escriptori dues icones: **Anonimizar Aules** i **Preparar notas**.
6. Quan pose **LISTO**, prem una tecla per a tancar.

Si en algun pas ix un missatge amb **\[X\]**, mira la secció *Problemes freqüents*.

## Instal·lació en LliureX

Des de la versió 0.2 també funciona en LliureX. Només cal escriure una ordre en el terminal, una vegada.

1. **Descomprimix el ZIP** en la teua carpeta personal, per exemple en *Documents*: clic dret → *Extrau* → *Extrau ací*.
2. Entra en la carpeta *anonimizador-aules-v0.5-linux* amb Dolphin, fes clic dret en un buit i tria **Obri un terminal ací**. Si no apareix, prem **F4**.
3. Escriu `bash instalar.sh` i prem Intro.
4. Si et demana la contrasenya, és la del teu usuari de LliureX. En escriure-la no es veu res; és normal.
5. Espera que pose **LISTO** i prem Intro.

Es creen els llançadors **Anonimizar Aules** i **Preparar notas** a l'Escriptori i al menú. Si l'Escriptori pregunta si són de confiança, marca'ls com a executables. Per a usar-los, arrossega el fitxer sobre la icona, o fes clic dret en el fitxer → **Obri amb** → *Anonimizar Aules* o *Preparar notas*. S'obri un terminal amb el progrés.

En els ordinadors de l'aula pot ser que el teu usuari no tinga permisos d'administrador. Si l'instal·lador demana instal·lar *python3-venv* i no pots, demana al coordinador TIC que l'instal·le o usa el teu portàtil.

## Descarregar els lliuraments d'Aules

1. Entra en la tasca d'Aules.
2. Obri la llista de lliuraments.
3. En el menú d'accions, tria l'opció per a **descarregar tots els lliuraments** (en castellà, *Descargar todas las entregas*).
4. Es descarrega un ZIP en la teua carpeta *Baixades*. **No el descomprimisques**: el programa l'usa tal qual.

Truc: si actives els **lliuraments anònims** en la configuració de la tasca (apartat de qualificació; en castellà, *Envíos anónimos*) abans que comencen els lliuraments, Aules ja els descarrega com «Participante 123456». El programa també els accepta i els anomena P123456.

## Anonimitzar els lliuraments

1. **Arrossega el ZIP** d'Aules i deixa'l anar damunt de la icona **Anonimizar Aules** de l'Escriptori.
2. S'obri una finestra negra que mostra cada alumne amb el seu codi i quantes dades ha llevat.
3. En acabar s'obri a soles una carpeta amb el nom del ZIP acabat en **\_anonimizado**, al costat del ZIP. Conté:
   - **A473.md, A118.md…**: el lliurament de cada alumne, en text.
   - **00\_todas\_las\_entregas.md**: tots junts en un sol fitxer.
4. Si la finestra mostra **«Revisa a mano»**, són fitxers que convé mirar: imatges i pàgines escanejades llegides amb OCR (comprova que el text siga correcte) o fitxers que no s'han pogut convertir, com formats antics d'Office (.doc, .ppt, .xls) o comprimits danyats. Estos últims corregix-los tu directament en Aules.
5. **Obri 00\_todas\_las\_entregas.md** amb el Bloc de notes en Windows (botó dret → *Obri amb* → *Bloc de notes*) o amb Kate en LliureX, i repassa'l per damunt. Busca si queda algun nom, sobretot en les portades.

Pots deixar anar diversos ZIP alhora, de tasques diferents. Cadascun genera la seua carpeta.

## Corregir amb la IA

Puja a la IA **només els fitxers de la carpeta \_anonimizado**: el fitxer 00\_todas\_las\_entregas.md o els A473.md, A118.md… que vulgues. Adjunta també l'enunciat i la rúbrica. Després escriu alguna cosa així:

```
T'adjunte l'enunciat, la rúbrica i els lliuraments anonimitzats de la tasca.
Cada lliurament està identificat per un codi (A473, A118...).
Corregix cada lliurament segons la rúbrica i torna'm un fitxer notas.csv
amb estes tres columnes, separades per punt i coma, amb aquests noms exactes:
codigo;nota;comentario
- nota: número sobre 10 amb fins a dos decimals.
- comentario: dues o tres frases per a l'alumne, en valencià i en to proper,
  sense salts de línia i sense punt i coma.
Una fila per codi, tots els codis. Al final, a banda del fitxer,
resumix els errors que es repetixen en diversos alumnes.
```

Deixa les capçaleres de les columnes en castellà (`codigo;nota;comentario`), que és el que espera Preparar notas.

La IA només **proposa**. Revisa les seues notes i comentaris abans de posar-los: l'avaluació la decidixes tu.

## Passar les notes a Aules

Ho fa **Preparar notas**, sense copiar res a mà. La primera vegada, activa en la configuració de la tasca, en els tipus de retroacció, el **full de qualificacions fora de línia** i els **comentaris de retroacció** (en castellà, *Hoja de calificaciones fuera de línea* i *Comentarios de retroalimentación*).

1. Descarrega el **notas.csv** que t'ha donat la IA.
2. En la llista de lliuraments d'Aules, tria en el menú d'accions l'opció per a **descarregar el full de qualificacions** (*Descargar hoja de calificaciones*).
3. Selecciona els dos fitxers alhora i **arrossega'ls sobre la icona Preparar notas**.
4. Al costat del full d'Aules apareix el fitxer **…\_RELLENA.csv**, amb la nota i el comentari de cada alumne. Obri'l amb Excel o LibreOffice per a revisar-lo.
5. En eixe moment el programa **destruïx la taula de correspondència**: la sobreescriu i l'esborra. Només la conserva si la IA ha tornat codis que no estan en la taula (senyal que has triat malament la tasca).
6. **Revisa les notes.** Si un alumne s'ha quedat sense nota o no apareix en el full, el programa crea a més **notas\_con\_nombres\_….csv** perquè no es perda res: posa-li la nota a mà en Aules.
7. En Aules tria l'opció per a **pujar el full de qualificacions** (*Subir hoja de calificaciones*), puja el fitxer \_RELLENA.csv i confirma.

Si no uses el full d'Aules, arrossega només notas.csv: obtens el llistat amb noms, poses les notes a mà i la taula s'esborra igualment.

Com que la taula ja no existix, si has de tornar a corregir la mateixa tasca amb la IA, **anonimitza-la una altra vegada des del principi**: es generen codis nous.

## Quan s'esborra la taula de correspondència

La taula es **destruïx a soles** en executar Preparar notas. Mentre existix, els lliuraments anonimitzats i el que t'ha tornat la IA es poden relacionar amb cada alumne; tan bon punt s'esborra, ja no els pot relacionar ningú, ni tan sols tu.

- **Com s'esborra:** el programa sobreescriu el fitxer amb dades aleatòries abans d'eliminar-lo, perquè no es puga recuperar amb programes de recuperació de fitxers.
- **Taules oblidades:** si anonimitzes una tasca i mai executes Preparar notas, Anonimizar Aules esborra eixa taula automàticament passats 30 dies.
- **El ZIP d'Aules:** en acabar d'anonimitzar, el programa oferix esborrar-lo, perquè conté els noms i els lliuraments continuen en Aules.
- **En LliureX**, la carpeta PRIVADO només la pot obrir el teu usuari.

El que has d'esborrar tu quan hages pujat les notes: el fitxer `…_RELLENA.csv` i, si s'ha creat, `notas_con_nombres_….csv`. No pugues mai a una IA res de la carpeta PRIVADO.

Un límit: en discos SSD, sobreescriure un fitxer no garantix destruir-lo físicament. Si el teu equip té el disc xifrat (BitLocker en Windows, xifratge de disc en LliureX), eixa protecció ja està coberta.

## Què lleva i què no

| En el lliurament apareix… | Què fa el programa |
| --- | --- |
| Nom o cognoms d'un alumne (amb accent o sense, en majúscules) | El canvia pel seu codi d'eixa tasca: \[A473\] |
| Nom d'un company que també ha lliurat | El canvia pel codi del company |
| Nom que compartixen dos alumnes (dos «Pablo») | El canvia per \[ALUMNO\] |
| Usuari o nom junt: jperez, juan.perez, JuanPerez | El canvia pel codi |
| Correu electrònic, DNI o NIE, telèfon | \[EMAIL\], \[DNI\], \[TELEFONO\] |
| Paraula comuna en minúscula («la mesa» encara que algú es cognomene Mesa) | La deixa tal qual |
| Imatges i captures de pantalla | Llig el seu text amb OCR en el teu ordinador i l'anonimitza; la imatge no s'envia mai |
| PDF escanejat o foto d'un paper | El llig amb OCR (des de la v0.5) i t'avisa perquè revises el text. La lletra manuscrita la llig malament |
| Formats antics d'Office: .doc, .ppt i .xls (els .pptx, .xlsx, .ods, .rar i .7z sí que es lligen des de la v0.5) | No els convertix; t'avisa |
| Noms de gent que no ha lliurat la tasca (familiars, alumnes d'un altre grup) | **No els detecta**: revisa-ho tu |

Els números de 8 xifres (NIA) no es lleven per defecte, perquè el programa esborraria també coses com 11111111 en exercicis de xarxes. El més senzill és demanar a l'alumnat que no pose el NIA en els treballs.

## Base legal

L'eina **pseudonimitza durant la correcció i anonimitza en acabar**. Mentre corregixes existix la taula codi-alumne, només en el teu ordinador, i les dades estan pseudonimitzades. En executar Preparar notas la taula es destruïx: els codis eren aleatoris i diferents en cada tasca, així que els lliuraments i les notes que va rebre la IA passen a ser **anònims** i ja ningú, ni tan sols tu, els pot relacionar amb un alumne. L'única cosa que ho impediria és que el contingut mateix d'un lliurament identifique l'autor; per això cal revisar el fitxer abans de pujar-lo.

| Norma | Què establix | Com ho aplica l'eina |
| --- | --- | --- |
| [RGPD (Reglament UE 2016/679)](https://eur-lex.europa.eu/eli/reg/2016/679/oj), art. 4.5 i considerant 26 | Definix la pseudonimització: dades que només s'atribuïxen a una persona amb informació addicional guardada a banda. Les dades pseudonimitzades continuen sent personals; les anònimes, no | La taula codi-alumne és eixa informació addicional: es guarda a banda, en el teu equip, i mai n'ix |
| RGPD, art. 5.1.c (minimització) | Només es tracten les dades necessàries per a la finalitat | A la IA només li arriba el contingut del lliurament, sense nom, correu, DNI, telèfon ni imatges |
| RGPD, art. 5.1.e (limitació del termini de conservació) | Les dades identificables es conserven només el temps necessari | La taula es destruïx en tornar a posar els noms a les notes; les oblidades, als 30 dies |
| RGPD, arts. 25 i 32 | Protecció de dades des del disseny; la pseudonimització figura com a mesura tècnica adequada | Tot el procés es fa en local, abans que res isca de l'equip |
| [TJUE, assumpte C-413/23 P, EDPS v SRB](https://curia.europa.eu/juris/documents.jsf?num=C-413/23%20P) (4-9-2025) | Una dada pseudonimitzada pot no ser personal per a qui la rep si no pot reidentificar la persona per mitjans raonables | La IA rep codis aleatoris sense la taula. Els codis canvien en cada tasca, així que no es poden enllaçar els lliuraments d'un alumne al llarg del curs |
| CEPD, Directrius 01/2025 sobre pseudonimització (esborrany) | Criteri més estricte que el del TJUE: la dada pseudonimitzada continua sent personal | Per prudència: revisar el fitxer abans de pujar-lo i no pujar lliuraments amb dades sensibles (salut, situació familiar) |
| [LOE, disposició addicional 23a](https://www.boe.es/buscar/act.php?id=BOE-A-2006-7899) | Els centres poden tractar les dades de l'alumnat necessàries per a la seua funció educativa; el professorat té deure de sigil | Corregir i avaluar és funció educativa; el deure de sigil és el motiu de no cedir dades identificables a tercers sense contracte |
| [Resolució de 28 de juny de 2018](https://portal.edu.gva.es/blogs/s1/wp-content/uploads/sites/73/2024/07/DLFE-1564885.pdf), Sotssecretaria de la Conselleria | Instruccions de protecció de dades en els centres públics de la Comunitat Valenciana | La Conselleria és la responsable del tractament. Amb el compte `@edu.gva.es`, Copilot funciona sota el seu contracte; les IA sense contracte només reben dades pseudonimitzades |
| [Reglament d'IA (UE) 2024/1689](https://ai-act-service-desk.ec.europa.eu/es/ai-act/annex-3), annex III, punt 3.b | Considera d'alt risc els sistemes d'IA destinats a avaluar resultats d'aprenentatge | La IA només proposa. Les notes les revisa, les decidix i les puja el docent |

Esta secció és orientativa i no és assessorament jurídic. Davant de qualsevol dubte, consulta el Delegat de Protecció de Dades de la Generalitat: dpd@gva.es.

## Problemes freqüents

Els missatges del programa apareixen en castellà; ací els tens tal com ixen en pantalla.

| Què veus | Què has de fer |
| --- | --- |
| «Windows protegió su PC» | *Més informació* → *Executa igualment* (*Más información* → *Ejecutar de todas formas*) |
| «Primero descomprime el ZIP» | Botó dret sobre el ZIP → *Extraure-ho tot…* i executa instalar.bat des de la carpeta extreta |
| «\[X\] No se pudo instalar Python» | Instal·la'l a mà des de [python.org/downloads](https://www.python.org/downloads/) marcant **Add python.exe to PATH**, i torna a executar instalar.bat |
| La instal·lació es bloqueja o demana contrasenya d'administrador | L'equip està gestionat i no deixa instal·lar. Usa el teu ordinador personal o parla amb el coordinador TIC |
| «\[X\] Fallo la instalación de componentes» | Comprova la connexió a internet i torna a executar instalar.bat |
| «No encuentro Python» | Executa primer instalar.bat |
| «Arrastra el ZIP encima» o «Arrastra encima…» | Has fet doble clic en la icona. Cal arrossegar els fitxers i deixar-los anar damunt |
| «Este ZIP no parece una descarga de Aules» | Descarrega'l una altra vegada amb l'opció de descarregar tots els lliuraments, sense descomprimir-lo ni modificar-lo |
| «No he encontrado notas con códigos (A123)» | La IA no ha tornat el format demanat. Torna a demanar-li el fitxer notas.csv amb les columnes codigo;nota;comentario |
| «Ninguna tabla de PRIVADO contiene estos códigos» | La taula ja s'ha esborrat, o has anonimitzat la tasca una altra vegada després de corregir (els codis canvien). Torna a anonimitzar i a corregir |
| «Varias tablas encajan» | Escriu el número de la taula amb el nom de la tasca correcta |
| «No encontrados en la hoja de Aules» | Eixos alumnes no estan en el full: posa la seua nota a mà en Aules |
| El full no té comentaris | Activa els comentaris de retroacció en la tasca i descarrega el full una altra vegada |
| Aules rebutja el full en pujar-lo | Algú ha canviat una nota en Aules després de descarregar el full. Descarrega'l de nou i repetix *Preparar notas* |
| La icona de l'Escriptori ha deixat de funcionar | Has mogut la carpeta del programa. Torna a executar instalar.bat des del seu nou lloc |
| L'antivirus avisa | Permet el fitxer: és un programa de text que pots obrir i llegir amb el Bloc de notes |
