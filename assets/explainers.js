// Plays each project's diagram once when it comes into view, with a button to
// pause it or watch it again. Without JavaScript it is a finished picture.
const still = matchMedia("(prefers-reduced-motion: reduce)");
for (const figure of still.matches ? [] : document.querySelectorAll("[data-explainer]")) {
  const button = document.createElement("button");
  const name = figure.closest("li").querySelector("h3").textContent;
  let run = 0;

  const label = (text) => {
    button.textContent = text;
    button.setAttribute("aria-label", `${text}: ${name} animation`);
  };
  const play = async () => {
    const mine = ++run;
    figure.classList.remove("play", "paused");
    figure.getBoundingClientRect(); // lets the animations start over
    figure.classList.add("play");
    label("Pause");
    await Promise.allSettled(figure.getAnimations({ subtree: true }).map((a) => a.finished));
    if (mine === run) label("Play again");
  };

  button.type = "button";
  button.addEventListener("click", () => {
    if (button.textContent === "Play again") return play();
    label(figure.classList.toggle("paused") ? "Resume" : "Pause");
  });
  label("Pause");
  button.hidden = true;
  figure.append(button);

  new IntersectionObserver((entries, watch) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    watch.disconnect();
    button.hidden = false;
    play();
  }, { threshold: .6 }).observe(figure.querySelector("svg"));
}
