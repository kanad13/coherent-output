/**
 * Videos to record. Copy this file to the repository root as demo-video.config.mjs.
 * It holds data only: what to film and what to tell the viewer. The recorder owns
 * the look, the pointer, the timing, and the file size. Paths are relative to the
 * repository root.
 */
export default {
  // Number of the closed, locked issue that holds the uploads.
  storageIssue: 0,
  // Documents that may hold <!-- video:name --> blocks.
  documents: ["README.md"],
  // Optional: where recordings go (ignored by Git) and where published addresses are kept.
  // outDir: "demo-videos-out",
  // manifest: "demo-videos.json",

  // Use exactly one of "server" or "file". Use the command and port that the app really uses:
  // some read an environment variable ("PORT=4173 npm run dev"), others a flag
  // ("npm run dev -- --port 4173 --strictPort").
  server: { command: "npm run dev", url: "http://localhost:5173" },
  // file: "dist/index.html",

  // Optional: a command that runs before recording.
  // build: "npm run build",
  // Optional: hosts other than the app that a video needs, such as a font server.
  // allowHosts: ["fonts.gstatic.com"],

  clips: {
    "add-task": {
      title: "Add a task",
      outcome: "Your new task appears in the list",
      // Replace with this repository's files and folders that change what the video shows.
      sources: ["src", "index.html", "package.json"],
      path: "/",
      // Wait for this element before recording starts.
      ready: "h1",
      steps: [
        { do: "type", target: "#new-task", value: "Write the report", say: "Type the task in the box at the top" },
        {
          do: "click",
          target: "#add",
          say: "Click “Add”",
          result: { target: "#tasks li:last-child", say: "The task is now on your list" },
        },
      ],
    },
  },
};
