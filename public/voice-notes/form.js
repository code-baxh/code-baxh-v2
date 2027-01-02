(function () {
  var form = document.getElementById("sample");
  if (!form) return;
  var msg = document.getElementById("msg");
  var button = form.querySelector("button");
  var label = button.textContent;

  // Some browsers cannot open every voice note format. In that case the length stays unknown.
  function seconds(file) {
    return new Promise(function (done) {
      var a = document.createElement("audio");
      var url = URL.createObjectURL(file);
      function end(n) { URL.revokeObjectURL(url); done(n); }
      a.onloadedmetadata = function () { end(isFinite(a.duration) ? a.duration : 0); };
      a.onerror = function () { end(0); };
      setTimeout(function () { end(0); }, 4000);
      a.preload = "metadata";
      a.src = url;
    });
  }

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    var file = form.elements.audio.files[0];
    if (file.size > 4 * 1024 * 1024) { msg.textContent = "That file is over 4 MB. Please send a shorter recording."; return; }
    button.disabled = true;
    button.textContent = "Sending...";
    msg.textContent = "";
    try {
      if ((await seconds(file)) > 125) { msg.textContent = "That recording is over 2 minutes. Please send a shorter one."; return; }
      var res = await fetch(form.action, { method: "POST", body: new FormData(form) });
      var out = await res.json();
      msg.textContent = out.message;
      if (out.ok) form.reset();
    } catch {
      msg.textContent = "Your recording was not sent. Check your connection and try again.";
    } finally {
      button.disabled = false;
      button.textContent = label;
    }
  });
})();
