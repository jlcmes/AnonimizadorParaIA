MOODLE ANONYMIZER (WINDOWS) - v1.3 (BETA)
=====================================================
Use it at your own risk. It works with Moodle; the format can vary between
versions, so try it first with a practice assignment. Read README.md
(disclaimer and full instructions, in English at the top).
Step-by-step tutorial with pictures: Tutorial_moodle_anonymizer_en.pdf
Web version, nothing to install: https://jlcmes.github.io/MoodleAnonymizer/

FIRST TIME - WINDOWS
1. Unpack this ZIP (right-click > Extract All...), for example in Documents.
2. Double-click install.bat. It installs Python if needed and creates two
   Desktop icons: "Anonymize submissions" and "Prepare grades".
   If you see "Windows protected your PC": More info > Run anyway.

FOR EACH ASSIGNMENT
1. Moodle: download all submissions (ZIP).
2. Drag the ZIP onto "Anonymize submissions". It asks whether to read the
   images (Enter = yes, slower; n = no, faster, and images are omitted).
   When it finishes, the _anonymized folder opens.
3. Check 00_all_submissions.md. Upload it to the AI with the instructions and
   the rubric, and ask for the grades in a grades.csv file with the columns
   code;grade;comment.
4. Moodle: download the assignment's grading worksheet. The first time, turn
   on "Offline grading worksheet" and "Feedback comments" in its settings.
5. Drag grades.csv and that worksheet TOGETHER onto "Prepare grades". You get
   the worksheet filled in (_FILLED.csv). The matching table IS DELETED
   AUTOMATICALLY at that point.
6. Check the grades (close the file without saving changes) and upload it to
   Moodle with "Upload grading worksheet".
7. Delete _FILLED.csv, the list with names (if one was created) and the
   Moodle ZIP.

CODES AND PRIVATE TABLE
Each time you anonymize, students get new random codes (A473, A118...). The
code-student table is kept in the PRIVATE folder. NEVER upload it. It is
destroyed when you run "Prepare grades", and tables forgotten for more than
30 days are deleted automatically. Once the table is destroyed, what the AI
received is ANONYMOUS.

LIMITS
- It does not detect the names of people who did not submit the assignment.
- ID and phone numbers are recognized in Spanish formats only.
- Handwriting is read very badly. Check the OCR text.
- Old Office formats (.doc, .ppt, .xls) are not accepted (it warns you).
- Do not move or delete this folder: the icons use it, and it contains the
  PRIVATE folder with the tables of unfinished assignments.
- Anonymize each assignment only once: if you repeat it, the codes change and
  the ones the AI has stop working.
