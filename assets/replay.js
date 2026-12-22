// Adds a slider to the docflow-rs event table: drag it to replay the log.
// Without JavaScript the full table is still there to read.
for (const box of document.querySelectorAll("[data-replay]")) {
  const rows = [...box.querySelectorAll("tbody tr")];
  const controls = document.createElement("div");
  const slider = document.createElement("input");
  const label = document.createElement("label");
  const status = document.createElement("output");
  controls.className = "replay-controls";
  Object.assign(slider, { type: "range", min: 1, max: rows.length, value: rows.length });
  label.append("Drag to replay the log", slider);

  const show = () => {
    const last = Number(slider.value);
    rows.forEach((row, i) => row.classList.toggle("ahead", i >= last));
    status.textContent = rows[last - 1].cells[2].textContent;
    slider.setAttribute("aria-valuetext", `Event ${last}: ${status.textContent}`);
  };
  slider.addEventListener("input", show);
  controls.append(label, status);
  box.prepend(controls);
  show();
}
