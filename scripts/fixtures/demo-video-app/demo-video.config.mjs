/** Clips for the fixture app: typing, a built-in drag and drop, and a double click. */
const sources = ["public", "server.js"];
const clip = (title, outcome, steps) => ({ title, outcome, ready: "h1", sources, steps });

export default {
  storageIssue: 0,
  server: { command: "PORT=4173 npm run dev", url: "http://localhost:4173" },
  clips: {
    "add-task": clip("Add a task", "Your new task appears under To do", [
      { do: "type", target: "#new-task", value: "Write the report", say: "Type the task in the New task box" },
      {
        do: "key",
        value: "Enter",
        keys: ["Enter"],
        say: "Press Enter",
        result: { target: '[data-column="todo"] li:last-child', say: "The task is now under To do" },
      },
    ]),
    "drag-to-done": clip("Finish a task", "A finished task moves to Done", [
      {
        do: "drag",
        target: 'li:has-text("Draft the agenda")',
        to: '[data-column="done"]',
        say: "Drag “Draft the agenda” into Done",
        result: { target: '[data-column="done"] li', say: "The task is now under Done" },
      },
    ]),
    "delete-task": clip("Delete a task", "The card leaves the board", [
      {
        do: "click",
        count: 2,
        target: 'li:has-text("Book the room")',
        say: "Double-click “Book the room” to delete it",
      },
    ]),
  },
};
