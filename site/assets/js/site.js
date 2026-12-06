/* =====================================================================
   ARCHITALIA DESIGN — site.js
   ===================================================================== */
(function () {
  "use strict";
  var root = document.documentElement;
  root.classList.remove("no-js");
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var BASE = root.getAttribute("data-root") || "";
  var REDUCED = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var RTL = root.dir === "rtl";

  /* ---------------- Header ---------------- */
  var header = $(".header");
  var hero = $(".hero");
  function onScroll() {
    var limit = hero ? Math.max(60, hero.offsetHeight * 0.6) : 30;
    var wrap = $("#heroWrap");
    if (wrap) limit = Math.max(limit, wrap.offsetHeight - window.innerHeight * 0.4);
    header.classList.toggle("solid", window.scrollY > limit);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  /* ---------------- Mobil menü ---------------- */
  var burger = $(".burger");
  if (burger) {
    burger.addEventListener("click", function () {
      var open = root.classList.toggle("menu-open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
      document.body.style.overflow = open ? "hidden" : "";
    });
    $$(".mmenu a").forEach(function (a) {
      a.addEventListener("click", function () {
        root.classList.remove("menu-open");
        burger.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
      });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && root.classList.contains("menu-open")) burger.click();
    });
  }

  /* ---------------- Dil değiştirince aynı yerde kal ---------------- */
  $$("a[data-lang-link]").forEach(function (a) {
    a.addEventListener("click", function () {
      if (location.hash) a.href = a.href.split("#")[0] + location.hash;
    });
  });

  /* ---------------- Görünme animasyonları ---------------- */
  if ("IntersectionObserver" in window && !REDUCED) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    $$(".rv, .step").forEach(function (el) { io.observe(el); });
  } else {
    $$(".rv, .step").forEach(function (el) { el.classList.add("in"); });
  }

  /* ---------------- Proje filtreleri ---------------- */
  var grid = $("[data-pgrid]");
  if (grid) {
    var fCat = "all", fStatus = "all";
    var cards = $$("[data-cat]", grid);
    var empty = $("[data-filter-empty]");
    function applyFilter() {
      var shown = 0;
      cards.forEach(function (c) {
        var ok = (fCat === "all" || c.dataset.cat === fCat) && (fStatus === "all" || c.dataset.status === fStatus);
        c.hidden = !ok; if (ok) shown++;
      });
      if (empty) empty.hidden = shown > 0 || cards.length === 0;
    }
    $$("[data-filter-cat] button").forEach(function (b) {
      b.addEventListener("click", function () {
        fCat = b.dataset.value;
        $$("[data-filter-cat] button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        applyFilter();
      });
    });
    $$("[data-filter-status] button").forEach(function (b) {
      b.addEventListener("click", function () {
        fStatus = b.dataset.value;
        $$("[data-filter-status] button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        applyFilter();
      });
    });
    var hashCat = (location.hash || "").replace("#", "");
    var hb = $('[data-filter-cat] button[data-value="' + hashCat + '"]');
    if (hb) hb.click();
  }


  /* ---------------- Portfolyo galerisi ---------------- */
  var pfItems = $$(".pf-item"), pfCats = $$("[data-pf-cat]");
  if (pfItems.length) {
    if ("IntersectionObserver" in window && !REDUCED) {
      var pio = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          en.target.classList.add("in");
          $$(".pf-item", en.target).forEach(function (x) { x.classList.add("in"); });
          pio.unobserve(en.target);
        });
      }, { rootMargin: "0px 0px -10% 0px", threshold: 0.05 });
      /* Kırpılmış (clip-path) öğeler gözlemciyi tetiklemediği için satırlar izlenir */
      $$(".pf-row").forEach(function (el) { pio.observe(el); });
      $$(".pf-head").forEach(function (el) { pio.observe(el); });
    } else {
      pfItems.concat($$(".pf-head")).forEach(function (el) { el.classList.add("in"); });
    }

    /* Hafif paralaks: yalnızca ekrandaki görseller, transform ile */
    if (!REDUCED && window.matchMedia("(hover:hover) and (pointer:fine)").matches) {
      var vis = new Set(), ticking = false;
      var vio = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) vis.add(en.target); else vis.delete(en.target); });
        req();
      });
      $$(".pf-row").forEach(function (el) { vio.observe(el); });
      function upd() {
        ticking = false;
        var vh = window.innerHeight;
        vis.forEach(function (row) { $$(".pf-item", row).forEach(function (el) {
          var r = el.getBoundingClientRect();
          var p = (r.top + r.height / 2 - vh / 2) / (vh / 2 + r.height / 2);
          if (p < -1) p = -1; if (p > 1) p = 1;
          el.firstChild.style.setProperty("--py", (-p * r.height * 0.06).toFixed(1) + "px");
        }); });
      }
      function req() { if (!ticking) { ticking = true; requestAnimationFrame(upd); } }
      window.addEventListener("scroll", req, { passive: true });
      window.addEventListener("resize", req);
    }

    /* Kategori + durum filtresi */
    var pfBtns = $$("[data-pf-filter] button"), stBtns = $$("[data-pf-status] button");
    var pfList = $(".pf-list"), pfEmpty = $("[data-pf-empty]");
    var fC = "all", fS = "all";
    function centerChip(group) {
      var on = $('button[aria-pressed="true"]', group);
      if (on && group.scrollTo) group.scrollTo({ left: on.offsetLeft - group.clientWidth / 2 + on.clientWidth / 2, behavior: REDUCED ? "auto" : "smooth" });
    }
    function pfApply(scroll) {
      pfBtns.forEach(function (x) { x.setAttribute("aria-pressed", x.dataset.value === fC ? "true" : "false"); });
      stBtns.forEach(function (x) { x.setAttribute("aria-pressed", x.dataset.value === fS ? "true" : "false"); });
      $$("[data-pf-filter],[data-pf-status]").forEach(centerChip);
      pfList.classList.toggle("pf-flat", fS !== "all");
      var shown = 0;
      pfCats.forEach(function (c) {
        var n = 0;
        $$(".pf-item", c).forEach(function (it) {
          var ok = fS === "all" || it.dataset.status === fS;
          it.hidden = !ok; if (ok) n++;
        });
        var ok = (fC === "all" || c.dataset.pfCat === fC) && n > 0;
        if (ok) {
          shown++;
          c.hidden = false;
          $$(".pf-item", c).forEach(function (it) { it.classList.add("in"); });
          requestAnimationFrame(function () { requestAnimationFrame(function () { c.classList.remove("pf-out"); }); });
        } else if (!c.hidden) {
          c.classList.add("pf-out");
          setTimeout(function () { if (c.classList.contains("pf-out")) c.hidden = true; }, REDUCED ? 0 : 450);
        }
      });
      if (pfEmpty) pfEmpty.hidden = shown > 0;
      if (scroll) {
        setTimeout(function () {
          var y = pfList.getBoundingClientRect().top + window.pageYOffset - 190;
          if (window.pageYOffset > y + 10 || fC !== "all") window.scrollTo({ top: y, behavior: REDUCED ? "auto" : "smooth" });
        }, REDUCED ? 0 : 470);
      }
    }
    pfBtns.forEach(function (b) { b.addEventListener("click", function () { fC = b.dataset.value; pfApply(true); }); });
    stBtns.forEach(function (b) { b.addEventListener("click", function () { fS = b.dataset.value; pfApply(true); }); });
    var pfHash = (location.hash || "").replace("#", "");
    if (pfHash && $('[data-pf-filter] button[data-value="' + pfHash + '"]')) {
      fC = pfHash; pfApply(false);
      setTimeout(function () { var t = document.getElementById(pfHash); if (t) t.scrollIntoView(); }, 60);
    }
  }

  /* ---------------- Tam ekran galeri ---------------- */
  var gl = $$("[data-lightbox]");
  if (gl.length) {
    var lb = document.createElement("div");
    lb.className = "lb"; lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true");
    lb.innerHTML = '<img alt=""><button class="lb__close" aria-label="Close"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
      '<button class="lb__prev" aria-label="Previous"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M15 5l-7 7 7 7"/></svg></button>' +
      '<button class="lb__next" aria-label="Next"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M9 5l7 7-7 7"/></svg></button><div class="lb__count" dir="ltr"></div>';
    document.body.appendChild(lb);
    var cap = document.createElement("div"); cap.className = "lb__cap"; lb.appendChild(cap);
    var lbImg = $("img", lb), idx = 0, last = null, list = gl;
    lbImg.addEventListener("load", function () { lbImg.classList.remove("lb-loading"); });
    function show(i) {
      idx = (i + list.length) % list.length;
      var el = list[idx], href = el.getAttribute("href");
      if (lbImg.getAttribute("src") !== href) { lbImg.classList.add("lb-loading"); lbImg.src = href; }
      lbImg.alt = ($("img", el) || {}).alt || "";
      $(".lb__count", lb).textContent = (idx + 1) + " / " + list.length;
      cap.textContent = el.dataset.caption ? el.dataset.caption.split(" · ")[0] : "";
      var nx = list[(idx + 1) % list.length]; if (nx) { var pre = new Image(); pre.src = nx.getAttribute("href"); }
    }
    function open(i) {
      last = document.activeElement;
      var g = gl[i].getAttribute("data-lightbox");
      list = gl.filter(function (x) { return x.getAttribute("data-lightbox") === g && !x.closest("[hidden]"); });
      show(list.indexOf(gl[i])); lb.classList.add("open"); document.body.style.overflow = "hidden"; $(".lb__close", lb).focus();
    }
    function close() { lb.classList.remove("open"); document.body.style.overflow = ""; if (last) last.focus(); }
    gl.forEach(function (a, i) { a.addEventListener("click", function (e) { e.preventDefault(); open(i); }); });
    $(".lb__close", lb).addEventListener("click", close);
    $(".lb__prev", lb).addEventListener("click", function () { show(idx + (RTL ? 1 : -1)); });
    $(".lb__next", lb).addEventListener("click", function () { show(idx + (RTL ? -1 : 1)); });
    lb.addEventListener("click", function (e) { if (e.target === lb) close(); });
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowRight") show(idx + (RTL ? -1 : 1));
      if (e.key === "ArrowLeft") show(idx + (RTL ? 1 : -1));
    });
    var tx = null;
    lb.addEventListener("touchstart", function (e) { tx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (tx === null) return; var dx = e.changedTouches[0].clientX - tx; tx = null;
      if (Math.abs(dx) > 50) show(idx + ((dx < 0) !== RTL ? 1 : -1));
    });
  }

  /* ---------------- İletişim: sekmeler + form ---------------- */
  var tabs = $$("[role=tab]");
  if (tabs.length) {
    function selectTab(t) {
      tabs.forEach(function (x) {
        var on = x === t;
        x.setAttribute("aria-selected", on ? "true" : "false");
        x.tabIndex = on ? 0 : -1;
        var p = document.getElementById(x.getAttribute("aria-controls"));
        if (p) p.hidden = !on;
      });
    }
    tabs.forEach(function (t) { t.addEventListener("click", function () { selectTab(t); }); });
    var params = new URLSearchParams(location.search);
    if (params.get("form") === "quick") selectTab(tabs[1]);
    var pkg = params.get("package"), svc = params.get("service"), type = params.get("type");
    var sel = $("#pr-service");
    if (sel && (pkg || svc || type)) {
      var want = pkg || svc || type;
      $$("option", sel).forEach(function (o) { if (o.dataset.key === want) sel.value = o.value; });
    }
  }
  $$("form[data-validate]").forEach(function (form) {
    var msg = $(".form-msg", form);
    var MAX = 8 * 1024 * 1024;
    form.addEventListener("submit", function (e) {
      var bad = null;
      $$(".field", form).forEach(function (f) { f.classList.remove("err"); });
      $$("[required]", form).forEach(function (el) {
        var v = el.type === "checkbox" ? el.checked : String(el.value || "").trim();
        var ok = !!v && (el.type !== "email" || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value));
        if (!ok) { var f = el.closest(".field"); if (f) f.classList.add("err"); if (!bad) bad = el; }
      });
      var file = $("input[type=file]", form);
      if (file && file.files && file.files[0] && file.files[0].size > MAX) {
        bad = bad || file; file.closest(".field").classList.add("err");
        msg.textContent = form.dataset.msgSize; e.preventDefault(); file.focus(); return;
      }
      if (bad) { e.preventDefault(); msg.textContent = form.dataset.msgRequired; bad.focus(); return; }
      msg.textContent = "";
      var btn = $("button[type=submit]", form); if (btn) { btn.disabled = true; btn.style.opacity = ".6"; }
    });
  });

  /* ================= HERO: kaydırmalı kare dizisi =================
   * Akıcılık için:
   *  - Tüm kareler kullanılır; masaüstü 1080p, mobil 720p set baştan seçilir (kaydırma ortasında değişmez).
   *  - Kareler blob olarak indirilir ve mevcut karenin çevresi createImageBitmap ile ana iş parçacığı
   *    dışında önceden çözülür; çizim sırasında çözme (decode) beklenmez.
   *  - Netlik henüz yetişmediyse anında küçük ön izleme karesi (480px) çizilir, keskin kare gelince yenilenir.
   *  - Bellek sınırlı tutulur: yalnızca çevredeki keskin kareler bellekte kalır.
   */
  var canvas = $("#seq");
  if (!canvas) return;

  var CFG = JSON.parse(canvas.getAttribute("data-seq"));
  var NUMS = CFG.nums, COUNT = NUMS.length;
  var IS_MOBILE = window.matchMedia("(max-width: 768px)").matches;
  var BIG = window.matchMedia("(min-width: 900px)").matches && !window.matchMedia("(pointer: coarse)").matches;
  // Masaüstü: yatay 1080p. Dikey tutulan telefon/tablet: dikey video. Yatay telefon: yatay mobil set.
  // Set sayfa açılışında bir kez seçilir; kaydırma ortasında değişmez.
  var PORTRAIT_SEQ = !BIG && window.innerHeight > window.innerWidth;
  var SET = BIG ? "hd" : (PORTRAIT_SEQ ? "v" : "m");
  var HAS_GSAP = typeof window.gsap !== "undefined" && typeof window.ScrollTrigger !== "undefined";
  var MODE = REDUCED ? "static" : (HAS_GSAP ? "gsap" : "native");
  var SCROLL_VH = IS_MOBILE ? 2.8 : 3.6;
  var CAN_BITMAP = ("createImageBitmap" in window) && ("fetch" in window) && location.protocol !== "file:";
  var RADIUS = BIG ? 14 : 10;          // keskin kare penceresi (± kare)
  var KEEP = RADIUS + 8;               // bu mesafenin dışındaki keskin kareler bellekten atılır
  var ctx = canvas.getContext("2d", { alpha: false });
  if (MODE === "static") root.classList.add("reduced");
  if (MODE === "native") root.classList.add("native");
  var pad3 = function (n) { return String(n).padStart(3, "0"); };
  var SEQV = CFG.v ? "?v=" + CFG.v : "";
  var srcOf = function (set, i) { return BASE + "assets/seq/" + set + "/" + pad3(NUMS[i]) + ".webp" + SEQV; };

  // küçük ön izleme kareleri tek tek değil, karo (sprite) görsellerinde tutulur
  var TH = PORTRAIT_SEQ ? (CFG.thumbV || { per: 48, cols: 12, w: 270, h: 480 }) : (CFG.thumb || { per: 48, cols: 8, w: 480, h: 270 });
  var TH_DIR = PORTRAIT_SEQ ? "tv" : "t";
  var SHEETS = Math.ceil(COUNT / TH.per), sheetImg = new Array(SHEETS), sheetOk = new Array(SHEETS);
  var thumbOk = function (i) { return !!sheetOk[Math.floor(i / TH.per)]; };
  var thumbSrc = function (i) {
    var s = Math.floor(i / TH.per), k = i % TH.per;
    return { img: sheetImg[s], sx: (k % TH.cols) * TH.w, sy: Math.floor(k / TH.cols) * TH.h, sw: TH.w, sh: TH.h };
  };
  var blobs = new Array(COUNT), sharp = {}, sharpImgs = new Array(COUNT);
  var current = -1, want = 0, shownSharp = false, dir = 1;

  /* ---- Ölçeklendirme: oran korunur, en fazla MAX_CROP kırpılır, kalan alan bulanık dolgu ---- */
  var MAX_CROP_DESKTOP = 0.08, MAX_CROP_MOBILE = 0.18, FOCUS_Y_PORTRAIT = 0.40;
  var blurCv = document.createElement("canvas"), blurCx = blurCv.getContext("2d");
  var layout = null;
  function computeLayout(iw, ih) {
    var cw = canvas.width, ch = canvas.height;
    var portrait = canvas.clientHeight > canvas.clientWidth;
    var maxCrop = (IS_MOBILE || portrait) ? MAX_CROP_MOBILE : MAX_CROP_DESKTOP;
    var contain = Math.min(cw / iw, ch / ih), cover = Math.max(cw / iw, ch / ih);
    var s = Math.min(cover, contain / (1 - maxCrop));
    var dw = iw * s, dh = ih * s, dx = (cw - dw) / 2;
    var dy = (ch - dh) * (portrait && dh < ch ? FOCUS_Y_PORTRAIT : 0.5);
    if (dh < ch) dy = Math.max(0, Math.min(ch - dh, dy));
    return { cw: cw, ch: ch, dx: dx, dy: dy, dw: dw, dh: dh, bands: (dw < cw - 0.5 || dh < ch - 0.5), aspect: iw / ih };
  }
  function nearestThumb(i) {
    if (thumbOk(i)) return i;
    for (var d = 1; d < COUNT; d++) {
      if (i - d >= 0 && thumbOk(i - d)) return i - d;
      if (i + d < COUNT && thumbOk(i + d)) return i + d;
    }
    return -1;
  }
  function getSharp(i) { return CAN_BITMAP ? sharp[i] : (sharpImgs[i] && sharpImgs[i].ok ? sharpImgs[i] : null); }

  var rStat = { n: 0, ms: 0, max: 0 };
  function render(i, force) {
    var t0 = performance.now();
    drawFrame(i, force);
    var dt = performance.now() - t0; rStat.n++; rStat.ms += dt; if (dt > rStat.max) rStat.max = dt;
  }
  function drawFrame(i, force) {
    i = Math.max(0, Math.min(COUNT - 1, Math.round(i)));
    var hi = getSharp(i);
    if (i === current && !force && (shownSharp || !hi)) return;
    var src, isSharp = !!hi;
    if (hi) src = { img: hi, sx: 0, sy: 0, sw: hi.naturalWidth || hi.width, sh: hi.naturalHeight || hi.height };
    else { var k = nearestThumb(i); if (k < 0) return; src = thumbSrc(k); }
    current = i; shownSharp = isSharp;
    var iw = src.sw, ih = src.sh;
    if (!layout || Math.abs(layout.aspect - iw / ih) > 0.001 || layout.cw !== canvas.width || layout.ch !== canvas.height) layout = computeLayout(iw, ih);
    var L = layout;
    if (L.bands) {
      var t = thumbOk(i) ? thumbSrc(i) : src;
      var bw = 48, bh = Math.max(1, Math.round(48 * L.ch / L.cw));
      if (blurCv.width !== bw || blurCv.height !== bh) { blurCv.width = bw; blurCv.height = bh; }
      var bs = Math.max(bw / t.sw, bh / t.sh);
      blurCx.drawImage(t.img, t.sx, t.sy, t.sw, t.sh, (bw - t.sw * bs) / 2, (bh - t.sh * bs) / 2, t.sw * bs, t.sh * bs);
      ctx.drawImage(blurCv, 0, 0, L.cw, L.ch);
      ctx.fillStyle = "rgba(20,20,20,.55)"; ctx.fillRect(0, 0, L.cw, L.ch);
    }
    ctx.drawImage(src.img, src.sx, src.sy, src.sw, src.sh, L.dx, L.dy, L.dw, L.dh);
    if (L.bands) {
      var g, f;
      if (L.dh < L.ch - 0.5) {
        f = L.dh * 0.08;
        g = ctx.createLinearGradient(0, L.dy, 0, L.dy + f); g.addColorStop(0, "rgba(20,20,20,.6)"); g.addColorStop(1, "rgba(20,20,20,0)");
        ctx.fillStyle = g; ctx.fillRect(L.dx, L.dy, L.dw, f);
        g = ctx.createLinearGradient(0, L.dy + L.dh, 0, L.dy + L.dh - f); g.addColorStop(0, "rgba(20,20,20,.6)"); g.addColorStop(1, "rgba(20,20,20,0)");
        ctx.fillStyle = g; ctx.fillRect(L.dx, L.dy + L.dh - f, L.dw, f);
      }
      if (L.dw < L.cw - 0.5) {
        f = L.dw * 0.06;
        g = ctx.createLinearGradient(L.dx, 0, L.dx + f, 0); g.addColorStop(0, "rgba(20,20,20,.6)"); g.addColorStop(1, "rgba(20,20,20,0)");
        ctx.fillStyle = g; ctx.fillRect(L.dx, L.dy, f, L.dh);
        g = ctx.createLinearGradient(L.dx + L.dw, 0, L.dx + L.dw - f, 0); g.addColorStop(0, "rgba(20,20,20,.6)"); g.addColorStop(1, "rgba(20,20,20,0)");
        ctx.fillStyle = g; ctx.fillRect(L.dx + L.dw - f, L.dy, f, L.dh);
      }
    }
    var fn = $("#frameNow"); if (fn) fn.textContent = pad3(NUMS[i]);
  }

  /* Canvas çözünürlüğü: gerçek boyutla eşleşir; çok yoğun ekranlarda piksel sayısı sınırlanır */
  function sizeCanvas() {
    var r = canvas.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    var maxPx = BIG ? 4.2e6 : 2.2e6;
    var dpr = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(maxPx / (r.width * r.height)));
    dpr = Math.max(dpr, 1);
    var w = Math.round(r.width * dpr), h = Math.round(r.height * dpr);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; layout = null; }
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
    render(current < 0 ? want : current, true);
  }
  var qd = false;
  function queueSize() { if (qd) return; qd = true; requestAnimationFrame(function () { qd = false; sizeCanvas(); }); }
  if ("ResizeObserver" in window) new ResizeObserver(queueSize).observe(canvas);
  window.addEventListener("resize", queueSize);
  window.addEventListener("orientationchange", function () { setTimeout(queueSize, 300); });

  /* ---- Keskin kare penceresi (önceden çözme + bellek sınırı) ---- */
  var decoding = 0, MAX_DECODE = 2;
  function pumpDecode() {
    if (!CAN_BITMAP) return;
    // uzak kareleri bellekten at
    for (var key in sharp) {
      var n = +key;
      if (Math.abs(n - want) > KEEP) { try { sharp[key].close(); } catch (e) {} delete sharp[key]; }
    }
    while (decoding < MAX_DECODE) {
      var pick = -1;
      for (var d = 0; d <= RADIUS && pick < 0; d++) {
        var a = want + d * dir, b = want - d * dir;
        if (a >= 0 && a < COUNT && blobs[a] && !sharp[a] && !blobs[a].busy) pick = a;
        else if (d > 0 && d <= RADIUS / 2 && b >= 0 && b < COUNT && blobs[b] && !sharp[b] && !blobs[b].busy) pick = b;
      }
      if (pick < 0) return;
      decoding++;
      (function (i) {
        blobs[i].busy = true;
        createImageBitmap(blobs[i].blob).then(function (bmp) {
          blobs[i].busy = false; decoding--;
          if (Math.abs(i - want) > KEEP) { try { bmp.close(); } catch (e) {} }
          else { sharp[i] = bmp; if (i === current && !shownSharp) render(i, true); }
          pumpDecode();
        }, function () { blobs[i].busy = false; decoding--; pumpDecode(); });
      })(pick);
    }
  }
  function setWant(f) {
    var n = Math.max(0, Math.min(COUNT - 1, Math.round(f)));
    if (n !== want) { dir = n > want ? 1 : -1; want = n; pumpDecode(); }
    render(f);
  }

  /* ---- Yükleme: önce küçük kareler + başlangıç penceresi, sonra kalan keskin kareler arka planda ---- */
  var pctEl = $("#pct"), barEl = $("#bar"), finished = false;
  var needThumbs = MODE === "static" ? 0 : COUNT, gotThumbs = 0;
  var startWindow = MODE === "static" ? [COUNT - 1] : (function () { var a = []; for (var i = 0; i <= Math.min(COUNT - 1, RADIUS); i++) a.push(i); return a; })();
  var gotStart = 0;
  function progress() {
    var total = needThumbs + startWindow.length, done = gotThumbs + gotStart;
    var p = total ? Math.round(done / total * 100) : 100;
    if (pctEl) pctEl.textContent = p;
    if (barEl) barEl.style.transform = "scaleX(" + (p / 100) + ")";
    if (done >= total) finish();
  }
  if (MODE === "static") want = COUNT - 1;

  // küçük ön izleme kareleri (karo görseller)
  if (needThumbs) for (var si = 0; si < SHEETS; si++) (function (s) {
    var n = Math.min(TH.per, COUNT - s * TH.per);
    var im = new Image(); im.decoding = "async";
    im.onload = function () {
      var ok = function () { sheetImg[s] = im; sheetOk[s] = true; if (current < 0 || s === 0) sizeCanvas(); gotThumbs += n; progress(); };
      if (im.decode) im.decode().then(ok, ok); else ok();
    };
    im.onerror = function () { gotThumbs += n; progress(); };
    im.src = BASE + "assets/seq/" + TH_DIR + "/sheet-" + s + ".webp" + SEQV;
  })(si);

  // keskin kareler
  var order = [];
  if (MODE === "static") order = [COUNT - 1];
  else for (var oi = 0; oi < COUNT; oi++) order.push(oi);
  var startSet = {}; startWindow.forEach(function (i) { startSet[i] = true; });
  function markStart(i) { if (startSet[i]) { delete startSet[i]; gotStart++; progress(); } }

  if (CAN_BITMAP) {
    var next = 0, active = 0, LIMIT = 6;
    var fetchPump = function () {
      while (active < LIMIT && next < order.length) {
        (function (i) {
          active++;
          fetch(srcOf(SET, i)).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (bl) {
            blobs[i] = { blob: bl, busy: false }; active--;
            if (startSet[i]) {
              createImageBitmap(bl).then(function (bmp) { sharp[i] = bmp; if (i === want) render(i, true); markStart(i); }, function () { markStart(i); });
            } else pumpDecode();
            fetchPump();
          }).catch(function () { active--; markStart(i); fetchPump(); });
        })(order[next++]);
      }
    };
    fetchPump();
  } else {
    // yedek yol (ör. dosya olarak açıldığında): klasik Image ile
    order.forEach(function (i) {
      var im = new Image(); im.decoding = "async";
      im.onload = function () {
        var ok = function () { im.ok = true; sharpImgs[i] = im; if (i === want) render(i, true); markStart(i); };
        if (im.decode) im.decode().then(ok, ok); else ok();
      };
      im.onerror = function () { markStart(i); };
      im.src = srcOf(SET, i);
    });
  }
  setTimeout(finish, 15000);

  function finish() {
    if (finished) return; finished = true;
    sizeCanvas();
    var ld = $("#loader"); if (ld) ld.classList.add("gone");
    document.body.classList.remove("is-loading");
    if (MODE === "gsap") initGsap(); else if (MODE === "native") initNative();
    else render(COUNT - 1, true);
  }

  // test / hata ayıklama için salt okunur durum
  window.__seq = function () { return { current: current, want: want, sharp: shownSharp, cached: Object.keys(sharp).length, set: SET, bands: !!(layout && layout.bands), canvas: canvas.width + "x" + canvas.height, drawAvg: rStat.n ? +(rStat.ms / rStat.n).toFixed(2) : 0, drawMax: +rStat.max.toFixed(1), mode: MODE, bitmap: CAN_BITMAP, thumbs: gotThumbs }; };
  var caps = $$(".hero__cap");
  var SPANS = [[0.14, 0.34], [0.36, 0.56], [0.58, 0.78], [0.80, 1.01]];

  function initGsap() {
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.config({ ignoreMobileResize: true });
    var st = { f: 0 };
    var tl = gsap.timeline({
      defaults: { ease: "none" },
      scrollTrigger: {
        trigger: ".hero", start: "top top",
        end: function () { return "+=" + Math.round(window.innerHeight * SCROLL_VH); },
        pin: true, scrub: 0.5, anticipatePin: 1, invalidateOnRefresh: true,
        onUpdate: function (self) { var r = $("#railFill"); if (r) r.style.transform = "scaleY(" + self.progress + ")"; }
      }
    });
    tl.to(st, { f: COUNT - 1, duration: 1, onUpdate: function () { setWant(st.f); } }, 0);
    tl.to(".hero__content", { autoAlpha: 0, y: -50, duration: .1 }, 0.03);
    tl.to(".hero__hint", { autoAlpha: 0, duration: .04 }, 0.01);
    caps.forEach(function (el, k) {
      var s = SPANS[k][0], e = Math.min(1, SPANS[k][1]);
      tl.fromTo(el, { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: .05 }, s);
      if (k < caps.length - 1) tl.to(el, { autoAlpha: 0, y: -24, duration: .04 }, e - .04);
    });
    ScrollTrigger.addEventListener("refresh", function () { queueSize(); onScroll(); });
    ScrollTrigger.refresh();
  }

  function initNative() {
    var wrap = $("#heroWrap");
    var setH = function () { wrap.style.height = (window.innerHeight * (SCROLL_VH + 1)) + "px"; };
    setH();
    var target = 0, smooth = 0, ticking = false;
    function prog() {
      var r = wrap.getBoundingClientRect(), total = wrap.offsetHeight - window.innerHeight;
      return total > 0 ? Math.max(0, Math.min(1, -r.top / total)) : 0;
    }
    function apply(p) {
      setWant(p * (COUNT - 1));
      var r = $("#railFill"); if (r) r.style.transform = "scaleY(" + p + ")";
      $(".hero__content").classList.toggle("off", p > 0.04);
      var h = $(".hero__hint"); if (h) h.classList.toggle("off", p > 0.01);
      caps.forEach(function (el, k) { el.classList.toggle("on", p >= SPANS[k][0] && p < SPANS[k][1]); });
    }
    function loop() {
      smooth += (target - smooth) * 0.16;
      if (Math.abs(target - smooth) < 0.0003) smooth = target;
      apply(smooth);
      if (smooth !== target) requestAnimationFrame(loop); else ticking = false;
    }
    window.addEventListener("scroll", function () { target = prog(); if (!ticking) { ticking = true; requestAnimationFrame(loop); } }, { passive: true });
    window.addEventListener("resize", function () { setH(); target = prog(); apply(target); });
    smooth = target = prog(); apply(smooth);
  }
})();
