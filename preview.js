"use strict";

const find = selector => document.querySelector(selector);
const phrase = find("#phrase");
const size = find("#size");
const spacing = find("#spacing");
const specimens = find("#specimens");
const lines = [...specimens.querySelectorAll(".txt")];
const names = [...specimens.querySelectorAll("h2")].map(title => title.firstChild.textContent);
const guide = find("#guide");
const examples = [
  phrase.defaultValue, "물결 따라 걷다", "겹겹이 쌓인 빛", "종이 위의 산책",
  "을지로의 새벽", "반으로 접힌 달", "Seoul 2026", "안녕, 서울!", "가나다라마바사"
];

// Shared character map of the three 2.000 web fonts.
const supported = /^[\u0020-\u007e\u00a0£¥©®·×÷\u1100-\u1112\u115f-\u1175\u11a8-\u11c2–—‘’“”•‥…※₩€™←-↓−■□▲△▼▽○●★☆♡♥\u3000-。\u3008-\u3011〜ㄱ-\u3164ㆍ가-힣～￦]$/u;
let example = 0;
let automaticSize = true;

function renderText() {
  // Keep the original input and IME selection intact when composing Hangul.
  const text = phrase.value.normalize("NFC");
  const blank = !text.trim();
  lines.forEach((line, i) => { line.textContent = blank ? names[i] : text; });
  find("#clear").disabled = !phrase.value;
  const missing = [...new Set([...text].filter(c => !supported.test(c)))];
  find("#warning").textContent = missing.length
    ? "다른 글꼴로 표시될 수 있는 문자 · " + missing.slice(0, 8).join(" ") + (missing.length > 8 ? " …" : "")
    : "";
}

function renderSettings() {
  for (const [control, output, unit] of [[size, "#sz", "px"], [spacing, "#gap", "%"]]) {
    const percent = 100 * (control.valueAsNumber - control.min) / (control.max - control.min);
    control.style.setProperty("--filled", percent + "%");
    const value = control.value + unit;
    find(output).value = value;
    control.setAttribute("aria-valuetext", value);
  }
  specimens.style.setProperty("--size", size.value + "px");
  specimens.style.setProperty("--spacing", spacing.valueAsNumber / 100 + "em");
}

function fitDefault() {
  if (!automaticSize) return;
  // Seven Hangul syllables and two spaces occupy 7.09 em. Leave a small margin.
  size.value = Math.min(174, Math.floor(lines[0].clientWidth / 7.25));
  renderSettings();
}

function choose(group, value) {
  document.querySelectorAll("[data-" + group + "]").forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset[group] === value));
  });
  if (group === "align") specimens.style.setProperty("--align", value);
  if (group === "theme") specimens.dataset.paper = value;
}

phrase.addEventListener("input", renderText);
phrase.addEventListener("compositionend", renderText);
find("#clear").addEventListener("click", () => {
  phrase.value = "";
  renderText();
  phrase.focus();
});
find("#shuffle").addEventListener("click", () => {
  example = (example + 1) % examples.length;
  phrase.value = examples[example];
  renderText();
});
size.addEventListener("input", () => {
  automaticSize = false;
  renderSettings();
});
spacing.addEventListener("input", renderSettings);
for (const group of ["align", "theme"]) {
  document.querySelectorAll("[data-" + group + "]").forEach(button => {
    button.addEventListener("click", () => choose(group, button.dataset[group]));
  });
}
find("#reset").addEventListener("click", () => {
  example = 0;
  phrase.value = phrase.defaultValue;
  automaticSize = true;
  spacing.value = spacing.defaultValue;
  choose("align", "left");
  choose("theme", "white");
  renderText();
  fitDefault();
});
find("#about").addEventListener("click", () => guide.showModal());
guide.addEventListener("click", event => {
  if (event.target === guide) guide.close();
});

renderText();
fitDefault();
window.addEventListener("resize", fitDefault);
Promise.all(["Seoul Ripple", "Seoul Layers", "Seoul Pleat"].map(family =>
  document.fonts.load('48px "' + family + '"', "서울")
)).catch(() => {
  find("#font-error").textContent = "일부 글꼴을 불러오지 못했습니다. 연결을 확인하고 새로고침해 주세요.";
});
