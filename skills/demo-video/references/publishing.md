# Publishing Videos to GitHub

GitHub shows a video player in Markdown only for an attachment address. `publish.mjs` uploads the videos to one issue, writes each address into its `<!-- video:name -->` block, and records it in `demo-videos.json`. Video files stay out of Git.

An upload cannot be taken back, and in a public repository anyone can watch it.

## Requirements

GitHub CLI whose `gh issue comment` has `--attach` (tested with 2.103), signed in with write access. The GitHub Actions token cannot upload, so publishing runs on a signed-in machine.

## Steps

1. Run `node <folder>/publish.mjs`. It uploads nothing and prints what would be uploaded and who could watch it.
2. Show the user that output and the videos. Add `--yes` only after they approve this upload. A request made before they saw the videos, even one that says to publish, is not that approval. When the user cannot answer, stop and report what waits for approval.
3. If `storageIssue` in `demo-video.config.mjs` is `0`, create the issue after approval, put its number there, and do not reuse an issue that people discuss in:

   ```bash
   gh issue create --title "Storage for documentation videos (not a task)" --body "Comments on this issue hold video attachments. Do not delete them."
   gh issue close <number> --reason "not planned"
   gh issue lock <number>
   ```

4. Run `node <folder>/publish.mjs --yes`.
5. Run `node <folder>/publish.mjs --check`. After the user pushes, open the document on GitHub and confirm that each player plays.

## Commands and messages

| Command                       | Effect                                                             |
| ----------------------------- | ------------------------------------------------------------------ |
| `publish.mjs [clip...]`       | Preview. Writes nothing.                                           |
| `publish.mjs [clip...] --yes` | Uploads, then writes the documents and `demo-videos.json`.         |
| `publish.mjs --force --yes`   | Uploads again, even when a video is current.                       |
| `publish.mjs --from <URL>`    | Finishes an earlier upload from this machine, with no new upload.  |
| `publish.mjs --check`         | Exits 1 when a shown video is old. Needs no browser or GitHub CLI. |

| Message                         | Next step                                                                  |
| ------------------------------- | -------------------------------------------------------------------------- |
| Record it first, or is older    | Record again, and fix any failed check.                                    |
| Uploaded already, or No address | Run the `--from` command. If GitHub shows no address, add `--force --yes`. |
| The upload failed               | Read the issue before trying again.                                        |

In CI, treat a failing `--check` as a warning: a contributor without upload rights cannot fix it. In a private repository, players work only for people with access.
