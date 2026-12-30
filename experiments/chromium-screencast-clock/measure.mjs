import { withPage } from "../chromium.mjs";

const output = await withPage(async ({ command, evaluate, listeners, version }) => {
  const start = await evaluate(`(() => {
    document.body.style.backgroundColor = "black";
    const canvas = document.createElement("canvas");
    canvas.width = 128;
    canvas.height = 64;
    document.body.append(canvas);
    const ctx = canvas.getContext("2d");
    let i = 0;
    const update = () => {
      ctx.fillStyle = i++ % 2 ? "blue" : "red";
      ctx.fillRect(0, 0, 128, 64);
      requestAnimationFrame(update);
    };
    update();
    return performance.timeOrigin + performance.now();
  })()`);
  const timestamps = [];
  let frameCount = 0;
  const frames = new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error("No stream of screencast frames")), 10000);
    listeners.set("Page.screencastFrame", async ({ metadata, sessionId }) => {
      try {
        timestamps.push(metadata.timestamp);
        await command("Page.screencastFrameAck", { sessionId });
        frameCount++;
        if (frameCount >= 4) {
          clearTimeout(timer);
          resolve();
        }
      } catch (error) {
        clearTimeout(timer);
        reject(error);
      }
    });
  });
  await Promise.all([frames, command("Page.startScreencast", {
    format: "png", maxWidth: 320, maxHeight: 240, everyNthFrame: 1,
  })]);
  await command("Page.stopScreencast");
  const first = timestamps[0];
  return { chromium: version, first_four_are_epoch_seconds: timestamps.slice(0, 4).every(time =>
             Number.isFinite(time) && Math.abs(1000 * time - start) < 10000),
           original_first_is_zero: first === 0,
           subtract_first_yields_zero: first - first === 0 };
});
console.log(JSON.stringify(output));
