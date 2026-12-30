import { spawn } from "node:child_process";
import { mkdtemp, rm } from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";
import { once } from "node:events";

export async function withPage(action) {
  const executable = process.env.CHROMIUM || join(homedir(),
    "Library/Caches/ms-playwright/chromium_headless_shell-1248",
    "chrome-headless-shell-mac-arm64/chrome-headless-shell");
  const profile = await mkdtemp(join(process.cwd(), "profile-"));
  const browser = spawn(executable, [
    "--single-process", "--disable-gpu", "--disable-background-networking",
    "--disable-component-update", "--disable-sync", "--disable-breakpad",
    "--host-resolver-rules=MAP * ~NOTFOUND", "--no-first-run",
    "--remote-debugging-pipe", `--user-data-dir=${profile}`, "about:blank",
  ], { stdio: ["ignore", "ignore", "pipe", "pipe", "pipe"] });
  const exit = once(browser, "exit");
  exit.catch(() => {});
  const [input, output] = browser.stdio.slice(3);
  input.on("error", () => {});
  const pending = new Map();
  const listeners = new Map();
  let next = 1;
  let buffer = "";
  let errors = "";
  browser.stderr.setEncoding("utf8").on("data", (data) => { errors += data; });
  output.setEncoding("utf8").on("data", (data) => {
    buffer += data;
    for (let index; (index = buffer.indexOf("\0")) >= 0;) {
      const message = JSON.parse(buffer.slice(0, index));
      buffer = buffer.slice(index + 1);
      if (message.id) pending.get(message.id)?.(message);
      if (message.method) listeners.get(message.method)?.(message.params);
    }
  });
  function send(method, params = {}, sessionId) {
    return new Promise((resolve, reject) => {
      const id = next++;
      const timer = setTimeout(() => {
        pending.delete(id);
        reject(new Error(`${method} timed out\n${errors}`));
      }, 15000);
      pending.set(id, ({ result, error }) => {
        clearTimeout(timer);
        pending.delete(id);
        if (error) reject(new Error(`${method}: ${JSON.stringify(error)}`));
        else resolve(result);
      });
      input.write(JSON.stringify({ id, method, params, sessionId }) + "\0");
    });
  }
  try {
    const version = await send("Browser.getVersion");
    if (!version.product.endsWith("/156.0.8078.4")) {
      throw new Error(`Unexpected Chromium version: ${version.product}`);
    }
    const { targetId } = await send("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
    const command = (method, params) => send(method, params, sessionId);
    await command("Page.enable");
    await command("Emulation.setDeviceMetricsOverride", {
      width: 320, height: 240, deviceScaleFactor: 1, mobile: false,
    });
    async function evaluate(expression) {
      const result = await command("Runtime.evaluate", {
        expression, returnByValue: true, awaitPromise: true,
      });
      if (result.exceptionDetails) {
        throw new Error(JSON.stringify(result.exceptionDetails));
      }
      return result.result.value;
    }
    return await action({ command, evaluate, listeners, version: version.product });
  } finally {
    browser.kill();
    const timer = setTimeout(() => browser.kill("SIGKILL"), 2000);
    await exit.catch(() => {});
    clearTimeout(timer);
    await rm(profile, { recursive: true, force: true });
  }
}
