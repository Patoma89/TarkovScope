/* =====================================================================
   TTC v3.1 — UI Kit Compartido (Slide-Over Drawer, Skeletons, Toast v2,
   Smart Pan/Zoom Anclado al Cursor)
   ===================================================================== */

window.TTCKit = (function () {
  let drawerBackdrop = null;
  let drawerPanel = null;
  let lastFocusEl = null;
  let toastTimer = null;

  function ensureDrawer() {
    if (drawerBackdrop && document.body.contains(drawerBackdrop)) return drawerBackdrop;
    drawerBackdrop = document.createElement("div");
    drawerBackdrop.id = "ttc-drawer-backdrop";
    drawerBackdrop.className = "ttc-drawer-backdrop";
    drawerBackdrop.setAttribute("role", "dialog");
    drawerBackdrop.setAttribute("aria-modal", "true");
    drawerBackdrop.setAttribute("aria-hidden", "true");
    drawerBackdrop.innerHTML = `
      <div class="ttc-drawer-panel" id="ttc-drawer-panel">
        <div class="ttc-drawer-head">
          <div style="min-width:0;flex:1">
            <div class="ti-eyebrow" id="ttc-drawer-eyebrow" style="margin:0;color:var(--ti-gold)"></div>
            <h2 class="ttc-drawer-title" id="ttc-drawer-title"></h2>
            <p class="ttc-drawer-sub" id="ttc-drawer-sub"></p>
          </div>
          <div style="display:flex;align-items:center;gap:6px;flex-shrink:0">
            <span id="ttc-drawer-badge"></span>
            <button class="hud-pill-btn" id="ttc-drawer-close" type="button" aria-label="Cerrar panel">✕</button>
          </div>
        </div>
        <div class="ttc-drawer-body" id="ttc-drawer-body"></div>
        <div class="ttc-drawer-foot" id="ttc-drawer-foot" style="display:none"></div>
      </div>
    `;
    document.body.appendChild(drawerBackdrop);
    drawerPanel = drawerBackdrop.querySelector("#ttc-drawer-panel");
    drawerBackdrop.addEventListener("click", (e) => {
      if (e.target === drawerBackdrop) closeDrawer();
    });
    drawerBackdrop.querySelector("#ttc-drawer-close")?.addEventListener("click", closeDrawer);
    return drawerBackdrop;
  }

  function isDrawerOpen() {
    return Boolean(drawerBackdrop && drawerBackdrop.classList.contains("open"));
  }

  function openDrawer(opts = {}) {
    const bd = ensureDrawer();
    lastFocusEl = document.activeElement;
    const eye = bd.querySelector("#ttc-drawer-eyebrow");
    const title = bd.querySelector("#ttc-drawer-title");
    const sub = bd.querySelector("#ttc-drawer-sub");
    const badge = bd.querySelector("#ttc-drawer-badge");
    const body = bd.querySelector("#ttc-drawer-body");
    const foot = bd.querySelector("#ttc-drawer-foot");

    if (eye) {
      eye.textContent = opts.eyebrow || "";
      eye.style.display = opts.eyebrow ? "block" : "none";
    }
    if (title) title.textContent = opts.title || "";
    if (sub) {
      sub.textContent = opts.subtitle || "";
      sub.style.display = opts.subtitle ? "block" : "none";
    }
    if (badge) badge.innerHTML = opts.badge || "";
    if (body) {
      body.innerHTML = opts.html || "";
      body.scrollTop = 0;
    }
    if (foot) {
      if (opts.actionsHtml) {
        foot.innerHTML = opts.actionsHtml;
        foot.style.display = "flex";
      } else {
        foot.innerHTML = "";
        foot.style.display = "none";
      }
    }

    bd.setAttribute("aria-hidden", "false");
    bd.classList.add("open");
    bd.querySelector("#ttc-drawer-close")?.focus?.();

    if (typeof opts.onMount === "function") {
      try {
        opts.onMount(drawerPanel, closeDrawer);
      } catch (err) {
        console.error("Drawer onMount error:", err);
      }
    }
  }

  function closeDrawer() {
    if (!drawerBackdrop || !drawerBackdrop.classList.contains("open")) return;
    drawerBackdrop.classList.remove("open");
    drawerBackdrop.setAttribute("aria-hidden", "true");
    if (lastFocusEl && typeof lastFocusEl.focus === "function" && document.contains(lastFocusEl)) {
      try { lastFocusEl.focus(); } catch (_err) {}
    }
    lastFocusEl = null;
  }

  function skeletonHtml(rows = 3) {
    const cards = Array.from({ length: Math.max(1, rows) }, () =>
      `<div class="ttc-skeleton" style="height:112px"></div>`
    ).join("");
    return `
      <div class="ttc-skeleton-wrap" aria-busy="true" aria-label="Cargando contenido">
        <div class="ttc-skeleton" style="height:104px"></div>
        <div class="ttc-skeleton" style="height:48px"></div>
        <div class="ti-grid-3">${cards}</div>
      </div>
    `;
  }

  function showToast(msg, type = "info") {
    const el = document.getElementById("toast");
    if (!el) return;
    const text = String(msg || "");
    let kind = type;
    if (kind === "info") {
      if (text.startsWith("✓")) kind = "success";
      else if (text.startsWith("⚠")) kind = "warn";
      else if (/^error/i.test(text)) kind = "error";
    }
    el.classList.remove("is-success", "is-error", "is-warn");
    if (kind === "success") el.classList.add("is-success");
    else if (kind === "error") el.classList.add("is-error");
    else if (kind === "warn") el.classList.add("is-warn");
    el.textContent = text;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2500);
  }

  function attachSmartPanZoom(stageEl, transformEl, opts = {}) {
    if (!stageEl || !transformEl) return null;
    const minZoom = Number(opts.minZoom ?? 0.25);
    const maxZoom = Number(opts.maxZoom ?? 4.0);
    const defaultZoom = Number(opts.initialZoom ?? 0.78);
    const signal = opts.signal || undefined;
    const onZoomChange = typeof opts.onZoomChange === "function" ? opts.onZoomChange : null;

    let zoom = defaultZoom;
    let panX = Number(opts.initialPanX ?? 0);
    let panY = Number(opts.initialPanY ?? 0);
    let dragging = false;
    let sx = 0, sy = 0;

    const apply = (smooth = false) => {
      transformEl.classList.toggle("is-smooth", Boolean(smooth));
      transformEl.style.transform = `translate(${panX.toFixed(1)}px, ${panY.toFixed(1)}px) scale(${zoom.toFixed(4)})`;
      if (onZoomChange) onZoomChange(zoom);
    };

    const zoomAtPoint = (nextZoom, clientX, clientY, smooth = false) => {
      const clamped = Math.max(minZoom, Math.min(maxZoom, nextZoom));
      if (Math.abs(clamped - zoom) < 0.0005) return;
      const rect = stageEl.getBoundingClientRect();
      const originX = rect.left + rect.width / 2;
      const originY = rect.top + rect.height / 2;
      const mouseX = clientX - originX;
      const mouseY = clientY - originY;
      const ratio = clamped / zoom;
      panX = mouseX - (mouseX - panX) * ratio;
      panY = mouseY - (mouseY - panY) * ratio;
      zoom = clamped;
      apply(smooth);
    };

    const zoomCenter = (factor, smooth = true) => {
      const rect = stageEl.getBoundingClientRect();
      zoomAtPoint(zoom * factor, rect.left + rect.width / 2, rect.top + rect.height / 2, smooth);
    };

    const reset = (newBaseZoom = null, smooth = true) => {
      zoom = newBaseZoom !== null ? Number(newBaseZoom) : defaultZoom;
      panX = 0;
      panY = 0;
      apply(smooth);
    };

    const listenerOpts = signal ? { signal } : undefined;
    const wheelOpts = signal ? { passive: false, signal } : { passive: false };

    stageEl.addEventListener("wheel", (e) => {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.15 : 0.87;
      zoomAtPoint(zoom * factor, e.clientX, e.clientY, false);
    }, wheelOpts);

    stageEl.addEventListener("dblclick", (e) => {
      if (e.target.closest(".map-pin") || e.target.closest(".map-controls") || e.target.closest("#map-pin-dialog")) return;
      if (zoom < defaultZoom * 1.45) {
        zoomAtPoint(Math.min(maxZoom, zoom * 1.6), e.clientX, e.clientY, true);
      } else {
        reset(defaultZoom, true);
      }
    }, listenerOpts);

    stageEl.addEventListener("mousedown", (e) => {
      if (e.button !== 0 || e.target.closest(".map-pin") || e.target.closest("#map-pin-dialog") || e.target.closest(".map-controls")) return;
      dragging = true;
      sx = e.clientX - panX;
      sy = e.clientY - panY;
      stageEl.style.cursor = "grabbing";
      transformEl.classList.remove("is-smooth");
    }, listenerOpts);

    window.addEventListener("mousemove", (e) => {
      if (!dragging) return;
      panX = e.clientX - sx;
      panY = e.clientY - sy;
      apply(false);
    }, listenerOpts);

    window.addEventListener("mouseup", () => {
      if (!dragging) return;
      dragging = false;
      stageEl.style.cursor = "grab";
    }, listenerOpts);

    apply(false);

    return {
      zoomIn: () => zoomCenter(1.22, true),
      zoomOut: () => zoomCenter(0.82, true),
      reset,
      getState: () => ({ zoom, panX, panY }),
      setState: (nz, nx = 0, ny = 0, smooth = false) => {
        zoom = Math.max(minZoom, Math.min(maxZoom, Number(nz)));
        panX = Number(nx);
        panY = Number(ny);
        apply(smooth);
      },
    };
  }

  return {
    openDrawer,
    closeDrawer,
    isDrawerOpen,
    skeletonHtml,
    showToast,
    attachSmartPanZoom,
  };
})();
