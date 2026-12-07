document.querySelectorAll('.activity-tab').forEach(function (tab) {
    tab.addEventListener('click', function () {
        document.querySelectorAll('.activity-tab').forEach(function (t) {
            t.classList.remove('active');
            t.setAttribute('aria-selected', 'false');
        });
        document.querySelectorAll('.activity-panel').forEach(function (p) {
            p.hidden = true;
        });
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');
        document.getElementById(tab.dataset.panel).hidden = false;
    });
});