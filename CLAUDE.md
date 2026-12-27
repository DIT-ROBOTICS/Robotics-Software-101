# Agent context

Course materials for the DIT robotics club. Read `README.md` (format and teaching approach) and
`PLAN.md` (what each course covers) first.

- **Two branches** (see "Publishing" in README.md): work on `gh-pages` (site, notes, code; Pages
  serves it). `main` is the clean code members clone, built only by `tools/publish-code.sh`;
  never edit or commit on `main` directly.
- This repo is meant to be **public**. Never copy anything from `../recruit/staff/` (exam answer
  keys, hidden scenarios, seeded bugs) into it, and do not describe the exam beyond what
  `../recruit/candidate/EXAM_SPEC.md` already says publicly.
- Every worksheet and walkthrough is in **English and Traditional Chinese**, side by side in the
  same file (`lang="en"` / `lang="zh-Hant"`, `T()` in scripts), with a switch button. English is
  the main text. Write the Chinese like the basic ROS 2 tutorial (`../ros2-basics/`, its own repo) does: Taiwanese usage, full-width
  punctuation, ROS terms in English. See "Languages" in README.md.
- **No times on any page.** The timetable goes in the course's `SESSION.md`, for the presenter.
- The model is the NTHU OS26 worksheets (os26.sys-nthu.tw), adapted to a club: one two-hour live
  session per course (19:00–21:00), a core of about 1 h 45, and "Go deeper" material for later.
  The existing SESSION.md timetables run about twice too long (OS-1: planned 3 h 25, ran 1 h 45).
  See README.md.
- In a walkthrough, mark each section's kind (`before`, `bug`, `fix`, `recap`) so the move from the
  bug to the fix is impossible to miss. The first section is "before the bug shows up", never
  "it works": the bug is already in the code.
- The OS course is the model for **how we teach, not how the pages look**. The look is our own
  (navy ink, one violet signal colour on lilac paper, a left rail; see "The look" in README.md). Do not drift back
  towards the OS site's look: no cream paper, yellow marker or thick black rules. Keep it calm:
  dark fills only for the rail, the walkthrough header and terminals.
- No guess cards ("Your guess") or other quiz widgets in walkthroughs; the user finds them
  distracting. Questions go in the worksheet or are asked by the presenter.
- Follow `_template/`. Shared look and behaviour live in `assets/`; do not copy CSS or JS into
  individual pages (page-specific panel styles in a walkthrough's `<style>` are fine).
- No ROS on the host. Run every example in the shared `dit-course` image (`docker/Dockerfile`,
  one image for all courses) and show the output before
  claiming it works. Put real output in the worksheet.
- Render every page in headless Chrome and look at the screenshot before calling it done.
