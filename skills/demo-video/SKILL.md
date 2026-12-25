---
name: demo-video
description: Records short, labeled MP4 demos of a browser app with a script, uploads them to GitHub, and embeds players in the README so they can be recorded again after changes. Use when a user wants videos that show how their web app or HTML page works in a GitHub README or docs, or wants to refresh such videos. Do not use for video editing, narrated screencasts, desktop, mobile, or command-line apps, or a one-off GIF.
---

# Demo Videos in a README

Record a browser app with a script, check the pictures, and embed each video where GitHub shows a player. The scripts stay in the user's repository, so anyone can record the videos again after a change without this skill.

## Rules

- **Uploads need approval.** An upload cannot be taken back, and in a public repository anyone can watch it. Run `publish.mjs` without `--yes` first. Show the user its output and the videos, and add `--yes` only after they approve this upload. A request made before the user saw the videos, even one that says to publish, is not that approval.
- **Demo data only.** Never record real customer data, personal details, tokens, or a signed-in session. If the app shows any, or you cannot tell, stop and offer made-up seed data. Change the app's data only after the user agrees.
- **Look before you publish.** Open every contact sheet. A recording that passes every command can still show the wrong screen, an error, or nothing.
- **Never edit a video address by hand.** The publisher writes it.
- Video files stay out of Git.

## Prerequisites

| Program    | Version                                                                           |
| ---------- | --------------------------------------------------------------------------------- |
| Node.js    | 18 or newer, with a `package.json` in the repository                              |
| Playwright | One with `page.screencast`; tested with 1.66.1                                    |
| ffmpeg     | A build with the `libx264` encoder; tested with 9.0                               |
| GitHub CLI | `gh issue comment` has `--attach`; tested with 2.103. Signed in with write access |

The GitHub Actions token cannot upload, so publishing runs on a signed-in machine. If a program is missing, say which step cannot run. Ask before installing a program on the machine.

## Workflow

Run every command from the repository root.

1. **Ground.** Read the README, find how the app starts and how it takes a port, and read the data that it shows. Run it once. Pick two to four behaviors where motion matters, such as a drag, a transition, or a flow across screens. A still screenshot covers the rest. Tell the user which clips you plan.
2. **Install the scripts.** Copy `scripts/lib.mjs`, `scripts/record.mjs`, and `scripts/publish.mjs` from this skill's folder into one folder of the repository, such as `scripts/demo-video/`. Follow the repository's naming rules if it has any. Copy `references/clips.example.mjs` to `demo-video.config.mjs` at the root. Run `npm install --save-dev playwright` and `npx playwright install chromium` (a cached Playwright browser or an installed Google Chrome also works). Add `demo-videos-out/` to `.gitignore`.
3. **Define clips.** Replace the example, which shows the shape only. Keep each clip 5 to 10 seconds with one idea. Select elements by ID, role, or test attribute. List in `sources` every file that changes what the clip shows.
4. **Record.** Run `node <folder>/record.mjs` from the repository root. It starts the server or opens the file itself. It blocks requests to other hosts and reports them.
5. **Check the pictures.** A contact sheet is a grid of frames from one video. Open every `demo-videos-out/<clip>-sheet-*.png`. Confirm that each step shows, the app fills the frame, the pointer and labels hide nothing important, and no private data appears. Fix the clip and record again until this holds.
6. **Add the blocks.** In the README, write one short lead line per video that says what to watch, then:

   ```markdown
   <!-- video:add-task -->

   <!-- /video:add-task -->
   ```

   In the same step, add this note to the repository's instructions, or to the README when there are none, with the real folder. It lets anyone record again without this skill:

   ```markdown
   ## Demo videos

   After a visible change:

   1. Run `node scripts/demo-video/record.mjs`.
   2. Open every `demo-videos-out/*-sheet-*.png`.
   3. Run `node scripts/demo-video/publish.mjs`. It previews and uploads nothing.
   4. After the owner approves the upload, run `node scripts/demo-video/publish.mjs --yes`.

   Never edit a video address by hand.
   ```

7. **Preview and ask.** Run `node <folder>/publish.mjs`. It uploads nothing. Show the user its output and the videos, and ask one question that covers the upload and, the first time, the storage issue. When the user cannot answer, stop and report what waits for approval.
8. **Publish.** After approval, create the storage issue if `storageIssue` is not set:

   ```bash
   gh issue create --title "Storage for documentation videos (not a task)" --body "Comments on this issue hold video attachments. Do not delete them."
   gh issue close <number> --reason "not planned"
   gh issue lock <number>
   ```

   Put the number in `storageIssue`; write access still allows comments on a locked issue. Then run `node <folder>/publish.mjs --yes`. If it stops after the upload, use the `--from` command that it printed.

9. **Verify and hand over.** Run `node <folder>/publish.mjs --check`. After the user pushes, open the README on GitHub and confirm that each player plays. Say which browsers you did not try.

Committing is optional work for commit-scribe: hand it the changed files and the user's Git words. Without it, list the changed files and leave committing to the user.

Write lead lines and notes in plain English: one idea per active, present-tense sentence, concrete verbs, no filler, and American spelling.

## Script reference

| Command                       | Effect                                                                                                               |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `record.mjs [clip...]`        | Runs `build`, starts `server`, records, then stops the server. Exits 1 on failure.                                   |
| `publish.mjs [clip...]`       | Preview. Writes nothing.                                                                                             |
| `publish.mjs [clip...] --yes` | Uploads, then writes the documents and `demo-videos.json`.                                                           |
| `publish.mjs --force --yes`   | Uploads again, even when a video is current.                                                                         |
| `publish.mjs --from <URL>`    | Finishes an earlier upload from this machine, with no new upload.                                                    |
| `publish.mjs --check`         | Exits 1 when a shown video is old or not yet published. Needs no browser or GitHub CLI. CI can treat 1 as a warning. |

- Both scripts accept `--config <file>`.
- The config also accepts `documents` (default `["README.md"]`), `window` (default 1280 by 720), `outDir` (`demo-videos-out`), `manifest` (`demo-videos.json`), and `repository` (`owner/name`, when `gh` would pick the wrong one).
- `record.mjs` replaces the earlier video, sheets, and `<clip>.json` stamp of each clip that it records. It deletes its temporary `.webm` file.
- `publish.mjs` keeps `comment.md` and `uploads.json` in `demo-videos-out/`.
- `record.mjs` waits 60 seconds for the server. The build, ffmpeg, and `gh` have no time limit.

| Message                         | Meaning and next step                                                          |
| ------------------------------- | ------------------------------------------------------------------------------ |
| Something already answers       | Another process uses the port. Choose another port.                            |
| Corner is padding grey          | The app does not fill the frame. Do not publish; check the browser and window. |
| The page threw                  | Fix the app error, then record again.                                          |
| Record it first, or is older    | Record again.                                                                  |
| Larger than 10 MB               | Shorten the clip.                                                              |
| Uploaded already, or No address | Run the `--from` command. If GitHub shows no address, use `--force --yes`.     |
| The upload failed               | Read the issue before trying again.                                            |

## Edge cases

| Situation                               | Action                                                                                    |
| --------------------------------------- | ----------------------------------------------------------------------------------------- |
| Videos are already current              | Say so, and upload nothing.                                                               |
| The request does not say which features | Propose the clips in step 1 and continue unless the user objects.                         |
| The storage issue is missing            | Tell the user. Create a new one only after approval.                                      |
| The app needs a login or real data      | Ask for a demo mode or seed data. Do not record a real account.                           |
| Something already uses the server port  | Choose a free port in `server`. Do not stop a process that you did not start.             |
| The page needs another host             | Add it to `allowHosts` only if its content is safe to publish.                            |
| Private repository                      | Players work only for people with access. Say so.                                         |
| Documents outside GitHub                | The player appears only on GitHub. Keep a screenshot for other places.                    |
| `--check` in CI                         | Report old videos as a warning. A contributor without upload rights cannot fix a failure. |

## Done

- Each video plays on GitHub, or the report names the unverified step.
- Every contact sheet passes visual inspection.
- `--check` passes.
- The report lists what was uploaded and where.
