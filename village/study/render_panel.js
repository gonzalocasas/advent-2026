(() => {
    const panel = document.querySelector("#village-render");
    const status = panel.querySelector("[role=status]");
    const links = panel.querySelector("nav");
    let displayed;

    function show(job) {
        const key = JSON.stringify(job);
        if (key === displayed) return;
        displayed = key;
        panel.hidden = job.status === "idle";
        links.replaceChildren();
        const day = job.day === 0 ? "all windows dark" : `December ${job.day}`;
        if (job.status === "running") {
            status.textContent = `Rendering ${job.layout}, ${day}…`;
        } else if (job.status === "done") {
            status.textContent = `Ready · ${job.layout}, ${day}`;
            for (const view of job.views) {
                const link = document.createElement("a");
                link.textContent = view.label;
                link.href = view.url;
                link.target = "_blank";
                link.rel = "noopener";
                links.append(link);
            }
        } else {
            status.textContent = job.message || "";
        }
    }

    async function check() {
        try {
            const response = await fetch("/render-status", {
                cache: "no-store",
                signal: AbortSignal.timeout(1500),
            });
            if (response.ok) show(await response.json());
        } catch {
            // The viewer can be temporarily unavailable while restarting.
        }
        window.setTimeout(check, 1200);
    }

    check();
})();
