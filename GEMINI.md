# Agent context

This file is for Gemini / Antigravity agents. The rules for this repo are in **`CLAUDE.md`**: read it
first and follow it exactly as written. It applies to every agent, not only Claude. Then read
`README.md` (format and teaching approach) and `PLAN.md` (what each course covers).

If you are picking up unfinished work, also read **`HANDOFF.md`**. It lists what is done, what is
half-done, and the decisions still open.

The rules broken most often, in short (`CLAUDE.md` has the full list):

- Work on `gh-pages`. Never edit or commit on `main`. Commit only when the user asks.
- This repo is public. Never copy anything from `../recruit/staff/`. The club robot repos may be
  read to check facts, but never quote them: no code, file names, node names or parameter values.
- Every page is English and Traditional Chinese side by side (Taiwanese usage, full-width
  punctuation, ROS terms in English).
- No ROS on the host. Run every example in the `dit-course` Docker image and put the real output on
  the page.
- Render every page you touch in headless Chrome and look at the screenshot before calling it done.
