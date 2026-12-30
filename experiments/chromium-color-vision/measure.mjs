import { createHash } from "node:crypto";
import { withPage } from "../chromium.mjs";

const hash = data => createHash("sha256").update(data).digest("hex");
const output = await withPage(async ({ command, evaluate, version }) => {
  await evaluate(`(() => {
    document.body.style.margin = "0";
    const canvas = document.createElement("canvas");
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext("2d");
    for (const [i, color] of ["#ec2020", "#20bc20", "#3232f0", "#ffffff"].entries()) {
      ctx.fillStyle = color;
      ctx.fillRect(i * 80, 0, 80, 240);
    }
    document.body.append(canvas);
  })()`);
  const results = {};
  for (const type of ["none", "deuteranopia", "protanopia"]) {
    await command("Emulation.setEmulatedVisionDeficiency", { type });
    const canvas = await evaluate('document.querySelector("canvas").toDataURL()');
    const screenshot = await command("Page.captureScreenshot", { format: "png" });
    results[type] = { canvas: hash(canvas), screenshot: hash(screenshot.data) };
  }
  return { chromium: version, results };
});
console.log(JSON.stringify(output));
