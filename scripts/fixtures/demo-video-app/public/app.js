// Cards can be dragged between columns. Double-click a card to delete it.
const list = (column) => document.querySelector(`[data-column="${column}"] ul`);
let dragged = null;

function card(text) {
  const item = document.createElement("li");
  item.textContent = text;
  item.draggable = true;
  item.addEventListener("dragstart", () => (dragged = item));
  item.addEventListener("dblclick", () => item.remove());
  return item;
}

for (const section of document.querySelectorAll("section")) {
  section.addEventListener("dragover", (event) => event.preventDefault());
  section.addEventListener("drop", () => section.querySelector("ul").append(dragged));
}

document.querySelector("#add").addEventListener("submit", (event) => {
  event.preventDefault();
  const input = document.querySelector("#new-task");
  if (input.value.trim()) list("todo").append(card(input.value.trim()));
  input.value = "";
});

list("todo").append(card("Draft the agenda"), card("Book the room"));
