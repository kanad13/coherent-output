/**
 * Records one short MP4 per configured clip.
 *
 * Purpose: motion, such as a drag or a transition, does not show in a screenshot.
 * The script drives the app in Chromium and records it with Playwright's screencast.
 * It uploads nothing.
 *
 * Invariants:
 * - The browser draws at twice the window size, because a 1x picture blurs when a
 *   page stretches it. The screencast ignores an emulated density, so a launch flag
 *   sets it, and each recording is checked for grey padding.
 * - Requests outside the app and `allowHosts` are blocked, so private or third-party
 *   content cannot reach a public video by accident.
 * - ffmpeg converts to H.264, which Apple devices decode.
 *
 * Usage: node record.mjs [clip...] [--config <file>]
 */
import { execFileSync, spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { DENSITY, fingerprint, isCommand, loadConfig, takeConfigOption } from "./lib.mjs";

const BROWSER_ARGS = [`--force-device-scale-factor=${DENSITY}`];

/**
 * Names mouse buttons and keys on screen, because a video shows neither. Typed
 * characters are never named. Runs inside the recorded page only.
 */
export function showInput() {
  const BUTTONS = ["Left", "Middle", "Right"];
  const KEYS = { ArrowRight: "Right arrow", ArrowLeft: "Left arrow", Escape: "Esc", Enter: "Enter", Tab: "Tab" };
  let badge;
  let timer;
  let held = null;
  const lastDown = {};
  const show = (text, event, hideAfter) => {
    if (!badge) {
      badge = document.createElement("div");
      badge.style.cssText =
        "position:fixed;left:45%;bottom:96px;z-index:2147483647;pointer-events:none;background:#111d;color:#fff;" +
        "font:600 20px system-ui;padding:8px 14px;border-radius:8px;white-space:nowrap";
      document.body.append(badge);
    }
    clearTimeout(timer);
    badge.textContent = text;
    badge.style.display = "block";
    // A key has no position, so its label keeps the last one or sits near the bottom.
    if (event) {
      badge.style.left = `${Math.min(event.clientX + 24, innerWidth - 260)}px`;
      badge.style.top = `${Math.min(event.clientY + 20, innerHeight - 56)}px`;
      badge.style.bottom = "auto";
    }
    if (hideAfter) timer = setTimeout(() => (badge.style.display = "none"), hideAfter);
  };
  addEventListener(
    "mousedown",
    (event) => {
      const name = BUTTONS[event.button];
      const twice = Date.now() - (lastDown[event.button] ?? 0) < 500;
      lastDown[event.button] = Date.now();
      held = { name, x: event.clientX, y: event.clientY, dragged: false };
      show(twice ? `${name} button: double click` : `${name} click`, event);
    },
    true
  );
  addEventListener(
    "mousemove",
    (event) => {
      if (!held) return;
      held.dragged ||= Math.hypot(event.clientX - held.x, event.clientY - held.y) > 6;
      if (held.dragged) show(`${held.name} button held, drag`, event);
    },
    true
  );
  addEventListener(
    "mouseup",
    (event) => {
      if (held) show(held.dragged ? `${held.name} button released` : badge.textContent, event, 900);
      held = null;
    },
    true
  );
  // A built-in drag and drop sends drag events only, with no mouse move or mouse up.
  addEventListener(
    "dragstart",
    (event) => {
      held = { ...held, name: held?.name ?? "Left", dragged: true };
      show(`${held.name} button held, drag`, event);
    },
    true
  );
  addEventListener(
    "dragover",
    (event) => {
      if (held) show(`${held.name} button held, drag`, event);
    },
    true
  );
  addEventListener(
    "dragend",
    (event) => {
      if (held) show(`${held.name} button released`, event, 900);
      held = null;
    },
    true
  );
  addEventListener(
    "keydown",
    (event) => {
      if (KEYS[event.key]) show(`Key: ${KEYS[event.key]}`, null, 900);
    },
    true
  );
}

/** Builds the pointer helpers that each `play` function receives. */
function helpers(page, start) {
  const at = [...start];
  const pause = (ms) => page.waitForTimeout(ms);
  // 700 ms of eased travel is slow enough to follow with the eye.
  const glide = async (x, y, ms = 700) => {
    const [fromX, fromY] = at;
    const count = Math.round(ms / 30);
    for (let i = 1; i <= count; i += 1) {
      const t = i / count;
      const eased = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2;
      await page.mouse.move(fromX + (x - fromX) * eased, fromY + (y - fromY) * eased);
      await pause(25);
    }
    [at[0], at[1]] = [x, y];
  };
  const center = async (selector) => {
    const box = await page.locator(selector).first().boundingBox();
    if (!box) throw new Error(`Nothing visible matches ${selector}.`);
    return [box.x + box.width / 2, box.y + box.height / 2];
  };
  const click = async (selector, { button = "left", count = 1 } = {}) => {
    await glide(...(await center(selector)));
    await pause(150);
    for (let clickCount = 1; clickCount <= count; clickCount += 1) {
      await page.mouse.down({ button, clickCount });
      await pause(60);
      await page.mouse.up({ button, clickCount });
      await pause(100);
    }
  };
  const drag = async ([x1, y1], [x2, y2], { button = "left" } = {}) => {
    await glide(x1, y1);
    await page.mouse.down({ button });
    await glide(x2, y2, 900);
    await pause(300);
    await page.mouse.up({ button });
  };
  const type = async (selector, text) => {
    await click(selector);
    await page.keyboard.type(text, { delay: 80 });
  };
  const press = (key) => page.keyboard.press(key);
  return { page, pause, glide, center, click, drag, type, press };
}

/**
 * Fails when the app fills only part of the frame. The screencast pads with mid
 * grey, which then covers the bottom right corner.
 *
 * @param {string} file Video to inspect.
 * @throws {Error} When the corner is padding grey.
 */
export function assertFillsFrame(file) {
  const sampleCorner = (seek) =>
    execFileSync("ffmpeg", [
      ...["-v", "error", "-ss", seek, "-i", file, "-frames:v", "1"],
      ...["-vf", "crop=8:8:iw-8:ih-8", "-pix_fmt", "gray", "-f", "rawvideo", "-"],
    ]);
  // Clips shorter than 0.5s return an empty buffer, which vacuously passes .every().
  let corner = sampleCorner("0.5");
  if (corner.length === 0) corner = sampleCorner("0");
  if (corner.length === 0) {
    throw new Error(`${file}: could not read a frame to check padding.`);
  }
  if (corner.every((value) => value >= 118 && value <= 138)) {
    throw new Error(`${file}: the bottom right corner is padding grey. Do not publish it.`);
  }
}

/** Starts the configured server and waits until it answers. */
async function startServer({ command, url }, root) {
  const portInUse = () =>
    fetch(url).then(
      () => true,
      () => false
    );
  const ready = () =>
    fetch(url).then(
      (res) => res.status < 500,
      () => false
    );
  // Recording a server that was already running could film another app.
  if (await portInUse())
    throw new Error(`Something already answers at ${url}. Use a free port in "server", or stop it if you started it.`);
  const child = spawn(command, {
    cwd: root,
    shell: true,
    detached: process.platform !== "win32",
    stdio: ["ignore", "ignore", "pipe"],
  });
  let stderr = "";
  child.stderr?.on("data", (chunk) => {
    if (stderr.length < 2048) stderr += chunk.toString("utf8");
  });
  const stop = () => {
    child.stderr?.destroy();
    try {
      if (process.platform === "win32") child.kill();
      else process.kill(-child.pid);
    } catch {
      // The server already stopped.
    }
  };
  // The server has its own process group, so it survives Ctrl-C unless the script stops it, even while it starts.
  for (const signal of ["SIGINT", "SIGTERM"]) {
    process.once(signal, () => {
      stop();
      process.exit(130);
    });
  }
  for (let attempt = 0; attempt < 120; attempt += 1) {
    if (await ready()) return stop;
    if (child.exitCode !== null) break;
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  stop();
  const detail = stderr.trim();
  const suffix = detail ? `\nServer stderr:\n${detail.slice(0, 2048)}` : "";
  throw new Error(`"${command}" did not serve ${url} within 60 seconds.${suffix}`);
}

/** Launches Chromium, or installed Chrome when Playwright's build is missing. */
async function launch(root) {
  let playwright;
  try {
    const { createRequire } = await import("node:module");
    playwright = createRequire(path.join(root, "package.json"))("playwright");
  } catch {
    throw new Error("Playwright is missing. Run: npm install --save-dev playwright && npx playwright install chromium");
  }
  try {
    return await playwright.chromium.launch({ args: BROWSER_ARGS });
  } catch (error) {
    if (!/Executable doesn't exist/.test(error.message)) throw error;
    console.warn("Warning: using installed Google Chrome. Run: npx playwright install chromium");
    return playwright.chromium.launch({ args: BROWSER_ARGS, channel: "chrome" });
  }
}

/** Records one clip, converts it, and writes contact sheets for a visual check. */
async function recordClip(browser, config, name, root) {
  const clip = config.clips[name];
  const out = path.join(root, config.outDir);
  const context = await browser.newContext({
    viewport: config.window,
    deviceScaleFactor: DENSITY,
    colorScheme: "light",
    reducedMotion: "no-preference",
  });
  const base = config.file ? pathToFileURL(path.join(root, config.file)).href : config.server.url;
  const hosts = new Set([...(config.server ? [new URL(config.server.url).host] : []), ...config.allowHosts]);
  const blocked = new Set();
  const errors = [];
  await context.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (["file:", "data:", "blob:", "about:"].includes(url.protocol) || hosts.has(url.host)) return route.continue();
    blocked.add(url.host);
    return route.abort();
  });
  // A dev server's reload socket stays open; sockets to other hosts are closed.
  await context.routeWebSocket(/.*/, (socket) => {
    const { host } = new URL(socket.url());
    if (hosts.has(host)) return void socket.connectToServer();
    blocked.add(host);
    socket.close();
  });
  await context.addInitScript(showInput);
  const page = await context.newPage();
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(config.file ? `${base}${clip.path ?? ""}` : new URL(clip.path ?? "/", base).href);
  if (clip.ready) await page.locator(clip.ready).first().waitFor();
  await page.waitForTimeout(1200);
  if (!page.screencast)
    throw new Error("This Playwright has no page.screencast. Update it: npm install -D playwright@latest");

  const raw = path.join(out, `${name}.webm`);
  const video = path.join(out, `${name}.mp4`);
  const size = { width: config.window.width * DENSITY, height: config.window.height * DENSITY };
  const ffmpeg = (...args) => execFileSync("ffmpeg", ["-v", "error", "-y", ...args]);
  // The raw recording goes away even when the page or ffmpeg fails.
  try {
    await page.screencast.start({ path: raw, size, quality: 100 });
    // A 1 ms duration keeps Playwright's pointer; the default adds 500 ms to every move.
    await page.screencast.showActions({ cursor: "pointer", duration: 1, style: { title: "display:none" } });
    const start = [config.window.width / 2, config.window.height - 60];
    await page.mouse.move(...start);
    await page.waitForTimeout(700);
    await clip.play(helpers(page, start));
    await page.waitForTimeout(900);
    await page.screencast.stop();
    await context.close();
    if (blocked.size > 0) console.warn(`Warning: ${name}: blocked requests to ${[...blocked].join(", ")}.`);
    if (errors.length > 0) throw new Error(`${name}: the page threw: ${errors.join("; ")}`);

    ffmpeg(
      ...["-i", raw, "-c:v", "libx264", "-preset", "slow", "-crf", "23"],
      ...["-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", video]
    );
  } finally {
    fs.rmSync(raw, { force: true });
  }
  assertFillsFrame(video);
  ffmpeg("-i", video, "-vf", "fps=2,scale=640:-1,tile=4x5", path.join(out, `${name}-sheet-%02d.png`));
}

async function main(argv) {
  const { words, configFile } = takeConfigOption(argv);
  const root = process.cwd();
  const config = await loadConfig(root, configFile);
  const unknown = words.filter((word) => !Object.hasOwn(config.clips, word));
  if (unknown.length > 0)
    throw new Error(`Unknown clip ${unknown.join(", ")}. Choose from ${Object.keys(config.clips).join(", ")}.`);
  try {
    execFileSync("ffmpeg", ["-version"], { stdio: "ignore" });
  } catch {
    throw new Error("ffmpeg is missing. Install it (on a Mac: brew install ffmpeg), then record again.");
  }
  const out = path.join(root, config.outDir);
  fs.mkdirSync(out, { recursive: true });
  if (config.build) execFileSync(config.build, { cwd: root, shell: true, stdio: "inherit" });
  const stop = config.server ? await startServer(config.server, root) : () => {};
  let browser;
  try {
    browser = await launch(root);
    for (const name of words.length > 0 ? words : Object.keys(config.clips)) {
      // A failed run must not leave an earlier video that looks current.
      // Exact names only, so a clip never removes the files of a clip with a longer name.
      const own = new RegExp(`^${name}(\\.json|\\.mp4|-sheet-\\d+\\.png)$`);
      for (const file of fs.readdirSync(out)) {
        if (own.test(file)) fs.rmSync(path.join(out, file));
      }
      const sources = fingerprint(config, name, root);
      await recordClip(browser, config, name, root);
      fs.writeFileSync(path.join(out, `${name}.json`), JSON.stringify({ sources }));
      console.log(`Recorded ${config.outDir}/${name}.mp4. Open every ${name}-sheet-*.png before you publish.`);
    }
  } finally {
    await browser?.close();
    stop();
  }
}

if (isCommand(import.meta.url)) {
  main(process.argv.slice(2)).then(
    () => process.exit(0),
    (error) => {
      console.error(`Recording failed: ${error.message}`);
      process.exit(1);
    }
  );
}
