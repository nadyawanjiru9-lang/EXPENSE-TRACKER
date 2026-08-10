// Handles light/dark theme toggling and persistence
(function () {
    const root = document.documentElement;
    const saved = localStorage.getItem("theme") || "light";
    root.setAttribute("data-theme", saved);

    window.addEventListener("DOMContentLoaded", () => {
        const btn = document.getElementById("themeToggle");
        if (!btn) return;
        updateIcon(btn, saved);

        btn.addEventListener("click", () => {
            const current = root.getAttribute("data-theme");
            const next = current === "dark" ? "light" : "dark";
            root.setAttribute("data-theme", next);
            localStorage.setItem("theme", next);
            updateIcon(btn, next);
        });
    });

    function updateIcon(btn, theme) {
        btn.textContent = theme === "dark" ? "☀️" : "🌙";
    }
})();
