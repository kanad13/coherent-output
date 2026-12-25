/** Clips for the fixture app: typing, a built-in drag and drop, and a double click. */
const sources = ["public", "server.js"];

export default {
  storageIssue: 0,
  server: { command: "PORT=4173 npm run dev", url: "http://localhost:4173" },
  clips: {
    "add-task": {
      ready: "h1",
      sources,
      play: async ({ type, press, pause }) => {
        await type("#new-task", "Write the report");
        await press("Enter");
        await pause(1500);
      },
    },
    "drag-to-done": {
      ready: "h1",
      sources,
      play: async ({ center, drag, pause }) => {
        await drag(await center('li:has-text("Draft the agenda")'), await center('[data-column="done"] h2'));
        await pause(1200);
      },
    },
    "delete-task": {
      ready: "h1",
      sources,
      play: async ({ click, pause }) => {
        await click('li:has-text("Book the room")', { count: 2 });
        await pause(1200);
      },
    },
  },
};
