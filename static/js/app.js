(function () {
    const root = document.documentElement;
    const storedTheme = localStorage.getItem("ticketflow-theme");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("sidebar");



    if (sidebarToggle && sidebar) {

    sidebarToggle.addEventListener("click", () => {

        // ONLY COLLAPSE ON DESKTOP
        if (window.innerWidth > 991) {
            sidebar.classList.toggle("collapsed");
        }

    });

    }
    if (storedTheme) {
        root.setAttribute("data-bs-theme", storedTheme);
    }

    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
        button.addEventListener("click", () => {
            const next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
            root.setAttribute("data-bs-theme", next);
            localStorage.setItem("ticketflow-theme", next);
        });
    });

    function chartData(id, labelKey) {
        const node = document.getElementById(id);
        if (!node) return { labels: [], totals: [] };
        const rows = JSON.parse(node.textContent);
        return {
            labels: rows.map((row) => String(row[labelKey]).replace("_", " ")),
            totals: rows.map((row) => row.total),
        };
    }

    if (window.Chart && document.getElementById("statusChart")) {
        const status = chartData("status-data", "status");
        const priority = chartData("priority-data", "priority");
        new Chart(document.getElementById("statusChart"), {
            type: "doughnut",
            data: { labels: status.labels, datasets: [{ data: status.totals, backgroundColor: ["#2563eb", "#0ea5e9", "#f59e0b", "#22c55e", "#64748b"] }] },
            options: { plugins: { legend: { position: "bottom" } } },
        });
        new Chart(document.getElementById("priorityChart"), {
            type: "bar",
            data: { labels: priority.labels, datasets: [{ label: "Tickets", data: priority.totals, backgroundColor: "#14b8a6" }] },
            options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
        });
    }
})();
