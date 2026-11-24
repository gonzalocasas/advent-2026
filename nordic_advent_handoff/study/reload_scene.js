// COMPAS reconnects the socket but retains its existing scene graph.
// Reload the page when a different server instance owns the scene.
(() => {
    const generation = document.querySelector('meta[name="village-scene"]').content;

    async function checkGeneration() {
        try {
            const response = await fetch("/scene-generation", {
                cache: "no-store",
                signal: AbortSignal.timeout(1500),
            });
            if (response.ok && (await response.text()) !== generation) {
                window.location.reload();
                return;
            }
        } catch {
            // The server can be temporarily unavailable while restarting.
        }
        window.setTimeout(checkGeneration, 1000);
    }

    checkGeneration();
})();
