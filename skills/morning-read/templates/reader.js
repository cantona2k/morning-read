const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const nn = (i) => String(i).padStart(2, "0");
function date(d, short = false) {
  return new Date(d + "T12:00Z").toLocaleDateString("en-GB", {
    timeZone: "UTC",
    day: "numeric",
    month: short ? "short" : "long",
    ...(short ? {} : { weekday: "long", year: "numeric" }),
  });
}
const icons = {
  search: "M20 20l-5-5 M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0",
  moon: "M20.5 14A9 9 0 0 1 10 3.5 9 9 0 1 0 20.5 14Z",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1",
  up: "M5 19 19 5M6 5h13v13",
  next: "M4 12h16m-7-7 7 7-7 7",
  prev: "M20 12H4m7-7-7 7 7 7",
  paper:
    "M2 16h20M6 20h12M6 13a6 6 0 0 1 12 0M12 2v2M2 8l2 1m16 0 2-1M6 4l1 1m10 0 1-1",
  wire: "M2 6h20M2 12h14M2 18h8",
  focus: "M2 16Q12 -6 22 16M2 19Q12 1 22 19M2 22Q12 8 22 22",
};
const icon = (k) =>
  `<svg aria-hidden="true" class="${k === "paper" ? "mark" : ""}" viewBox="0 0 24 24" stroke="currentColor" stroke-width="${k === "wire" ? 3 : 1.75}" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[k]}"/></svg>`;
const each = (n, fn) => Array.from({ length: n }, (_, i) => fn(i)).join("");
function printArt(key) {
  return `<svg class="print" viewBox="0 0 360 121" aria-hidden="true"><defs><pattern id="hatch-${key}" width="3" height="3" patternUnits="userSpaceOnUse"><path d="M0 0V3" stroke="currentColor" stroke-width="1.3"/></pattern></defs>
<path fill="var(--mist)" d="M0 88Q38 70 95 85T230 75T360 65V121H0Z"/><circle cx="258" cy="47" r="37" fill="var(--sun)"/>
<g stroke="var(--bg)" stroke-width="1">${each(12, (i) => `<path d="M214 ${47 + i * 3}h88"/>`)}</g>
<g stroke="currentColor" stroke-width=".85" fill="var(--bg)"><path d="M0 93L65 67 132 82V120H0ZM225 101L331 62 360 67V120H225Z"/><path fill="url(#hatch-${key})" d="M331 62V120H224V101Z"/>
<path d="M24 120V68L136 19 239 54V120Z"/><path fill="url(#hatch-${key})" d="M136 19V120H24V68Z"/><path d="M136 19L24 68V74L136 29 239 61V54ZM136 75L24 96V102L136 84 239 99V92Z"/>
${each(9, (i) => `<path d="M${136 + i * 11} ${29 + i * 3.4}V${75 + i * 1.82}M${136 + i * 11} ${84 + i * 1.6}V120"/>`)}<path d="M136 53L239 77M18 120V102L102 90 170 99V120ZM184 120V101L282 83 342 94V120Z"/><path fill="url(#hatch-${key})" d="M102 90V120H170V99ZM282 83V120H342V94Z"/><path d="M184 107L282 91 342 100M0 120H360"/>
${each(7, (i) => `<path d="M${187 + i * 14} ${107 - i * 2.35}V120"/>`)}<path d="M14 37q4-3 9 0 4-5 9-4M43 23q4-2 7 1 4-5 8-4M318 32q5-2 9 2 3-4 9-3" fill="none"/></g></svg>`;
}
const source = (r) => {
  let label = esc(
    [r.author, r.source === "Web" ? "" : r.source].filter(Boolean).join(" · "),
  );
  return r.url
    ? `<a href="${esc(r.url)}" rel="noopener noreferrer" target="_blank">${label} ${icon("up")}</a>`
    : `<span>${label} <em>· No post link</em></span>`;
};
const copy = (r) => `<p class="take">${esc(r.text)}</p>`;
const group = (r) =>
  r.sub
    ? r.tag + " · " + (r.sub === "Growth" ? "Growth rounds" : r.sub)
    : r.tag;
const label = (r) => r.voice || group(r);
const body = (r) =>
  `${copy(r)}${r.angle ? `<p class="insight">${esc(r.angle)}</p>` : ""}<div class="by">${source(r)}${r.published ? `<small>${date(r.published, true)}</small>` : ""}</div>${r.links?.length ? `<div class="morelinks">${r.links.map((a) => play(a.url, esc(a.label))).join("")}</div>` : ""}`;
function sound() {
  return `<span class="sound" aria-hidden="true">${[4, 10, 16, 8, 13, 6].map((h) => `<b style="height:${h}px"></b>`).join("")}</span>`;
}
const play = (url, text) =>
  `<a target="_blank" rel="noreferrer noopener" href="${esc(url)}">${text} ${icon("up")}</a>`;
function stamp(seconds) {
  const s = Math.round(seconds);
  return nn(Math.floor(s / 60)) + ":" + nn(s % 60);
}

const R = document.querySelector(".reader"),
  $ = (s) => R.querySelector(s),
  flow = $(".flow"),
  page = $(".page"),
  arc = $(".archive"),
  q = $("input");
let DATA = JSON.parse(document.querySelector("#issues").textContent),
  active = 0,
  reading = 0,
  searchY = 0;
const settings = JSON.parse(document.querySelector("#display").textContent);
const localDay = () =>
  new Intl.DateTimeFormat("sv-SE", {
    timeZone: settings.timezone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date());
const key = "newsreader";
document.body.classList.add("standalone", "solo");
$(".home").innerHTML = icon("paper") + esc(settings.title);
function tone(v) {
  R.dataset.tone = v;
  document.documentElement.dataset.readerTheme = v;
  document.querySelector("meta[name=theme-color]").content = getComputedStyle(R)
    .getPropertyValue("--bg")
    .trim();
  $(".tone").innerHTML = icon(v === "light" ? "moon" : "sun");
  $(".tone").setAttribute(
    "aria-label",
    v === "dark" ? "Light mode" : "Dark mode",
  );
}
const themeKey = "morning-read:" + location.pathname;
let initial = "dark";
try {
  if (localStorage.getItem(themeKey) === "light") initial = "light";
} catch {}
tone(initial);
$(".tone").onclick = () => {
  tone(R.dataset.tone === "dark" ? "light" : "dark");
  try {
    localStorage.setItem(themeKey, R.dataset.tone);
  } catch {}
};
function listening(p) {
  return `<aside class="listen" tabindex="-1"><div class="over"><span>${sound()} Worth a listen</span><span>${date(p.published.slice(0, 10), true)} ${p.published.slice(0, 4)}</span></div><h2>${esc(p.title)}</h2><p class="program">${esc(p.show)}${p.guest ? " · " + esc(p.guest) : ""}</p><p class="take">${esc(p.text)}</p>${p.moments.map((m, j) => `<div class="moment"><strong>${nn(j + 1)} &nbsp; ${esc(m.label)}</strong><div>${m.snipd ? play(m.snipd, "Snipd · " + stamp(m.seconds)) : "Start at " + stamp(m.seconds)}${m.youtube ? play(m.youtube, "YouTube · " + stamp(parseInt(new URL(m.youtube).searchParams.get("t"), 10))) : ""}</div></div>`).join("")}<div class="by fullaudio"><span>Full episode</span>${play(p.episode, "Snipd")}${p.spotify ? play(p.spotify, "Spotify") : ""}</div></aside>`;
}
const opts = (pairs) =>
  pairs
    .map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`)
    .join("");
function show(search) {
  page.hidden = search;
  arc.hidden = !search;
  $(".find").textContent = search ? "← Issue" : "Archive";
  $(".find").setAttribute("aria-expanded", String(search));
  flow.scrollTop = search ? searchY : reading;
}
function sync() {
  if ($(".expand"))
    $(".expand").textContent = $(".story:not([open])")
      ? "Expand all"
      : "Collapse all";
}
page.addEventListener("toggle", sync, true);
function jump(t) {
  if (!t) return;
  flow.scrollTop +=
    t.getBoundingClientRect().top - flow.getBoundingClientRect().top - 10;
  t.focus({ preventScroll: true });
}
function goSection(name) {
  const b = [...page.querySelectorAll(".groupTitle")].find(
    (t) => t.textContent === name,
  );
  const d = b?.closest(".chapter")?.querySelector("details");
  if (!d) return;
  d.open = true;
  markStory(d);
  jump(b);
  sync();
}
function issue(idx = 0, i = 0) {
  cursor = null;
  swipe = null;
  active = idx;
  reading = 0;
  show(false);
  const x = DATA[idx];
  if (!x) {
    page.innerHTML =
      '<p class="notice">That edition is not in this archive.</p><button class="topbtn" data-go="0">Latest edition →</button>';
    return;
  }
  const n = x.rows.length,
    p = x.pick,
    late = !settings.demo && idx === 0 && x.date !== localDay();
  const prev = `<button data-go="${idx + 1}" aria-label="Previous available edition" ${idx + 1 >= DATA.length ? "disabled" : ""}>←</button>`,
    next = `<button data-go="${idx - 1}" aria-label="Next available edition" ${idx === 0 ? "disabled" : ""}>→</button>`;
  const head = `${settings.demo ? '<div class="demo-note">Sample edition · public sources</div>' : ""}<div class="dates"><label class="datepick"><time datetime="${x.date}">${date(x.date)}</time><b>⌄</b><select aria-label="Choose an edition">${opts(DATA.map((z, j) => [j, date(z.date)]))}</select></label><div class="navi">${prev}<button class="newest" data-go="0" ${idx ? "" : "hidden"}>Latest</button>${next}</div></div>${late ? '<div class="late">Today’s edition isn’t available yet. Showing the latest. <button data-refresh>Refresh</button></div>' : ""}<div class="coveragebar"><span class="public-note ${x.notice ? "warn" : ""}">${esc(x.notice || n + (n === 1 ? " story" : " stories"))}</span>${p ? `<button class="listenjump">${sound()} Listen</button>` : ""}<button class="expand" ${n ? "" : "hidden"}>Expand all</button></div>`;
  const draw = (a, j) =>
    `<details class="story" data-rank="${j + 1}" ${j === i ? "open" : ""}><summary><span class="over"><span>${nn(j + 1)} &nbsp; / &nbsp; ${esc(label(a))}</span><span>${esc(a.source === "Web" ? (a.voice === "Field test" ? "Demo" : a.tag === "Deals" ? "Release" : "Article") : a.source)} <span class="fold" aria-hidden="true"></span></span></span><h2>${esc(a.title)}</h2></summary>${body(a)}</details>`;
  const modern = true;
  let stories = x.rows.map(draw).join("");
  let nav = "";
  if (modern && n) {
    let keys = [...new Set(x.rows.slice(1).map((a) => a.tag))];
    const buttons = keys.slice(0, 5);
    nav = `<nav class="quicknav" aria-label="Jump to section">${buttons.map((k) => `<button data-section="${esc(k)}">${esc(k)}</button>`).join("")}</nav>`;
    stories =
      draw(x.rows[0], 0) +
      keys
        .map((k) => {
          const members = x.rows
            .map((a, j) => ({ a, j }))
            .filter((t) => t.j && t.a.tag === k);
          let sub = "";
          return `<section class="chapter"><div class="sectionline"><h3 tabindex="-1" class="groupTitle">${esc(k)}</h3><span>${x.rows[0].tag === k ? "+" + members.length : nn(members.length)}</span></div>${members
            .map(({ a, j }) => {
              let h =
                a.sub && a.sub !== sub
                  ? `<h4 class="subTitle">${a.sub === "Growth" ? "Growth rounds" : esc(a.sub)}</h4>`
                  : "";
              sub = a.sub;
              return h + draw(a, j);
            })
            .join("")}</section>`;
        })
        .join("");
  }

  page.innerHTML =
    head +
    nav +
    printArt(key) +
    (n ? stories : '<p class="notice">No new stories in this edition.</p>') +
    (p ? listening(p) : "") +
    `<div class="footer-nav"><div class="footline">${idx + 1 < DATA.length ? `<button data-go="${idx + 1}">← ${date(DATA[idx + 1].date, true)}</button>` : ""}<button class="topbtn">Back to top ↑</button>${idx ? '<button data-go="0">Latest →</button>' : ""}</div><p class="edition-note">${n} ${n === 1 ? "story" : "stories"}${p ? " · One listening pick" : ""}</p></div>`;
  $(".datepick select").value = String(idx);
  $(".datepick select").onchange = (e) => issue(Number(e.target.value));
  sync();
  flow.scrollTop = 0;
  markStory(i === "listen" ? $(".listen") : storyNodes()[Number(i) || 0]);
  if (i === "listen") jump($(".listen"));
  else if (typeof i === "string") goSection(i);
  else if (i > 0) jump($(`[data-rank="${i + 1}"] summary`));
}
function norm(t) {
  return String(t).normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
}
const words = (s) => norm(s).match(/[\p{L}\p{N}]+/gu) || [];
function options() {
  const rows = DATA.flatMap((x) => x.rows);
  $(".scope").textContent =
    `${DATA.length} ${DATA.length === 1 ? "edition" : "editions"} · ${rows.length} ${rows.length === 1 ? "story" : "stories"} · ${settings.demo ? "Sample" : "Last 30 days"}`;
  $("[name=day]").innerHTML = opts([
    ["", "All dates"],
    ...DATA.map((x) => [x.date, date(x.date, true)]),
  ]);
  for (let k of ["topic", "source"]) {
    const values = [
      ...new Set(
        rows.flatMap((r) =>
          k === "topic" ? [r.tag, r.sub, r.voice].filter(Boolean) : [r.source],
        ),
      ),
    ];
    if (DATA.some((d) => d.pick)) values.push("Podcast");
    $(`[name=${k}]`).innerHTML = opts([
      ["", k === "topic" ? "All topics" : "Sources"],
      ...values.map((t) => [t, t === "Growth" ? "Growth rounds" : t]),
    ]);
  }
}
function results() {
  const sel = (k) => $(`[name=${k}]`).value;
  const terms = words(q.value);
  let matches = DATA.flatMap((x, d) =>
    [
      ...x.rows,
      ...(x.pick
        ? [
            {
              ...x.pick,
              source: "Podcast",
              tag: "Podcast",
              author: x.pick.guest,
            },
          ]
        : []),
    ].map((r, i) => ({
      r,
      d,
      i,
      day: x.date,
      tokens: words(
        [
          r.title,
          r.text,
          r.tag,
          r.author,
          r.show,
          r.angle,
          r.voice,
          r.sub,
          ...(r.links || []).map((l) => l.label),
        ].join(" "),
      ),
    })),
  );
  if (!q.value && !sel("source") && !sel("topic")) {
    const dates = DATA.map((x, d) => ({ x, d })).filter(
      ({ x }) => !sel("day") || sel("day") === x.date,
    );
    $(".resultqty").textContent =
      dates.length + " edition" + (dates.length === 1 ? "" : "s");
    $(".hits").innerHTML = dates
      .map(
        ({ x, d }) =>
          `<button class="issue-link" data-go="${d}"><span>${date(x.date)} &nbsp; →</span><strong>${esc(x.rows[0]?.title || "Quiet edition")}</strong></button>`,
      )
      .join("");
    return;
  }
  const find = (exact) =>
    matches.filter((a) =>
      terms.every((t) =>
        a.tokens.some((w) => (exact ? w === t : w.startsWith(t))),
      ),
    );
  const full = find(true);
  matches = (full.length ? full : find(false)).filter(
    ({ day, r }) =>
      (!sel("day") || sel("day") === day) &&
      (!sel("source") || sel("source") === r.source) &&
      (!sel("topic") || [r.tag, r.voice, r.sub].includes(sel("topic"))),
  );
  $(".resultqty").textContent =
    matches.length + " result" + (matches.length === 1 ? "" : "s");
  $(".hits").innerHTML =
    matches
      .map(
        ({ r, d, i, day }) =>
          `<article class="hit"><div class="over">${date(day, true)} ${day.slice(0, 4)} · ${esc(label(r))}</div><h3>${esc(r.title)}</h3>${copy(r)}<div class="by">${r.source === "Podcast" ? play(r.episode, "Snipd") : source(r)}<button class="jump" data-go="${d}" data-index="${r.source === "Podcast" ? "listen" : i}">In issue →</button></div></article>`,
      )
      .join("") ||
    '<p class="nomatch">No matches. Reset the filters or try another name.</p>';
}
function reset() {
  q.value = "";
  options();
  results();
  flow.scrollTop = 0;
  searchY = 0;
}
function toggle() {
  if (arc.hidden) {
    reading = flow.scrollTop;
    results();
    show(true);
  } else {
    searchY = flow.scrollTop;
    show(false);
  }
}
$(".find").onclick = toggle;
$(".home").onclick = () => issue();
q.oninput = results;
arc.onchange = (e) => {
  if (e.target.matches("select")) results();
};
$(".reset").onclick = reset;
R.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.go !== undefined) {
    if (!arc.hidden) searchY = flow.scrollTop;
    issue(
      Number(b.dataset.go),
      b.dataset.index === "listen" ? "listen" : Number(b.dataset.index || 0),
    );
  }
  if (b.dataset.section) goSection(b.dataset.section);
  if (b.matches(".expand")) {
    const on = !!$(".story:not([open])");
    page.querySelectorAll(".story").forEach((t) => (t.open = on));
    sync();
  }
  if (b.matches(".listenjump")) jump($(".listen"));
  if (b.matches(".topbtn")) flow.scrollTop = 0;
  if (b.matches("[data-refresh]")) refresh(true);
});
const help = $("#keyhelp");
let cursor = null,
  swipe = null;
const storyNodes = () => Array.from(page.querySelectorAll("details.story"));
function markStory(t, keyboard = false) {
  if (cursor) cursor.classList.remove("key-current");
  cursor = t;
  if (!t || !keyboard) return;
  t.classList.add("key-current");
  const target = t.querySelector("summary") || t;
  target.focus({ preventScroll: true });
  const offset = Math.min(105, Math.max(14, flow.clientHeight * 0.14));
  flow.scrollTop +=
    t.getBoundingClientRect().top - flow.getBoundingClientRect().top - offset;
}
function here() {
  const visible = (t) => {
    if (!t?.isConnected) return false;
    const b = t.getBoundingClientRect(),
      f = flow.getBoundingClientRect();
    return b.bottom > f.top + 8 && b.top < f.bottom - 12;
  };
  if (visible(cursor)) return cursor;
  const list = storyNodes();
  return list.find(visible) || list[0] || null;
}
function moveStory(delta) {
  const list = storyNodes(),
    from = here(),
    at = list.indexOf(from);
  if (!from) return;
  if (at < 0) {
    if (delta < 0 && list.length) markStory(list.at(-1), true);
    return;
  }
  const target = list[at + delta];
  if (!target) {
    markStory(from, true);
    return;
  }
  const expanded = list.every((d) => d.open),
    readingOpen = from.open;
  if (!expanded) {
    if (readingOpen) from.open = false;
    target.open = readingOpen;
  }
  markStory(target, true);
  sync();
}
function changeDay(delta) {
  if (active < 0 || !DATA[active + delta]) return;
  issue(active + delta);
}
function openHelp() {
  if (help.open) help.close();
  else help.showModal();
}
$(".keyboard").onclick = openHelp;
help.querySelector("button").onclick = () => help.close();
help.addEventListener("click", (e) => {
  if (e.target !== help) return;
  const b = help.getBoundingClientRect();
  if (
    e.clientX < b.left ||
    e.clientX > b.right ||
    e.clientY < b.top ||
    e.clientY > b.bottom
  )
    help.close();
});
page.addEventListener(
  "click",
  (e) => {
    const d = e.target.closest("details.story,.listen");
    if (d) markStory(d);
    else if (e.target.closest(".listenjump")) markStory($(".listen"));
    else if (e.target.closest(".topbtn")) markStory(storyNodes()[0]);
  },
  true,
);
page.addEventListener("focusin", (e) => {
  const d = e.target.closest("details.story,.listen");
  if (d && d !== cursor) markStory(d);
});
document.addEventListener("keydown", (e) => {
  if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || e.isComposing)
    return;
  const k = e.key.toLowerCase(),
    target = e.target;
  if (help.open) {
    if (k === "?" || k === "escape") {
      e.preventDefault();
      help.close();
    }
    return;
  }
  if (k === "escape" && !arc.hidden) {
    e.preventDefault();
    toggle();
    if (cursor?.isConnected)
      (cursor.querySelector("summary") || cursor).focus({
        preventScroll: true,
      });
    else flow.focus({ preventScroll: true });
    return;
  }
  if (target.matches?.("input,textarea,select") || target.isContentEditable)
    return;
  if (k === "?") {
    e.preventDefault();
    if (!e.repeat) openHelp();
    return;
  }
  if (k === "/") {
    e.preventDefault();
    if (arc.hidden) toggle();
    flow.scrollTop = 0;
    q.focus({ preventScroll: true });
    q.select();
    return;
  }
  if (!arc.hidden || e.shiftKey) return;
  if (
    (k === "enter" || k === " ") &&
    target.closest?.("button,a,[role=button]")
  )
    return;
  if (
    ![
      "j",
      "k",
      " ",
      "enter",
      "arrowleft",
      "arrowright",
      "p",
      "e",
      "1",
      "2",
      "3",
      "4",
      "5",
    ].includes(k)
  )
    return;
  e.preventDefault();
  if (e.repeat && k !== "j" && k !== "k") return;
  if (k === "arrowleft" || k === "arrowright") {
    changeDay(k === "arrowleft" ? 1 : -1);
    return;
  }
  if (k === "j" || k === "k") {
    moveStory(k === "j" ? 1 : -1);
    return;
  }
  if (k === "p") {
    const listen = $(".listen");
    if (listen) markStory(listen, true);
    return;
  }
  if (k >= "1" && k <= "5" && k.length === 1) {
    const name =
      page.querySelectorAll(".quicknav button")[Number(k) - 1]?.dataset.section;
    if (!name) return;
    const d =
      storyNodes().find(
        (s) =>
          s.closest(".chapter")?.querySelector(".groupTitle")?.textContent ===
          name,
      ) || (DATA[active]?.rows[0]?.tag === name ? storyNodes()[0] : null);
    if (d) {
      d.open = true;
      markStory(d, true);
      sync();
    }
    return;
  }
  const d = here();
  if (!d) return;
  if (k === "e") {
    const list = storyNodes(),
      on = list.some((s) => !s.open);
    list.forEach((s) => (s.open = on));
    markStory(d, true);
    sync();
    return;
  }
  if (k === " " && d.matches(".story")) {
    d.open = !d.open;
    markStory(d, true);
    sync();
    return;
  }
  if (k === "enter") {
    const a = d.querySelector(".by a");
    if (a) a.click();
  }
});
// One finger, horizontally dominant. Leave edge navigation, taps, text selection and scrolling to Safari.
page.addEventListener(
  "touchstart",
  (e) => {
    swipe = null;
    if (
      !arc.hidden ||
      help.open ||
      e.touches.length !== 1 ||
      e.target.closest("a,button,input,select,textarea,label") ||
      !window.getSelection()?.isCollapsed
    )
      return;
    const t = e.touches[0];
    if (t.clientX < 28 || t.clientX > innerWidth - 28) return;
    swipe = {
      id: t.identifier,
      x: t.clientX,
      y: t.clientY,
      at: e.timeStamp,
      top: flow.scrollTop,
    };
  },
  { passive: true },
);
page.addEventListener(
  "touchmove",
  (e) => {
    if (!swipe) return;
    const t = e.touches[0];
    if (
      e.touches.length !== 1 ||
      Math.abs(t.clientY - swipe.y) >
        Math.max(22, Math.abs(t.clientX - swipe.x) * 0.65)
    )
      swipe = null;
  },
  { passive: true },
);
page.addEventListener(
  "touchcancel",
  () => {
    swipe = null;
  },
  { passive: true },
);
page.addEventListener(
  "touchend",
  (e) => {
    const s = swipe;
    swipe = null;
    if (
      !s ||
      e.touches.length ||
      e.timeStamp - s.at > 720 ||
      Math.abs(flow.scrollTop - s.top) > 8 ||
      !arc.hidden ||
      help.open ||
      !window.getSelection()?.isCollapsed
    )
      return;
    const t = e.changedTouches[0];
    if (!t || t.identifier !== s.id) return;
    const dx = t.clientX - s.x,
      dy = t.clientY - s.y;
    if (
      Math.abs(dx) >= Math.max(58, Math.min(innerWidth * 0.16, 95)) &&
      Math.abs(dx) > 2.1 * Math.abs(dy)
    )
      changeDay(dx > 0 ? 1 : -1);
  },
  { passive: true },
);
function route() {
  const [day, requested] = location.hash.slice(1).split("/");
  const section =
    requested && /^[a-zA-Z0-9_-]+$/.test(requested) ? requested : 0;
  issue(day ? DATA.findIndex((d) => d.date === day) : 0, section);
}
function trim(items) {
  if (settings.demo) return items;
  const now = localDay();
  return items.filter(
    (a) =>
      a.date <= now && Date.parse(now) - Date.parse(a.date) < 30 * 86400000,
  );
}
async function refresh(force = false) {
  if (
    settings.demo ||
    !location.protocol.startsWith("http") ||
    (!force && DATA[0]?.date === localDay())
  )
    return;
  try {
    const u = new URL(location.href);
    u.hash = "";
    u.search = "?check=" + Date.now();
    const res = await fetch(u, {
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
    });
    if (!res.ok) return;
    const html = await res.text();
    const raw = html.match(
      /<script id="issues" type="application\/json">(.*?)<\/script>/,
    );
    if (!raw) return;
    const newer = trim(JSON.parse(raw[1]));
    if (newer.length && (!DATA.length || newer[0].date > DATA[0].date)) {
      DATA = newer;
      options();
      route();
    }
  } catch {}
}
DATA = trim(DATA);
options();
route();
refresh();
addEventListener("hashchange", route);
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) {
    if (
      active === 0 &&
      DATA[0]?.date !== localDay() &&
      !$(".late") &&
      arc.hidden
    )
      route();
    refresh();
  }
});
