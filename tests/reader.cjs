const fs = require("fs"),
  path = require("path"),
  assert = require("node:assert/strict"),
  { pathToFileURL } = require("url");
const { chromium } = require("playwright");
const [file, shots] = process.argv.slice(2);
(async () => {
  let b = await chromium.launch();
  try {
    const p = await b.newPage({
        viewport: { width: 390, height: 844 },
        offline: true,
        timezoneId: "Europe/Berlin",
        colorScheme: "light",
      }),
      errors = [];
    p.setDefaultTimeout(2500);
    p.on("pageerror", (e) => errors.push(String(e)));
    p.on("request", (req) => {
      if (/^https?:/.test(req.url())) errors.push(req.url());
    });
    const l = (s) => p.locator(s),
      click = (s) => l(s).first().click(),
      key = (k) => p.keyboard.press(k),
      ss = (n) => p.screenshot({ path: path.join(shots, n + ".png") });
    await p.goto(pathToFileURL(file).href);
    await p.evaluate(() => document.fonts.ready);
    await ss("dark");
    assert.deepEqual(errors, []);
    assert.equal(await l(".reader").getAttribute("data-tone"), "dark");
    assert.equal(await l("details.story").count(), 4);
    assert.equal(await l(".datepick option").count(), 3);
    await click(".tone");
    await ss("light");
    await p.reload();
    assert.equal(await l(".reader").getAttribute("data-tone"), "light");
    await click(".tone");
    await click(".find");
    await ss("archive");
    assert.equal(await l(".issue-link").count(), 3);
    await l("input").fill("Mercury");
    assert.equal(await l(".hit").count(), 2);
    await click(".jump");
    await click(".home");
    await click(".expand");
    assert.equal(await l("details.story[open]").count(), 4);
    await click(".expand");
    assert.equal(await l("details.story[open]").count(), 0);
    for (let w of [320, 375, 390, 430, 900, 1440]) {
      await p.setViewportSize({ width: w, height: 890 });
      const bad = await p.evaluate(() =>
        [
          ...document.querySelectorAll(
            ".flow,.mast,.dates,.quicknav,.story,.by,h2",
          ),
        ]
          .filter((e) => e.scrollWidth > e.clientWidth + 1)
          .map((e) => [e.className, e.scrollWidth, e.clientWidth]),
      );
      assert.deepEqual(bad, [], w + " " + JSON.stringify(bad));
    }
    await click(".home");
    await key("j");
    assert.equal(await l(".story[open]").getAttribute("data-rank"), "2");
    await key("k");
    await key("Space");
    await key("j");
    assert.equal(await l(".story[open]").count(), 0);
    await key("ArrowLeft");
    assert.equal(await l("time").getAttribute("datetime"), "2026-12-16");
    await key("ArrowRight");
    await key("?");
    assert.equal(await l("dialog[open]").count(), 1);
    await ss("keys");
    await key("Escape");
    await key("/");
    await p.keyboard.type("views");
    assert.equal(await l("input").inputValue(), "views");
    await key("Escape");
    assert.equal(await l(".archive:visible").count(), 0);
    const phone = await b.newPage({
      hasTouch: true,
      isMobile: true,
      viewport: { width: 390, height: 844 },
      offline: true,
    });
    await phone.goto(pathToFileURL(file).href);
    assert.equal(await phone.locator(".keyboard:visible").count(), 0);
    const cd = await phone.context().newCDPSession(phone);
    async function swipe(x, X) {
      for (let i = 0; i < 6; i++)
        await cd.send("Input.dispatchTouchEvent", {
          type: i ? "touchMove" : "touchStart",
          touchPoints: [{ x: Math.round(x + ((X - x) * i) / 5), y: 355 }],
        });
      await cd.send("Input.dispatchTouchEvent", {
        type: "touchEnd",
        touchPoints: [],
      });
      await phone.waitForTimeout(140);
    }
    await swipe(60, 300);
    assert.equal(
      await phone.locator("time").getAttribute("datetime"),
      "2026-12-16",
    );
    await swipe(300, 60);
    assert.equal(
      await phone.locator("time").getAttribute("datetime"),
      "2026-12-17",
    );
    assert.deepEqual(errors, []);
    console.log(
      "PASS offline demo, 3 dates, search, topic links, keyboard, swipe, both themes, 6 widths",
    );
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
