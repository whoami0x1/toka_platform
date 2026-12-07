// ToKa Fitness – navbar search: opens from the icon, shows live results from the page index in layouts.html.

(() => {

    const root = document.querySelector(".site-search");
    if (!root) return;

    const toggle = root.querySelector(".site-search-toggle");
    const panel = root.querySelector(".site-search-panel");
    const form = root.querySelector("form");
    const input = root.querySelector("input");
    const list = root.querySelector(".site-search-results");

    let index = [];
    try { index = JSON.parse(document.getElementById("site-search-index").textContent); }
    catch (err) { console.error("Search index missing or invalid", err); }

    const norm = (s) => s.toLowerCase().trim();

    // Every typed word must appear in the title or keywords; title-starts-with matches come first.
    function find(query) {
        const terms = norm(query).split(/\s+/).filter(Boolean);
        if (!terms.length) return [];
        return index
            .map((item) => {
                const title = norm(item.title);
                const text = `${title} ${norm(item.keywords || "")}`;
                if (!terms.every((t) => text.includes(t))) return null;
                return { item, rank: terms.some((t) => title.startsWith(t)) ? 0 : 1 };
            })
            .filter(Boolean)
            .sort((a, b) => a.rank - b.rank)
            .slice(0, 6)
            .map((r) => r.item);
    }

    function render() {
        list.replaceChildren();
        const query = input.value;
        if (!norm(query)) return;

        const results = find(query);
        if (!results.length) {
            const li = document.createElement("li");
            li.className = "none";
            li.textContent = `No results for “${query.trim()}”`; // textContent: never parsed as HTML
            list.append(li);
            return;
        }

        results.forEach((r) => {
            const li = document.createElement("li");
            const a = document.createElement("a");
            a.href = r.url;
            a.textContent = r.title;
            li.append(a);
            list.append(li);
        });
    }

    function setOpen(open) {
        panel.hidden = !open;
        toggle.setAttribute("aria-expanded", open);
        if (open) {
            input.focus();
            render();
        }
    }

    toggle.addEventListener("click", () => setOpen(panel.hidden));
    input.addEventListener("input", render);

    // Search button / Enter: go to the best match
    form.addEventListener("submit", (e) => {
        e.preventDefault();
        const first = list.querySelector("a");
        if (first) location.href = first.href;
    });

    // Close the panel after choosing a result (needed for same-page #links)
    list.addEventListener("click", (e) => { if (e.target.closest("a")) setOpen(false); });

    // Arrow keys move between the input and the results
    root.addEventListener("keydown", (e) => {
        if (panel.hidden) return;
        const links = [...list.querySelectorAll("a")];
        const i = links.indexOf(document.activeElement);
        if (e.key === "ArrowDown" && links.length) {
            e.preventDefault();
            links[Math.min(i + 1, links.length - 1)].focus();
        } else if (e.key === "ArrowUp" && i >= 0) {
            e.preventDefault();
            (i === 0 ? input : links[i - 1]).focus();
        }
    });

    // Close on outside click or Escape
    document.addEventListener("click", (e) => {
        if (!panel.hidden && !e.target.closest(".site-search")) setOpen(false);
    });
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !panel.hidden) {
            setOpen(false);
            toggle.focus();
        }
    });

})();