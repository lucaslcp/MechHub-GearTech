// MechHub na web (GitHub Pages).
//
// O GitHub Pages só entrega arquivos; não roda Python. Este script carrega o
// Pyodide (Python no navegador), instala as bibliotecas, roda o MESMO pacote
// mechhub do servidor e mostra as telas num <iframe>. Cliques em links e envios
// de formulário dentro do iframe são entregues ao Flask por mechhub_web.request().
(function () {
  "use strict";

  var PREFIX = location.pathname.replace(/\/[^\/]*$/, "");   // ex.: "/MechHub-GearTech"
  var BASE = location.origin + PREFIX + "/";
  var frame = document.getElementById("app");
  var current = "/";        // caminho atual dentro do app (sem o PREFIX)
  var py = null;
  var handle = null;        // mechhub_web.request
  var bridge = null;        // módulo mechhub_web
  var busy = false;

  // ---------- Tela de carregamento ----------
  function step(name, state) {
    var li = document.querySelector('[data-step="' + name + '"]');
    if (li) li.className = state;
  }
  function fail(err) {
    console.error(err);
    var box = document.getElementById("error");
    box.style.display = "block";
    box.textContent = "Não foi possível abrir o MechHub neste navegador.\n" + String(err && err.message || err).slice(-600);
    var again = document.createElement("button");
    again.textContent = "Tentar de novo";
    again.onclick = function () { location.reload(); };
    box.appendChild(document.createElement("br"));
    box.appendChild(again);
    document.body.classList.add("failed");
  }
  function loadScript(src) {
    return new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = src; s.onload = resolve;
      s.onerror = function () { reject(new Error("Falha ao baixar " + src + ". Verifique a internet.")); };
      document.head.appendChild(s);
    });
  }
  // Guarda o cookie de login para não precisar entrar de novo ao recarregar.
  function storage(op, value) {
    try {
      if (op === "get") return localStorage.getItem("mechhub.session") || "";
      if (value) localStorage.setItem("mechhub.session", value); else localStorage.removeItem("mechhub.session");
    } catch (err) { /* navegação privada: só não lembra o login */ }
    return "";
  }
  function syncfs(populate) {
    return new Promise(function (resolve) {
      py.FS.syncfs(populate, function (err) { if (err) console.warn("IndexedDB:", err); resolve(); });
    });
  }

  async function boot() {
    var site = await (await fetch("site.json", { cache: "no-store" })).json();
    var indexURL = "https://cdn.jsdelivr.net/pyodide/v" + site.pyodide + "/full/";

    step("python", "doing");
    await loadScript(indexURL + "pyodide.js");
    py = await loadPyodide({ indexURL: indexURL });
    step("python", "done");

    step("libs", "doing");
    var wheels = site.wheels.map(function (w) { return BASE + "wheels/" + w; });
    await py.loadPackage(site.packages.concat(wheels), { messageCallback: function () {} });
    var zip = await (await fetch("app.zip?v=" + site.build)).arrayBuffer();
    py.unpackArchive(zip, "zip", { extractDir: "/app" });
    var bridgeCode = await (await fetch("mechhub_web.py?v=" + site.build)).text();
    py.FS.writeFile("/app/mechhub_web.py", bridgeCode);
    step("libs", "done");

    step("app", "doing");
    py.FS.mkdirTree("/data");
    py.FS.mount(py.FS.filesystems.IDBFS, {}, "/data");
    await syncfs(true);
    await py.runPythonAsync("import sys; sys.path.insert(0, '/app'); import mechhub_web");
    bridge = py.pyimport("mechhub_web");
    handle = bridge.request;
    var saved = storage("get");
    if (saved) bridge.set_session(saved, BASE);
    await syncfs(false);
    step("app", "done");

    var start = location.hash.replace(/^#/, "") || (saved ? "/" : "/login");
    await go("GET", urlFor(start), null, { replace: true });
    document.body.classList.add("ready");
  }

  // ---------- Navegação dentro do app ----------
  function appURL() { return location.origin + PREFIX + current; }
  function urlFor(path) { return new URL(location.origin + PREFIX + (path.charAt(0) === "/" ? path : "/" + path)); }

  function toAppPath(url) {
    var path = url.pathname;
    if (PREFIX && path.indexOf(PREFIX) === 0) path = path.slice(PREFIX.length);
    return path || "/";
  }

  async function go(method, url, body, opts) {
    opts = opts || {};
    if (busy) return;
    busy = true;
    document.body.classList.add("busy");
    await new Promise(function (r) { setTimeout(r, 30); });   // deixa a barra aparecer
    try {
      var path = toAppPath(url);
      var query = url.search.replace(/^\?/, "");
      var res = handle(method, path, query, body || "", body ? "application/x-www-form-urlencoded" : "", BASE);
      var out = res.toJs({ dict_converter: Object.fromEntries });
      res.destroy();
      if (method !== "GET") await syncfs(false);
      storage("set", bridge.get_session(BASE));

      var isFile = /attachment/i.test(out.disposition) || !/^text\/html/.test(out.mimetype);
      if (isFile) { download(out); return; }

      current = out.final;
      var state = { path: current };
      if (opts.replace) history.replaceState(state, "", "#" + current);
      else if (!opts.fromHistory) history.pushState(state, "", "#" + current);
      else if (location.hash !== "#" + current) history.replaceState(state, "", "#" + current);
      render(new TextDecoder().decode(out.body), url.hash.replace(/^#/, ""));
    } catch (err) {
      console.error(err);
      alert("Erro ao processar a página:\n" + String(err && err.message || err).slice(-400));
    } finally {
      busy = false;
      document.body.classList.remove("busy");
    }
  }

  function download(out) {
    var match = /filename="?([^";]+)"?/i.exec(out.disposition || "");
    var blob = new Blob([out.body], { type: out.mimetype || "application/octet-stream" });
    var link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = match ? match[1] : "arquivo";
    document.body.appendChild(link);
    link.click();
    setTimeout(function () { URL.revokeObjectURL(link.href); link.remove(); }, 2000);
  }

  function render(html, hash) {
    // O script injetado liga os cliques e formulários do iframe a esta página
    // antes que qualquer outro script do MechHub rode.
    var hook = "<script>parent.MechHubWeb.attach(window)<\/script>";
    html = /<head[^>]*>/i.test(html) ? html.replace(/<head[^>]*>/i, function (m) { return m + hook; }) : hook + html;
    frame.onload = function () {
      var doc = frame.contentDocument;
      document.title = doc.title || "MechHub";
      if (hash) scrollToId(doc, hash);
    };
    frame.srcdoc = html;
  }

  function scrollToId(doc, id) {
    var el = id && doc.getElementById(decodeURIComponent(id));
    if (el) el.scrollIntoView({ block: "start" });
    else if (!id) doc.defaultView.scrollTo(0, 0);
  }

  function attach(win) {
    var doc = win.document;

    doc.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest && e.target.closest("a[href]");
      if (!a) return;
      var raw = a.getAttribute("href");
      if (/^(mailto:|tel:|javascript:)/i.test(raw)) return;
      e.preventDefault();
      if (raw.charAt(0) === "#") { scrollToId(doc, raw.slice(1)); return; }
      var url = new URL(raw, appURL());
      var inside = url.origin === location.origin && (url.pathname + "/").indexOf(PREFIX + "/") === 0;
      if (!inside || /^\/(static|vendor)\//.test(toAppPath(url))) { window.open(url.href, "_blank", "noopener"); return; }
      if (toAppPath(url) === current.split("?")[0] && url.search === "" && url.hash) {
        scrollToId(doc, url.hash.slice(1));
        return;
      }
      go("GET", url);
    });

    doc.addEventListener("submit", function (e) {
      if (e.defaultPrevented) return;
      e.preventDefault();
      var form = e.target;
      var submitter = e.submitter || null;
      var method = ((submitter && submitter.getAttribute("formmethod")) || form.getAttribute("method") || "GET").toUpperCase();
      var action = (submitter && submitter.getAttribute("formaction")) || form.getAttribute("action") || "";
      var url = new URL(action, appURL());
      var data;
      try { data = new FormData(form, submitter); } catch (err) { data = new FormData(form); }
      if (submitter && submitter.name && !data.has(submitter.name)) data.append(submitter.name, submitter.value);
      var params = new URLSearchParams(data).toString();
      if (method === "GET") { url.search = params; go("GET", url); }
      else go("POST", url, params);
    });
  }

  window.addEventListener("popstate", function (e) {
    if (!handle) return;
    var path = (e.state && e.state.path) || location.hash.replace(/^#/, "") || "/";
    go("GET", urlFor(path), null, { fromHistory: true });
  });

  window.MechHubWeb = { attach: attach };
  boot().catch(fail);
})();
