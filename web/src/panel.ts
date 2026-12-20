// The village panel: day, lights, views and explode.
import { defineComponent, h } from "vue";
import { Button } from "@compas-dev/compas-threejs-ts";
import type { Village } from "./village";

const REPO = "https://github.com/gonzalocasas/advent-2026";

function section(title: string, ...children: unknown[]) {
  return h("section", { class: "village-section" }, [h("h3", title), ...(children as never[])]);
}

export function villagePanel(village: Village) {
  return defineComponent({
    name: "VillagePanel",
    setup() {
      const state = village.state;
      const button = (label: string, active: boolean, onClick: () => void) =>
        h(Button, { size: "sm", variant: active ? "default" : "outline", onClick }, () => label);

      return () =>
        h("div", { class: "village-panel" }, [
          h("p", { class: "village-intro" }, [
            "A 3D-printed advent calendar: 24 houses, one lit each day of December. ",
            h("a", { href: REPO, target: "_blank", rel: "noopener" }, "Source on GitHub"),
          ]),
          section(
            "Advent day",
            h("div", { class: "village-day" }, [
              h("input", {
                type: "range",
                min: 0,
                max: 24,
                step: 1,
                value: state.day,
                "aria-label": "Advent day",
                onInput: (event: Event) => village.setDay(Number((event.target as HTMLInputElement).value)),
              }),
              h("output", state.day === 0 ? "—" : String(state.day)),
            ]),
          ),
          section(
            "Lights",
            h("div", { class: "village-buttons" }, [
              button("Live calendar", state.live, () => village.followCalendar()),
              button("Play daily lights", !state.live && state.playing && state.mode === "daily", () =>
                village.play("daily"),
              ),
              button("Christmas finale", !state.live && state.playing && state.mode === "finale", () =>
                village.play("finale"),
              ),
              button("Pause", !state.live && !state.playing, () => village.pause()),
            ]),
          ),
          section(
            "Views",
            h(
              "div",
              { class: "village-buttons" },
              village.viewNames.map((name) => button(name, false, () => village.setView(name))),
            ),
          ),
          section(
            "Assembly",
            h("label", { class: "village-check" }, [
              h("input", {
                type: "checkbox",
                checked: state.exploded,
                onChange: (event: Event) => village.setExploded((event.target as HTMLInputElement).checked),
              }),
              "Explode the village",
            ]),
          ),
        ]);
    },
  });
}
