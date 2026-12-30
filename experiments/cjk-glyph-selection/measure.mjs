import { createHash } from "node:crypto";
import { withPage } from "../chromium.mjs";
const hash = data => createHash("sha256").update(data).digest("hex");

const output = await withPage(async ({ command, evaluate, version }) => {
  await command("DOM.enable");
  await command("CSS.enable");
  const cases = {};
  for (const font of ["sans-serif", '"Hiragino Sans", sans-serif', '"PingFang SC", sans-serif']) {
    cases[font] = {};
    for (const language of ["ja", "zh-CN"]) {
      await evaluate(`(async () => {
        document.documentElement.lang = ${JSON.stringify(language)};
        document.body.style.cssText = "margin:0;color:black;background:white";
        document.body.innerHTML = '<div id="text">直骨</div>';
        const text = document.querySelector("#text");
        text.lang = ${JSON.stringify(language)};
        text.style.font = ${JSON.stringify("96px/1 " + font)};
        text.getBoundingClientRect();
        await document.fonts.ready;
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      })()`);
      const { root } = await command("DOM.getDocument");
      const { nodeId } = await command("DOM.querySelector", { nodeId: root.nodeId, selector: "#text" });
      const { fonts } = await command("CSS.getPlatformFontsForNode", { nodeId });
      const { data } = await command("Page.captureScreenshot", { format: "png" });
      cases[font][language] = { platform_fonts: fonts.map(f => f.familyName), screenshot: hash(data) };
    }
  }
  return { chromium: version, cases };
});
console.log(JSON.stringify(output));
