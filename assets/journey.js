// Turns the About page's route into a journey: choose a stop, step through
// them, or press play. Point at a stop to peek at its picture.
for (const root of document.querySelectorAll("[data-journey]")) {
  const panels = [...root.querySelectorAll(".panel")];
  const last = panels.length - 1;
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const map = root.querySelector(".journey-map");
  let here = 0;
  let timer = 0;
  let frame = 0;

  // The wide and narrow maps are drawn separately; keep both in step.
  const maps = [...map.querySelectorAll("svg.route")].map((svg) => {
    const band = svg.querySelector(".band");
    const total = band.getTotalLength();
    const stops = [...svg.querySelectorAll(".stop")];
    const at = stops.map((stop) => {
      const dot = stop.querySelector(".dot");
      const [x, y] = [Number(dot.getAttribute("cx")), Number(dot.getAttribute("cy"))];
      let best = 0;
      let nearest = Infinity;
      for (let d = 0; d <= total; d += 1) {
        const p = band.getPointAtLength(d);
        const gap = Math.hypot(p.x - x, p.y - y);
        if (gap < nearest) [nearest, best] = [gap, d];
      }
      return best;
    });
    return { band, total, stops, at, now: 0, traveller: svg.querySelector(".traveller") };
  });

  const place = (m, distance) => {
    const p = m.band.getPointAtLength(distance);
    m.now = distance;
    m.traveller.setAttribute("transform", `translate(${p.x} ${p.y})`);
    m.band.style.strokeDasharray = `${distance} ${m.total + 1}`;
  };

  const travel = (to, by) => {
    cancelAnimationFrame(frame);
    const from = maps.map((m) => m.now);
    const start = performance.now();
    const time = still.matches ? 0 : 1100;
    maps.forEach((m) => { m.traveller.dataset.by = by; });
    const step = (now) => {
      const t = time ? Math.min(1, Math.max(0, now - start) / time) : 1;
      const ease = t < .5 ? 2 * t * t : 1 - (2 - 2 * t) ** 2 / 2;
      maps.forEach((m, i) => place(m, from[i] + (m.at[to] - from[i]) * ease));
      if (t < 1) frame = requestAnimationFrame(step);
      else maps.forEach((m) => { delete m.traveller.dataset.by; });
    };
    step(start);
  };

  const button = (text, className, label) => {
    const b = document.createElement("button");
    Object.assign(b, { type: "button", className, textContent: text });
    if (label) b.setAttribute("aria-label", label);
    return b;
  };
  const back = button("←", "step", "Previous stop");
  const play = button("Play the journey", "button");
  const next = button("→", "step", "Next stop");
  const count = document.createElement("p");
  const controls = document.createElement("div");
  controls.className = "journey-controls";
  count.setAttribute("aria-live", "polite");
  controls.append(back, play, next, count);
  root.append(controls);

  const go = (to) => {
    const changed = to !== here;
    if (changed) travel(to, panels[Math.max(to, here)].dataset.by);
    here = to;
    panels.forEach((panel, i) => {
      panel.classList.toggle("current", i === to);
      if (changed) panel.classList.toggle("play", i === to);
    });
    maps.forEach((m) => m.stops.forEach((stop, i) => {
      stop.classList.toggle("ahead", i > to);
      if (i === to) stop.setAttribute("aria-current", "step");
      else stop.removeAttribute("aria-current");
    }));
    back.disabled = to === 0;
    next.disabled = to === last;
    const title = panels[to].querySelector("h3").textContent;
    count.textContent = `Stop ${to + 1} of ${last + 1}: ${title}`;
  };

  const pause = () => {
    clearInterval(timer);
    timer = 0;
    play.textContent = here === last ? "Play it again" : "Play the journey";
  };
  play.addEventListener("click", () => {
    if (timer) return pause();
    go(here === last ? 0 : here + 1);
    play.textContent = "Pause";
    timer = setInterval(() => {
      go(here + 1);
      if (here === last) pause();
    }, 5600);
  });
  back.addEventListener("click", () => { go(here - 1); pause(); });
  next.addEventListener("click", () => { go(here + 1); pause(); });

  // A small picture that follows the pointer or keyboard from stop to stop.
  const peek = document.createElement("div");
  peek.className = "peek play";
  peek.hidden = true;
  peek.setAttribute("aria-hidden", "true");
  map.append(peek);
  const hide = () => { peek.hidden = true; };
  const show = (stop, i) => {
    const words = document.createElement("p");
    const when = document.createElement("span");
    when.textContent = panels[i].querySelector(".meta").textContent;
    words.append(panels[i].querySelector("h3").textContent, when);
    peek.replaceChildren(panels[i].querySelector(".scene").cloneNode(true), words);
    peek.hidden = false;
    const dot = stop.querySelector("circle").getBoundingClientRect();
    const box = map.getBoundingClientRect();
    const left = dot.left + dot.width / 2 - box.left - peek.offsetWidth / 2;
    peek.style.left = `${Math.max(0, Math.min(left, box.width - peek.offsetWidth))}px`;
    peek.style.top = `${dot.top - box.top - peek.offsetHeight - 10}px`;
  };

  maps.forEach((m) => m.stops.forEach((stop, i) => {
    stop.addEventListener("click", (event) => {
      event.preventDefault();
      hide();
      go(i);
      pause();
    });
    stop.addEventListener("pointerenter", (event) => { if (event.pointerType === "mouse") show(stop, i); });
    stop.addEventListener("pointerleave", hide);
    stop.addEventListener("focus", () => { if (stop.matches(":focus-visible")) show(stop, i); });
    stop.addEventListener("blur", hide);
    stop.addEventListener("keydown", (event) => {
      const move = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[event.key];
      if (event.key === "Escape") hide();
      if (!move) return;
      event.preventDefault();
      m.stops[Math.max(0, Math.min(last, i + move))].focus();
    });
  }));

  const linked = panels.findIndex((panel) => `#${panel.id}` === location.hash);
  root.classList.add("live");
  maps.forEach((m) => place(m, 0));
  go(Math.max(0, linked));
  // Hold the first scene until someone can see it.
  new IntersectionObserver((entries, watch) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    panels[here].classList.add("play");
    watch.disconnect();
  }, { threshold: .4 }).observe(root.querySelector(".panels"));
}
