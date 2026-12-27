---
name: demo-video
description: Records captioned guided-tour videos of a browser app, proposes which workflows and single features to film, and embeds the chosen videos in a README or docs. Use when a user wants videos that show how their web app or HTML page works, or wants to refresh such videos. Do not use for video editing, narrated screencasts, desktop, mobile, or command-line apps, or a one-off GIF.
---

# Guided Tour Videos

Show a stranger how to use a browser app, one task per video. You choose what to film and write one sentence per step. The bundled recorder owns the look, the pointer, the timing, and the file size, so do not write recording code or restyle the output.

## What a finished video looks like

1. **Title card:** the task, what the viewer can do afterwards, and the numbered steps.
2. **Each step:** the app dims, a ring marks one control, and a caption says "Step 2 of 3" and what to do. The pointer then moves there and does it.
3. **Result:** the ring marks what changed, and a caption names it.
4. **End card:** the task and its steps again.

Videos are silent MP4 files in the app's own light or dark theme: about 15 seconds for one step, up to a minute for a long tour. Each comes with a `.jpg` poster of its title card for websites.

## Rules

- **Demo data only.** Never record real customer data, personal details, tokens, or a signed-in session. If the app shows any, or you cannot tell, stop and offer made-up seed data.
- **The user picks the videos.** Propose the menu below and record what they choose. If they already named the videos, or told you to choose, record without asking.
- **Uploads need approval.** An upload cannot be taken back. Read [references/publishing.md](references/publishing.md) before you upload anything.
- **Look before you report.** Open every contact sheet. A recording that passes its checks can still show the wrong screen.

## Prerequisites

Node.js 18 or newer with a `package.json`, Playwright with `page.screencast` (tested with 1.66.1) and its Chromium or an installed Google Chrome, and ffmpeg with `libx264`. If a program is missing, say which step cannot run, and ask before you install it on the machine.

## Workflow

Run every command from the repository root.

1. **Audit the app.** Read the README and the interface code, then open the app. List everything a user can do: buttons, menus, keyboard shortcuts, drag and drop, pages, and toggles. Leave out controls that do nothing.
2. **Propose the menu.** Offer two lists, then ask which to record:

   | List            | Each entry is                                        | Example                                     |
   | --------------- | ---------------------------------------------------- | ------------------------------------------- |
   | **Tours**       | 2 to 5 steps that together finish one real task      | "Create a task and move it to Review"       |
   | **Short clips** | 1 step for one feature that needs no story around it | "Undo a delete", "Switch to the dark theme" |

   For each entry give a name, what the viewer learns, and its steps in a few words. Cover every item from step 1 in some entry, or say why you left it out. A guided tour may run longer than five steps when the user asks for one long walkthrough.

3. **Install the scripts.** Copy the four files in this skill's `scripts/` folder into one folder of the repository, such as `scripts/demo-video/`. Keep their names, because they import each other; if a naming check rejects them, exempt that folder. Copy [references/clips.example.mjs](references/clips.example.mjs) to `demo-video.config.mjs` at the root. If Playwright is not installed in the repository, run `npm install --save-dev playwright` and `npx playwright install chromium`. Add `demo-videos-out/` to `.gitignore`.
4. **Write the clips.** One entry per chosen video, with `title`, `outcome`, `sources`, and `steps`. See the step reference below.
5. **Record.** Run `node <folder>/record.mjs [clip...]`. It starts the server or opens the file itself and blocks requests to other hosts. A clip that fails a check is listed with the reason and cannot be published; the other clips still record. Fix the step and record that clip again. A video takes 30 to 60 seconds to record, so run several in the background or with a long time limit.
6. **Check the pictures.** Open every `demo-videos-out/<clip>-sheet-*.png`. It shows the title card, each step's caption and outcome, and the end card. Confirm that the ring is on the right control (for `at`, that the point is where the caption says), the caption matches what happens and hides nothing the viewer needs, no tooltip or banner is left over, and the result is visible. When you can start a fresh agent, give it only the sheets and ask it to retell the steps; rewrite any caption that it gets wrong.
7. **Embed.** In each document listed in `documents`, add one lead line that says what the video shows, then:

   ```markdown
   <!-- video:add-task -->

   <!-- /video:add-task -->
   ```

   The block stays empty, and shows nothing, until the video is published.

8. **Leave the repository able to record again** without this skill. Add only this note to its instructions, or to the README when there are none, with the real script and output folders:

   ```markdown
   ## Demo videos

   After a visible change:

   1. Run `node scripts/demo-video/record.mjs`.
   2. Open every `demo-videos-out/*-sheet-*.png`.
   3. Run `node scripts/demo-video/publish.mjs`. It previews and uploads nothing.
   4. After the owner approves the upload, run `node scripts/demo-video/publish.mjs --yes`.

   What each video shows is in `demo-video.config.mjs`. Never edit a video address by hand.
   ```

9. **Publish** only when the user wants it, following [references/publishing.md](references/publishing.md).

Committing is optional work for commit-scribe: hand it the changed files and the user's Git words. Without it, list the changed files and leave committing to the user.

## Step reference

Every step has `do` and, except `open`, `wait`, and `move`, `say`: one instruction of at most 14 words that names the control as the screen labels it.

| `do`     | Also needs                         | Performs                                                           |
| -------- | ---------------------------------- | ------------------------------------------------------------------ |
| `click`  | `target`; `button`, `count`        | Click. `button: "right"` and `count: 2` work.                      |
| `type`   | `target`, `value`                  | Click the field and type.                                          |
| `select` | `target`, `value`                  | Choose an option of a `<select>`.                                  |
| `drag`   | `target`, and `to` or `by: [x,y]`  | Drag an element onto another, or by an offset.                     |
| `box`    | `target` (one or a list); `button` | Drag a rectangle around the targets, to zoom or select.            |
| `key`    | `value`; `keys`, `times`, `target` | Press a key such as `"Meta+k"`; `keys: ["⌘", "K"]` draws the caps. |
| `hover`  | `target`                           | Rest the pointer on it.                                            |
| `note`   | `say`; `label`                     | A full-screen card, such as the request a user types to an agent.  |
| `open`   | `value`                            | Load another page, resolved against the clip's start address.      |
| `move`   | `target` or `at`                   | Move the pointer away, to close a tooltip. No caption.             |
| `wait`   | `value` in milliseconds            | Let an animation finish.                                           |

- `target`, `to`, and `result.target` are Playwright selectors. Prefer an ID, a test attribute, or a role.
- `result: { target, say }` shows what changed. Give it to the last step, and to any step whose effect is easy to miss.
- `at: [x, y]` replaces `target` for `click`, `hover`, and `move` on an empty canvas.
- `settle` sets the milliseconds to wait after the action, for a slow transition.
- Clip options: `path`, `ready` (wait for this selector first), `colorScheme: "dark"`.
- List in `sources` the files or folders that change what the video shows. A folder includes its documentation files, so list subfolders when those change often.
- The title card lists the actions, not `note` cards, so write `title` and `outcome` to cover a note.
- To show a before and after state, let `build` produce the second page, then `open` it.

## Edge cases

| Situation                          | Action                                                                         |
| ---------------------------------- | ------------------------------------------------------------------------------ |
| The app needs a login or real data | Ask for a demo mode or seed data. Do not record a real account.                |
| A feature needs a prepared state   | Reach it with earlier steps, or point `file` or `path` at seeded data.         |
| Something already uses the port    | Choose a free port in `server`. Do not stop a process that you did not start.  |
| The page needs another host        | Add it to `allowHosts` only if its content is safe to publish.                 |
| "Corner is padding grey"           | The app does not fill the frame. Do not publish; check the window and browser. |
| "The page threw"                   | Fix the app error, then record again.                                          |

## Done

- Every chosen video is recorded without failed checks, and every contact sheet was read.
- Each document that shows a video has its block.
- The report lists the menu, the videos recorded, what was uploaded, and what was not verified.
