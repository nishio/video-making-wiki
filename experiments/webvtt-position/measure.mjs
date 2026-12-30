import { writeFile } from "node:fs/promises";
import { withPage } from "../chromium.mjs";

const output = await withPage(async ({ command, evaluate, version }) => {
  const playback = await evaluate(`(async () => {
    document.body.style.cssText = "margin:0;background:black";
    const canvas = document.createElement("canvas");
    canvas.width = 320;
    canvas.height = 240;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "black";
    ctx.fillRect(0, 0, 320, 240);
    ctx.fillStyle = "red";
    ctx.fillRect(0, 176, 320, 64);
    const video = document.createElement("video");
    video.width = 320;
    video.height = 240;
    video.muted = true;
    video.srcObject = canvas.captureStream(30);
    document.body.append(video);
    const draw = () => {
      ctx.fillStyle = "black";
      ctx.fillRect(0, 0, 320, 176);
      setTimeout(draw, 30);
    };
    draw();
    await video.play();
    return video.videoHeight;
  })()`);
  const cues = {};
  for (const [name, setting] of [["default", ""], ["top", " line:12%"]]) {
    const source = "WEBVTT\n\n00:00:00.000 --> 01:00:00.000" + setting + "\nCaption placement\n";
    cues[name] = await evaluate(`(async () => {
      document.querySelector("track")?.remove();
      const track = document.createElement("track");
      track.kind = "captions";
      const loaded = new Promise((resolve, reject) => {
        track.onload = resolve;
        track.onerror = () => reject(Error("VTT load failed"));
      });
      track.src = "data:text/vtt," + encodeURIComponent(${JSON.stringify(source)});
      document.querySelector("video").append(track);
      track.track.mode = "showing";
      await loaded;
      await new Promise(resolve => setTimeout(resolve, 200));
      return { line: track.track.cues[0].line, active: track.track.activeCues.length };
    })()`);
    const { data } = await command("Page.captureScreenshot", { format: "png" });
    await writeFile(name + ".png", Buffer.from(data, "base64"));
  }
  return { chromium: version, height: playback, cues };
});
console.log(JSON.stringify(output));
