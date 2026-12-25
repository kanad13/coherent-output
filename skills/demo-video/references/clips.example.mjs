/**
 * Clips to record. Copy this file to the repository root as demo-video.config.mjs.
 * Every path is relative to the repository root.
 */
export default {
  // Number of the closed, locked issue that holds the uploads.
  storageIssue: 0,
  // Documents that may hold <!-- video:name --> blocks.
  documents: ["README.md"],

  // Use exactly one of "server" or "file". Use the command and port that the app really uses:
  // some read an environment variable ("PORT=4173 npm run dev"), others a flag
  // ("npm run dev -- --port 4173 --strictPort").
  server: { command: "npm run dev", url: "http://localhost:5173" },
  // file: "dist/index.html",

  // Optional: a command that rebuilds the app before recording.
  // build: "npm run build",
  // Optional: hosts other than the app that a clip needs, such as a font server.
  // allowHosts: ["fonts.gstatic.com"],

  clips: {
    "add-task": {
      path: "/",
      // Wait for this element before recording starts.
      ready: "h1",
      // Replace with this repository's files and folders that change what the clip shows.
      // A change marks the video old.
      sources: ["src", "index.html", "package.json"],
      // Helpers: page, pause(ms), glide(x, y), center(selector), click(selector, { button, count }),
      // drag([x, y], [x, y], { button }), type(selector, text), press(key).
      // Keep the steps inside this function, or list the file that holds them in "sources".
      play: async ({ type, press, pause }) => {
        await type("#new-task", "Write the report");
        await press("Enter");
        await pause(1500);
      },
    },
  },
};
