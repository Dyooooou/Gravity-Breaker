const surface = document.getElementById("canvas");
const stage = document.getElementById("stage");
const message = document.getElementById("status");
const python = new URLSearchParams(location.search).get("engine") === "py";
document.getElementById("engine").textContent = python ? "Python / Pygame" : "C / Raylib";
const saveKey = "gravity-breaker:GB1";
window.readProfile = () => {
    try { return localStorage.getItem(saveKey) || ""; }
    catch { return ""; }
};
window.writeProfile = data => {
    try { localStorage.setItem(saveKey, data); return 1; }
    catch { return 0; }
};
window.exitGame = () => location.assign("./");

async function fullscreen() {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await stage.requestFullscreen();
    surface.focus();
}
document.getElementById("full").onclick = fullscreen;
surface.addEventListener("contextmenu", e => e.preventDefault());
surface.addEventListener("pointerdown", e => {
    surface.focus();
    surface.setPointerCapture(e.pointerId);
});
window.addEventListener("keydown", e => {
    if (e.code === "F11") { e.preventDefault(); fullscreen(); }
    if (["Space","ArrowUp","ArrowDown","ArrowLeft","ArrowRight"].includes(e.code)) e.preventDefault();
});
function failed(error) {
    console.error(error);
    message.hidden = false;
    message.textContent = "The game couldn’t load. Refresh this page or return to Versions to try the other build.";
}
function ready() {
    message.hidden = true;
    surface.focus();
}
function script(url) {
    return new Promise((resolve, reject) => {
        const tag = document.createElement("script");
        tag.src = url;
        tag.onload = resolve;
        tag.onerror = reject;
        document.head.appendChild(tag);
    });
}
async function runPython() {
    message.textContent = "Loading Python…";
    const files = fetch("python.zip").then(r => {
        if (!r.ok) throw Error("Game archive unavailable");
        return r.arrayBuffer();
    });
    await script("https://cdn.jsdelivr.net/pyodide/v0.29.3/full/pyodide.js");
    const runtime = await loadPyodide();
    message.textContent = "Starting Pygame…";
    await runtime.loadPackage("pygame-ce");
    runtime.canvas.setCanvas2D(surface);
    runtime.unpackArchive(await files, "zip");
    const frame = runtime.runPython("from main import App\napp = App()\napp.frame");
    function loop() {
        try {
            if (frame()) requestAnimationFrame(loop);
            else frame.destroy();
        } catch (error) { failed(error); }
    }
    ready();
    requestAnimationFrame(loop);
}
if (python) runPython().catch(failed);
else {
    window.Module = {canvas:surface, onAbort:failed, onRuntimeInitialized:ready};
    surface.addEventListener("webglcontextlost", failed);
    script("game.js").catch(failed);
}
