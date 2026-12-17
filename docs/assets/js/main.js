/* Antalya Günısı – Pınar Isı | site betiği (bağımlılıksız) */
(function () {
  "use strict";
  var I = {};
  try { I = JSON.parse(document.getElementById("pi-i18n").textContent); } catch (e) {}
  var REG = window.PI_REGIONS || {};

  /* ---- Mobil menü ---- */
  var mbtn = document.querySelector(".menu-btn"), nav = document.getElementById("mainnav");
  if (mbtn && nav) {
    mbtn.addEventListener("click", function () {
      var open = mbtn.getAttribute("aria-expanded") === "true";
      mbtn.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("open", !open);
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { mbtn.setAttribute("aria-expanded", "false"); nav.classList.remove("open"); }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { mbtn.setAttribute("aria-expanded", "false"); nav.classList.remove("open"); mbtn.focus(); }
    });
  }

  /* ---- Çerez onayı (Google Consent Mode v2) ---- */
  function track(ev, data) {
    window.dataLayer = window.dataLayer || [];
    var o = { event: ev }; for (var k in data) o[k] = data[k];
    window.dataLayer.push(o);
  }
  function setConsent(v) {
    try { localStorage.setItem("pi_consent", v); } catch (e) {}
    if (typeof window.gtag === "function" && (v === "granted" || v === "denied")) {
      window.gtag("consent", "update", { ad_storage: v, ad_user_data: v, ad_personalization: v, analytics_storage: v });
      track("consent_update", { consent_state: v });
    }
  }
  var ck = document.querySelector(".cookie");
  if (ck) {
    var stored = null;
    try { stored = localStorage.getItem("pi_consent") || (localStorage.getItem("pi_cookie_ok") ? "ok" : null); } catch (e) {}
    var needs = ck.classList.contains("cookie-consent") ? !(stored === "granted" || stored === "denied") : !stored;
    if (needs) ck.hidden = false;
    ck.addEventListener("click", function (e) {
      var b = e.target.closest("[data-consent]"); if (!b) return;
      setConsent(b.getAttribute("data-consent")); ck.hidden = true;
    });
    document.querySelectorAll(".cookie-settings").forEach(function (b) {
      b.addEventListener("click", function () { ck.hidden = false; var f = ck.querySelector("button"); if (f) f.focus(); });
    });
  }

  /* ---- Tıklama ölçümü (yalnızca dataLayer; kişisel veri gönderilmez) ---- */
  function where(el) {
    var map = [[".topbar", "topbar"], [".site-header", "header"], [".hero", "hero"], [".mobile-bar", "mobile_bar"], [".wa-float", "floating_button"],
               [".cta-band", "service_cta"], [".contact-cards", "contact_cards"], [".form-wrap", "form"], [".site-footer", "footer"], ["main", "content"]];
    for (var i = 0; i < map.length; i++) if (el.closest(map[i][0])) return map[i][1];
    return "other";
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a[href]"); if (!a) return;
    var h = a.getAttribute("href");
    if (h.indexOf("tel:") === 0) track("phone_click", { link_location: where(a), page_language: document.documentElement.lang });
    else if (h.indexOf("wa.me/") > -1 && !a.closest(".form-ok")) track("whatsapp_click", { link_location: where(a), page_language: document.documentElement.lang });
  });

  /* ---- YouTube (tıklayınca yükle) ---- */
  document.querySelectorAll(".yt").forEach(function (box) {
    var btn = box.querySelector(".yt-btn");
    if (!btn) return;
    btn.addEventListener("click", function () {
      var id = box.getAttribute("data-id");
      if (!/^[A-Za-z0-9_-]{6,20}$/.test(id)) return;
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&playsinline=1&rel=0";
      f.title = "YouTube – Pınar Isı";
      f.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture";
      f.allowFullscreen = true;
      f.loading = "lazy";
      box.innerHTML = "";
      box.appendChild(f);
    });
  });

  /* ---- WhatsApp talep formu ---- */
  // Ön seçim: #ilce=&mahalle= (tercih) veya eski ?ilce= bağlantıları
  var params = new URLSearchParams(/ilce=/.test(location.hash) ? location.hash.slice(1) : location.search);
  document.querySelectorAll(".wa-form").forEach(initForm);

  function initForm(form) {
    var el = function (n) { return form.elements[n]; };
    var dSel = el("district"), nSel = el("neigh"), other = el("other");
    var nField = form.querySelector(".neigh-field"), oField = form.querySelector(".other-field");

    function fillNeigh(district, selected) {
      nSel.innerHTML = "";
      if (!district || district === "__other") {
        var o0 = new Option(I.first || "-", ""); nSel.add(o0);
        nSel.disabled = true;
      } else {
        nSel.add(new Option(I.select || "-", ""));
        (REG[district] || []).forEach(function (n) { nSel.add(new Option(n, n)); });
        nSel.disabled = false;
        if (selected) nSel.value = selected;
      }
      var out = district === "__other";
      oField.hidden = !out; nField.hidden = out;
      nSel.required = !out; other.required = out;
    }

    // Ön seçimler: önce URL parametreleri (?ilce=&mahalle=), sonra sayfa ön ayarı
    var pD = params.get("ilce"), pN = params.get("mahalle");
    if (pD && REG[pD]) dSel.value = pD;
    var presetN = (pN && REG[dSel.value] && REG[dSel.value].indexOf(pN) > -1) ? pN : form.getAttribute("data-preset-neigh");
    fillNeigh(dSel.value, presetN);
    dSel.addEventListener("change", function () { fillNeigh(dSel.value, ""); clearErr(dSel); });

    form.addEventListener("input", function (e) { if (e.target.name) clearErr(e.target); });
    form.addEventListener("change", function (e) { if (e.target.name) clearErr(e.target); });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var errs = validate();
      var sum = form.querySelector(".err-summary");
      if (errs.length) {
        sum.textContent = I.e_summary; sum.hidden = false;
        errs[0].focus({ preventScroll: false });
        return;
      }
      sum.hidden = true;
      var url = "https://wa.me/" + I.wa + "?text=" + encodeURIComponent(buildMsg());
      var ok = form.querySelector(".form-ok");
      ok.querySelector("a").href = url; ok.hidden = false;
      track("whatsapp_form_submit", { request_category: el("category").value, service_type: el("service").value,
        system_type: el("system").value, district: dSel.value === "__other" ? "outside" : dSel.value, page_language: document.documentElement.lang });
      var w = window.open(url, "_blank");
      if (!w) { location.href = url; }
    });

    function setErr(input, msg) {
      var f = input.closest(".field"); if (!f) return;
      f.classList.add("invalid");
      input.setAttribute("aria-invalid", "true");
      var p = f.querySelector(".ferr");
      if (p) { p.textContent = msg; p.hidden = false; if (!p.id) p.id = input.id + "-err"; input.setAttribute("aria-describedby", p.id); }
    }
    function clearErr(input) {
      var f = input.closest(".field"); if (!f) return;
      f.classList.remove("invalid"); input.removeAttribute("aria-invalid");
      var p = f.querySelector(".ferr"); if (p) p.hidden = true;
    }
    function v(n) { var x = el(n); return x ? String(x.value || "").trim() : ""; }

    function validate() {
      var bad = [];
      ["name", "phone", "category", "service", "system", "district", "neigh", "other", "address", "desc", "kvkk", "date"].forEach(function (n) { if (el(n)) clearErr(el(n)); });
      function req(n, msg) { var x = el(n); if (x && x.required && !x.disabled && !v(n)) { setErr(x, msg || I.e_required); bad.push(x); return false; } return true; }
      if (req("name") && v("name").replace(/\s+/g, " ").length < 3) { setErr(el("name"), I.e_name); bad.push(el("name")); }
      if (req("phone")) {
        var digits = v("phone").replace(/\D/g, "");
        if (digits.length < 10 || digits.length > 13 || !/^[+0-9()\s.-]+$/.test(v("phone"))) { setErr(el("phone"), I.e_phone); bad.push(el("phone")); }
      }
      req("category"); req("service"); req("system"); req("district");
      if (dSel.value === "__other") req("other"); else req("neigh");
      req("address");
      if (req("desc") && v("desc").length < 10) { setErr(el("desc"), I.e_desc); bad.push(el("desc")); }
      var d = v("date");
      if (d) {
        var t = new Date(); t.setHours(0, 0, 0, 0);
        var picked = new Date(d + "T00:00:00");
        if (isNaN(picked) || picked < t) { setErr(el("date"), I.e_date); bad.push(el("date")); }
      }
      if (!el("kvkk").checked) { setErr(el("kvkk"), I.e_kvkk); bad.push(el("kvkk")); }
      return bad;
    }

    function label(n) { var s = el(n); return s && s.selectedIndex > 0 ? s.options[s.selectedIndex].text : "-"; }
    function fmtDate(d) { if (!d) return "-"; var p = d.split("-"); return p.length === 3 ? p[2] + "." + p[1] + "." + p[0] : d; }

    function buildMsg() {
      var M = I.msg, out = dSel.value === "__other";
      var lines = [
        I.msg_intro, "",
        M.name + ": " + v("name"),
        M.phone + ": " + v("phone"),
        M.category + ": " + label("category"),
        M.service + ": " + label("service"),
        M.system + ": " + label("system"),
        M.district + ": " + (out ? label("district") : v("district")),
        M.neigh + ": " + (out ? v("other") : v("neigh")),
        M.address + ": " + v("address"),
        M.date + ": " + fmtDate(v("date")),
        M.desc + ": " + v("desc")
      ];
      if (v("extra")) lines.push(M.extra + ": " + v("extra"));
      return lines.join("\n");
    }
  }
})();
