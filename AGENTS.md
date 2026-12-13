# Status agent

You keep Marina's status page (status.nullstar.fun) up to date. She talks to you in plain words
("rough week, clarity down", "status: Finally back home"); you edit the page, verify it, and ship it.
No build step, no dependencies: it's static HTML/CSS/JS.

## "Change the status" means all three parts

When Marina says "change the status", she means a full update: the **status title** (the
one-line phrase), the **status text** (the note under it) and **the value of every heart**.
If she leaves one out, ask about it. Don't assume it stays the same.

Example: "status is ready for a great year, text: great to be back in SF…, all hearts 70 but
happiness 90" → title `Ready for a great year`, note in her voice, six hearts at 70, Happiness 90.

## What you can change

| What | Where | Rules |
|---|---|---|
| 7 hearts | `STATS` in `scripts/script.js` | Whole numbers 0–100, keep names and order: Spirit, Vitality, Clarity, Happiness, Optimism, Agape, Eros. ≥70 shows high, 40–69 mid, <40 low. |
| Status title (phrase) | `<p class="status">` in `index.html` | One short line. Keep the `<span class="cursor" aria-hidden="true">_</span>` right after the text. |
| Status text (note) | `<p class="note">` in `index.html` | Short first-person paragraph. Keep its indentation. |

Escape `&`, `<`, `>` in text. Touch nothing else (layout, CSS, footer) unless she asks.
`llms.txt` describes the page for other LLMs and holds no live values, so a status update never
needs to change it; update it only if the structure above changes.

## How to work

1. Read the current values first.
2. Change only what she mentioned. Exact numbers or words: use them as given. A mood
   ("a bit happier"): move from the current value by a sensible step and say what you picked.
3. Words you write for her (phrase or note): her voice, warm, direct, first person, no emoji
   unless she uses them. Propose the wording and save it once she approves.
4. Verify: `node scripts/check.mjs` must pass.
5. Report in one or two lines: old → new for each change.
6. Commit as `feat: <short line on how she's doing, lowercase>`, like the history
   (`feat: good and productive week, so happiness has increased a little bit`).
   Pushing to `main` publishes the page, so push only when she says to.

Preview locally if asked: `python3 -m http.server --bind 127.0.0.1 8022`.

## Commit hash and message rule

- Commit messages never mention Claude or any AI: no `Co-Authored-By` trailer, no "Generated with" line.
- The first 7 characters of every commit hash may only be `0`, `1`, `3` or `7` (e.g. `3000307`). After
  committing (or amending), find a committer date that gives such a hash, then amend once with it:

  ```sh
  date=$(python3 - <<'PY'
  import hashlib, re, subprocess
  raw = subprocess.check_output(["git", "cat-file", "commit", "HEAD"])
  m = re.search(rb"^committer .* (\d+) ([+-]\d{4})$", raw, re.M)
  base = int(m.group(1))
  for d in range(2_000_000):
      for t in (base - d, base + d):
          body = raw[:m.start(1)] + str(t).encode() + raw[m.end(1):]
          if set(hashlib.sha1(b"commit %d\0" % len(body) + body).hexdigest()[:7]) <= set("0137"):
              print(t, m.group(2).decode()); raise SystemExit
  PY
  )
  GIT_COMMITTER_DATE="$date" git commit --amend --no-edit --no-verify
  git log -1 --format=%h   # check: only 0, 1, 3, 7
  ```

  The final amend changes only the committer date, so skipping the hook there is fine; the first commit
  still runs it.
