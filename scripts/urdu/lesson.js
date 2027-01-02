// First lesson: a few screens of teaching, then nine words to read.
const stage = document.getElementById("stage"), bar = document.querySelector("#bar i");
const ur = (s, cls = "") => `<span class="ur ${cls}" lang="ur">${s}</span>`;
const LETTERS = [["ا", "alif", "a or aa"], ["آ", "alif with a wave", "aa at the start of a word"], ["ب", "be", "b: one dot below"], ["پ", "pe", "p: three dots below"], ["ت", "te", "t: two dots above"]];
const screens = [
  () => `<h2>You already know these words</h2><p>In ten minutes you will read nine Urdu words that you have heard all your life. You only need four letters.</p>`,
  () => `<h2>Meet the letters</h2><div class="letters">${LETTERS.map(([l, n, s]) => `<div>${ur(l)}<b>${n}</b><small>${s}</small></div>`).join("")}</div><p style="margin-top:14px">Be, pe and te have the same body. Only the dots change.</p>`,
  () => `<h2>Three rules</h2><ol><li>Read from right to left.</li><li>Letters join to the next letter and change shape a little. Be looks like ${ur("بـ", "mid")} at the start of a word and ${ur("ـب", "mid")} at the end.</li><li>Alif never joins to the letter after it.</li></ol><p>Short vowels are usually not written. You supply them because you know the word.</p>`,
  () => `<h2>Build a word</h2><p>${ur("ب", "mid")} + ${ur("ا", "mid")} + ${ur("ت", "mid")} = ${ur("بات", "mid")}</p><p>b + aa + t = <strong>baat</strong>.</p><p>${ur("آ", "mid")} + ${ur("پ", "mid")} = ${ur("آپ", "mid")}</p><p>aa + p = <strong>aap</strong>.</p><p>Now read the next nine words yourself.</p>`,
];
let step = 0, score = 0;
const order = WORDS.map((_, i) => i);
const total = screens.length + WORDS.length;
function next() { step++; draw(); }
function draw() {
  bar.style.width = (100 * step) / total + "%";
  if (step < screens.length) {
    stage.innerHTML = screens[step]() + `<p><button id="go">${step ? "Next" : "Start"}</button></p>`;
    document.getElementById("go").onclick = next;
  } else if (step < total) {
    const i = order[step - screens.length], [word, roman, meaning] = WORDS[i];
    // Two wrong answers, taken from the other words.
    const others = order.filter((k) => k !== i).sort((a, b) => ((a * 7 + i * 3) % 5) - ((b * 7 + i * 3) % 5)).slice(0, 2);
    const opts = [i, ...others].sort((a, b) => ((a + i) % 3) - ((b + i) % 3));
    stage.innerHTML = `<p>Word ${step - screens.length + 1} of ${WORDS.length}. Which word is this?</p>${ur(word, "big")}<div class="opts">${opts.map((k) => `<button data-k="${k}">${WORDS[k][1]}</button>`).join("")}</div><p id="say"></p><p><button id="go" hidden>Next</button></p>`;
    stage.querySelectorAll(".opts button").forEach((b) => (b.onclick = () => {
      const right = Number(b.dataset.k) === i;
      if (right) score++;
      stage.querySelectorAll(".opts button").forEach((o) => { o.disabled = true; if (Number(o.dataset.k) === i) o.classList.add("right"); });
      if (!right) b.classList.add("wrong");
      document.getElementById("say").textContent = (right ? "Yes. " : "Not this one. ") + `It says "${roman}": ${meaning}.`;
      const go = document.getElementById("go"); go.hidden = false; go.onclick = next; go.focus();
    }));
  } else {
    stage.innerHTML = `<h2>You read ${score} of ${WORDS.length} words</h2><p>${WORDS.map(([w]) => ur(w, "mid")).join(" &nbsp; ")}</p><p>These are real Urdu words in the same script as books and newspapers.</p><p><a class="btn" href="/urdu/#join-us">Tell me when more lessons open</a></p><p><button id="again" style="background:#fff;color:inherit">Do the lesson again</button></p>`;
    document.getElementById("again").onclick = () => { step = 0; score = 0; draw(); };
  }
}
draw();
