// Loads the baked scene (village/study/site_export.py) into compas_threejs_ts.
import "@compas-dev/compas-threejs-ts/style.css";
import "./style.css";
import { createViewer, definePlugin, type PluginViewer } from "@compas-dev/compas-threejs-ts";
import { villagePanel } from "./panel";
import { Village, type SceneInfo } from "./village";

const base = import.meta.env.BASE_URL;

/** Splits scene.bin into its compas_pb messages (each prefixed by a little-endian uint32 length). */
export function splitMessages(buffer: ArrayBuffer): Uint8Array[] {
  const view = new DataView(buffer);
  const messages: Uint8Array[] = [];
  let offset = 0;
  while (offset < buffer.byteLength) {
    const length = view.getUint32(offset, true);
    offset += 4;
    messages.push(new Uint8Array(buffer, offset, length));
    offset += length;
  }
  return messages;
}

async function fetchOk(path: string): Promise<Response> {
  const response = await fetch(base + path);
  if (!response.ok) throw new Error(`${path}: ${response.status} ${response.statusText}`);
  return response;
}

async function main() {
  const container = document.getElementById("viewer")!;
  const info: SceneInfo = await (await fetchOk("scene.json")).json();
  const village = new Village(info);
  const ui: { notify?: PluginViewer["notify"] } = {};

  const plugin = definePlugin({
    name: "village",
    panels: {
      village: { component: villagePanel(village), title: "Nordic Advent Village", side: "left" },
    },
    setup(viewer) {
      viewer.setTheme("dark");
      ui.notify = viewer.notify;
      viewer.notify("Loading the village…", { key: "load", progress: 0 });
      const detach = village.attach(viewer);
      village.setView("Overview");
      return detach;
    },
  });

  const viewer = createViewer(container, {
    mode: "embedded",
    defaultLighting: true,
    plugins: [plugin],
    onError: (error) => console.error(error),
  });

  const response = await fetchOk("scene.bin");
  const messages = splitMessages(await response.arrayBuffer());
  messages.forEach((message, index) => {
    viewer.dispatch(message);
    if (index % 40 === 0) ui.notify?.("Loading the village…", { key: "load", progress: index / messages.length });
  });
  ui.notify?.("The village is ready", { key: "load", kind: "success", duration: 1500 });
  // The scene's camera message lands after setup; settle on the overview.
  requestAnimationFrame(() => village.setView("Overview"));
}

main().catch((error) => {
  console.error(error);
  document.getElementById("viewer")!.textContent = `Could not load the village: ${error.message}`;
});
