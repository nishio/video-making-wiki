import { withPage } from "../chromium.mjs";

const output = await withPage(async ({ evaluate, version }) => {
  const result = await evaluate(`(async () => {
    const markup = '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="60">' +
      '<circle id="dot" cx="5" cy="20" r="3"><animate attributeName="cx" ' +
      'values="5;65" dur="2s" repeatCount="indefinite"/></circle></svg>';
    document.body.innerHTML = markup + markup;
    const [first, second] = document.querySelectorAll("svg");
    for (const svg of [first, second]) svg.pauseAnimations();
    first.setCurrentTime(.5);
    second.setCurrentTime(1.5);
    const image = document.createElement("img");
    image.src = "data:image/svg+xml," + encodeURIComponent(markup);
    document.body.append(image);
    await image.decode();
    return {
      img_pause: typeof image.pauseAnimations,
      inline_pause: typeof first.pauseAnimations,
      cx: [first, second].map(svg => svg.querySelector("#dot").cx.animVal.value),
      global_selector_matches_first: document.getElementById("dot") === first.querySelector("#dot"),
      global_id_matches: document.querySelectorAll("#dot").length
    };
  })()`);
  return { chromium: version, ...result };
});
console.log(JSON.stringify(output));
