// ToKa Fitness – accessibility panel: open/close, text size, high contrast (remembered across pages).

(() => {

    const $ = (id) => document.getElementById(id);

    const toggle = $("a11y-toggle"), panel = $("a11y-panel");
    const smaller = $("a11y-smaller"), larger = $("a11y-larger"), contrast = $("a11y-contrast");
    if (!toggle || !panel) return;

    const SCALES = [0.85, 1, 1.15, 1.3, 1.5]; // text size steps; index 1 = default
    const KEY = "toka-a11y";

    let state = { size: 1, contrast: false };
    try { state = { ...state, ...JSON.parse(localStorage.getItem(KEY)) }; } catch {}
    state.size = Math.min(Math.max(Number(state.size) || 0, 0), SCALES.length - 1);

    function apply() {
        document.documentElement.style.setProperty("--text-scale", SCALES[state.size]);
        document.documentElement.classList.toggle("high-contrast", !!state.contrast);
        smaller.disabled = state.size === 0;
        larger.disabled = state.size === SCALES.length - 1;
        contrast.setAttribute("aria-pressed", !!state.contrast);
        try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {}
    }

    function setOpen(open) {
        panel.hidden = !open;
        toggle.setAttribute("aria-expanded", open);
    }

    toggle.addEventListener("click", () => setOpen(panel.hidden));
    smaller.addEventListener("click", () => { state.size--; apply(); });
    larger.addEventListener("click", () => { state.size++; apply(); });
    contrast.addEventListener("click", () => { state.contrast = !state.contrast; apply(); });

    // Close on outside click or Escape
    document.addEventListener("click", (e) => { if (!panel.hidden && !e.target.closest(".a11y")) setOpen(false); });
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !panel.hidden) {
            setOpen(false);
            toggle.focus();
        }
    });

    apply();

})();