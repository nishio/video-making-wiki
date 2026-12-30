import { withPage } from "../chromium.mjs";

const output = await withPage(async ({ command, evaluate, version }) => {
  const expression = `(() => {
    const style = document.createElement("style");
    style.textContent = \`
      #marker { visibility: hidden }
      @media (prefers-reduced-motion: no-preference) { #marker { visibility: visible } }
    \`;
    document.head.append(style);
    document.body.innerHTML = '<span id="marker">moving marker</span>';
    return {
      reduce: matchMedia("(prefers-reduced-motion: reduce)").matches,
      visible: getComputedStyle(document.querySelector("#marker")).visibility === "visible",
    };
  })()`;
  const measurements = { chromium: version, default: await evaluate(expression) };
  for (const value of ["reduce", "no-preference"]) {
    await command("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value }] });
    measurements[value] = await evaluate(expression);
  }
  return measurements;
});
console.log(JSON.stringify(output));
