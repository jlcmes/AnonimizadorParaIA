# Tutorial: grading a Moodle assignment with the help of AI, without giving it student data

*[Versión en castellano](TUTORIAL.md) · [Versió en valencià](TUTORIAL_va.md)*

This tutorial follows an example from start to finish: a lab by 4 students, graded with the help of an AI that never sees a name. You do not need any technical knowledge.

![The five steps: Moodle, Anonymize submissions, AI, Prepare grades, and Moodle](tutorial/00_flow_en.png)

**The idea in one sentence:** the program removes the names before the AI sees anything, and puts them back on the grades at the end. Names never leave your computer.

> ⚠️ **Version 1.3, beta.** Use it at your own risk, and always check what you upload to the AI. Moodle sites can differ in version and settings, so try it first with a practice assignment.

> 💻 **Cannot install programs?** Use the **web version**: https://jlcmes.github.io/MoodleAnonymizer/ does the same thing inside your browser, with nothing to install and without sending anything over the internet. The steps are the same, but you drop the files on the page instead of on the Desktop icons, and you see the anonymized text on the page itself. Anonymize and prepare the grades on the same computer and in the same browser, and **not in a private or incognito window** (closing it would lose the table). The web page cannot delete the Moodle ZIP: delete it yourself.

---

## The example

- **Assignment:** "Lab 3 Networks", from the course IT101. The maximum grade is 100.
- **Students:** 4 students invented for this example. They submitted two Word documents (one with a screenshot), a PDF and a PowerPoint.
- **What you need:** a computer with Windows 10 or 11, or Linux, and an AI to help you grade (Claude, ChatGPT, Gemini…).

It works exactly the same with more students or other types of file.

---

## Before you start: install it (first time only)

### On Windows

1. Download **`moodle-anonymizer-v1.3-windows.zip`** from the [Releases](../../releases/latest) page.
2. Right-click the ZIP → **Extract All…** → **Extract**. This matters: it does not work if you open the ZIP without extracting it.
3. In the extracted folder, double-click **`install.bat`**.
   - If you see *"Windows protected your PC"*, click **More info** and then **Run anyway**.
4. The window does everything by itself: it installs Python if you do not have it, downloads the components (about 300 MB) and creates the icons. It can take about 10 minutes. **Do not close it** until it says **DONE**; then press any key.

![The installer has finished](tutorial/01_installer_en.png)

You will have two new icons on your Desktop: **Anonymize submissions** and **Prepare grades**.

### On Linux (Ubuntu, Debian and similar)

1. Download **`moodle-anonymizer-v1.3-linux.zip`** from [Releases](../../releases/latest) and unpack it in your home folder, for example in *Documents*.
2. Open the folder, right-click an empty space and choose **Open in Terminal**.
3. Type `bash install.sh` and press Enter. If it asks for a password, it is your user password (nothing is shown while you type it).
4. When it says **DONE**, you will have the same two icons. If the Desktop asks, allow them to run.

> It does not work on school computers that block installing programs. Use your own computer or the web version.
>
> **Do not move or delete the program folder** after installing it: the icons use it, and its `PRIVATE` subfolder holds the table that links codes and names.

---

## Step 1 · Download the submissions from Moodle

1. Open the assignment in Moodle and go to the list of submissions.
2. In the actions menu, choose **Download all submissions**.
3. A ZIP file is saved in your **Downloads** folder. **Do not unpack it.**

In the example, the ZIP is called `IT101-Lab 3 Networks-48213.zip`.

## Step 2 · Anonymize

**Drag the ZIP** and drop it on the **Anonymize submissions** icon:

![Dragging the ZIP onto Anonymize submissions](tutorial/02_desktop_en.png)

First it asks you: **Read the images?** If the submissions have screenshots, photos or scanned PDFs that you need to grade, press **Enter** (yes): they are anonymized too, but it takes longer. If they are text only, or you do not need the images, type **n** and press Enter: it is much faster, and images are not sent to the AI (they are omitted).

A window shows each student with **their code** and how many items were removed. At the end it asks whether to delete the original ZIP: type **y** and press Enter (the submissions are still in Moodle). Then press any key to close the window.

![The anonymizer has finished](tutorial/03_anonymize_en.png)

Each student gets a **random code** (A285, A514…), different for each assignment. Only your computer knows which code belongs to whom.

> **Anonymize each assignment only once.** If you drag the same ZIP again before you finish, the program asks you first: if you accept, new codes are created and the ones the AI already has stop working.

## Step 3 · Take a look before you upload anything

A new folder opens by itself, next to the ZIP:

![Folder with the anonymized submissions](tutorial/04_folder_en.png)

- **`00_all_submissions.md`**: all the submissions together. This is the one you will upload to the AI.
- **`A285.md`, `A514.md`…**: one submission per student, in case you prefer to upload them separately.

This is what happens to the submission by Emily, one of the example students:

![Before and after anonymizing](tutorial/05_before_after_en.png)

- Her name, her email address and her Windows username are gone, **including the one inside the screenshot**.
- The screenshot is not sent: only its text is.
- If a student mentions a classmate who also submitted the assignment (*"I worked with Marcus"*), Marcus is replaced with his code too.

**Open it and look through it** (on Windows: right-click → *Open with* → *Notepad*). Pay special attention to cover pages. The program cannot know:

- the names of people who did not submit the assignment, such as relatives or students from other groups;
- a **nickname** that is not in Moodle: if Moodle says *William* and he signs as *Bill*, "Bill" stays;
- a name on its own in **lower case** (*emily*), or written in a different alphabet from the one in Moodle;
- **student numbers, dates of birth and addresses**.

If you find any of these, delete them by hand and save the file.

## Step 4 · Ask the AI to grade

Open your AI and attach three things:

1. the file **`00_all_submissions.md`**,
2. the assignment **instructions**,
3. your **rubric** or grading criteria.

Then copy and paste this message (change the 100 if your assignment has a different maximum grade):

```
I am attaching the instructions, the rubric and the anonymized submissions
for an assignment. Each submission is identified by a code (A285, A514...).
Grade each submission using the rubric and give me a file called grades.csv
with these three columns, separated by semicolons:
code;grade;comment
- grade: only a number out of 100 (no letters, no %, no "/100").
- comment: two or three friendly sentences for the student,
  with no line breaks and no semicolons.
One row per code, and include every code. At the end, outside the file,
summarize the mistakes that several students made.
```

The AI gives you a **`grades.csv`** file. Download it. In the example, it contains something like this:

```
code;grade;comment
A752;90;Very good: the static IP and the mask are correct...
A514;65;Good work with the IP, but a /24 network has 254 usable addresses...
A544;80;Correct answers. Next time, include a screenshot of the settings...
A285;70;You tested the connection with ping, well done! The subnet mask...
```

Check that there is one row per student. If the AI shows you the table on screen instead of giving you a file, ask for a downloadable file; if it cannot make one, paste the text into Notepad and save it as `grades.csv`.

> **The AI only makes suggestions.** Read its grades and comments critically: the final grade is yours.

## Step 5 · Download the grading worksheet from Moodle

This worksheet lets you upload all the grades at once.

1. **First time only:** in the assignment settings, under **Feedback types**, turn on **Offline grading worksheet** and **Feedback comments**.
2. In the list of submissions, in the actions menu, choose **Download grading worksheet**.

You get a file such as `Grades-IT101-Lab 3 Networks-48213.csv`, with your students' names and empty grades.

## Step 6 · Put the names back

Select **both files at once** (`grades.csv` and the Moodle worksheet: click one, then hold **Ctrl** and click the other) and **drag them onto the Prepare grades icon**:

![Dragging both files onto Prepare grades](tutorial/08_prepare_drag_en.png)

![Prepare grades has finished](tutorial/06_prepare_grades_en.png)

The program does two things:

1. **It fills in the Moodle worksheet** with each student's grade and comment. The result is called `…_FILLED.csv`.
2. **It destroys the table that links codes and names.** From then on, what the AI has is completely anonymous: nobody, not even you, can tell whose submission it was.

## Step 7 · Check the grades and upload them to Moodle

Open the `…_FILLED.csv` file with Excel or LibreOffice and read through it. **Close it without saving**: if you save it, the format can change and Moodle might not accept it.

![The filled-in grading worksheet](tutorial/07_worksheet_en.png)

If you agree with it, go back to Moodle and, in the assignment's actions menu, choose **Upload grading worksheet**. Upload the `…_FILLED.csv` file and confirm. To change a grade, change it directly in Moodle afterwards.

## Step 8 · Clean up

Once the grades are in Moodle, delete these from your **Downloads** folder:

- the `…_FILLED.csv` file (it has names and grades),
- the `grades_with_names_….csv` list, if the program created one,
- the Moodle ZIP, if you did not delete it in step 2.

You can keep or delete the `_anonymized` folder.

---

## Frequently asked questions

**Can I use this under my school's data protection rules?**
It is designed to help: the AI only receives text without personal data, and the matching table is destroyed at the end. But rules differ between countries and schools (GDPR, FERPA…), and this is not legal advice. Ask your school before you use it.

**What if I see a name that slipped through?**
Do not upload it like that. Delete it by hand (or replace it with `[STUDENT]`), save the file, and then upload it.

**Does it read photos and scanned PDFs?**
Yes, printed text and screenshots. It reads handwriting badly: grade those submissions yourself.

**Which files does it accept?**
Word, LibreOffice, PDF, PowerPoint, Excel, LibreOffice Calc, code, images, and ZIP, RAR or 7z files. It does not accept old Office formats (`.doc`, `.ppt`, `.xls`): the program warns you.

**What if I have a lot of students?**
With large groups, the AI may cut its answer short or skip students. Upload the submissions in batches (the `A285.md`, `A514.md`… files) and ask for one `grades.csv` per batch. At the end, drag all the grades files together, along with the Moodle worksheet, onto Prepare grades.

**Can I grade the same assignment with the AI again?**
Yes, but you have to anonymize it again from step 2, because the table no longer exists and the codes will be new.

**Do I need the internet?**
Only to install it (or to open the web version) and to talk to the AI.

---

## Troubleshooting

| What happens | What to do |
| --- | --- |
| *"Windows protected your PC"* | **More info** → **Run anyway**. |
| *"First unpack the ZIP"* | Right-click the ZIP → **Extract All**, and run the installer again. |
| *"Python was not found"* | Run the installer first. |
| Double-clicking an icon shows *"Drag…"* | The icons are not opened with a double click: **drag** the files onto them. |
| *"This ZIP doesn't look like a Moodle download"* | Download it again with **Download all submissions**, without unpacking it. |
| *"Grades above the maximum grade"* | The AI used a different scale (for example, out of 100 when the maximum is 10). Ask for the grades again on the right scale, or fix them in Moodle. |
| *"Grades that are not a number"* | The AI gave letters (B+), percentages or marks such as 17/20. Those students are left without a grade in the worksheet, and the table is not deleted. Ask for the grades again as plain numbers and repeat step 6. |
| *"Check by hand"* | Some files need a look: text read from images, or formats it could not read. Grade those yourself. |
| *"No grades with codes found"* | The AI did not use the format you asked for. Ask again for `grades.csv` with the columns `code;grade;comment`. |
| *"No table in the private folder contains these codes"* | You have already run Prepare grades for this assignment, or you anonymized it again afterwards. Start again from step 2. |
| Moodle does not change some grades when you upload the worksheet | Those grades were changed in Moodle after you downloaded the worksheet. Upload the same file again, ticking the box that allows updating records modified more recently in Moodle. |

---

*Created by José Luis Cebrián Márquez with the help of [Claude](https://claude.ai) (Anthropic). MIT license.*
