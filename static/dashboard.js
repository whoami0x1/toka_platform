// ToKa Fitness dashboard – renders the data from the home route and keeps it live.
(() => {
  const root = document.querySelector(".dashboard");
  if (!root) return;

  const $ = (sel) => root.querySelector(sel);
  const POLL_MS = 15000;
  const HOME_URL = location.pathname; // the home route

  function render(d) {
    // Calories
    const pct = d.goal ? Math.min(100, (d.consumed / d.goal) * 100) : 0;
    $(".calories").style.width = pct + "%";

    const bar = $(".calorie-bar");
    bar.setAttribute("aria-valuemin", 0);
    bar.setAttribute("aria-valuemax", d.goal);
    bar.setAttribute("aria-valuenow", d.consumed);

    // Macros: each segment is its share of the average meal
    const total = Object.values(d.macros).reduce((a, b) => a + b, 0);
    root.querySelectorAll("[data-macro]").forEach((el) => {
      el.style.width = total ? (d.macros[el.dataset.macro] / total) * 100 + "%" : "0%";
    });

    // Week strip
    root.querySelectorAll("[data-day]").forEach((el) => {
      el.classList.toggle("today", Number(el.dataset.day) === d.today);
    });

    // Today's workouts (built with textContent so names are never treated as HTML)
    const list = $(".workouts");
    list.replaceChildren();
    if (!d.workouts.length) list.textContent = "No workouts scheduled today.";

    d.workouts.forEach((w) => {
      const li = document.createElement("li");

      const label = document.createElement("span");
      label.textContent = `${w.name} - ${w.time}`; // CUSTOMIZE: add any extra workout fields here

      const box = document.createElement("input");
      box.type = "checkbox";
      box.checked = w.done;
      box.dataset.id = w.id;
      box.setAttribute("aria-label", `Mark ${w.name} complete`);

      li.append(label, box);
      list.append(li);
    });
  }

  async function refresh() {
    try {
      const res = await fetch(`${HOME_URL}?dashboard=json`, {
        headers: { Accept: "application/json" },
      });
      if (res.ok) render(await res.json());
    } catch (err) {
      console.error("Dashboard refresh failed", err);
    }
  }

  // Tick / untick a workout, then refresh
  root.addEventListener("change", async (e) => {
    if (e.target.type !== "checkbox") return;

    const body = new FormData();
    body.append("workout_id", e.target.dataset.id);
    body.append("done", e.target.checked);
    // CUSTOMIZE: if you use CSRF protection, add its token header/field here

    await fetch(HOME_URL, { method: "POST", body });
    refresh();
  });

  render(JSON.parse(root.dataset.dashboard)); // first paint from server data
  setInterval(refresh, POLL_MS);
})();