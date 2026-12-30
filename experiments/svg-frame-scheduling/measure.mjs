import { withPage } from "../chromium.mjs";

const output = await withPage(async ({ evaluate, version }) => {
  const cases = await evaluate(`(async () => {
    document.body.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="60">' +
      '<circle cx="5" cy="20" r="3"><animate attributeName="cx" values="5;65" dur="2s"/></circle></svg>';
    const svg = document.querySelector("svg");
    const circle = svg.querySelector("circle");
    const wait = () => new Promise(resolve => requestAnimationFrame(resolve));
    const rows = [];
    svg.pauseAnimations();
    for (const time of [1.5, .5, 1]) {
      svg.setCurrentTime(time);
      const immediately = circle.cx.animVal.value;
      await wait();
      const oneRAF = circle.cx.animVal.value;
      await wait();
      rows.push([time, immediately, oneRAF, circle.cx.animVal.value]);
    }
    return rows;
  })()`);
  return { chromium: version, cases };
});
console.log(JSON.stringify(output));
