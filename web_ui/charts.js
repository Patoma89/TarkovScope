/* =====================================================================
   TTC v3.1 — Gráficos Tácticos Interactivos (SVG Puro, 0 Dependencias)
   Dispersión Balística Daño vs. Penetración con Bandas Clase 1–6
   ===================================================================== */

window.TTCCharts = (function () {
  const ARMOR_BANDS = [
    { cls: 1, min: 0, max: 10, label: "C1", tint: "rgba(148,163,184,0.06)" },
    { cls: 2, min: 10, max: 20, label: "C2", tint: "rgba(145,173,123,0.08)" },
    { cls: 3, min: 20, max: 30, label: "C3", tint: "rgba(169,200,223,0.08)" },
    { cls: 4, min: 30, max: 40, label: "C4", tint: "rgba(194,178,139,0.10)" },
    { cls: 5, min: 40, max: 50, label: "C5", tint: "rgba(245,158,11,0.10)" },
    { cls: 6, min: 50, max: 72, label: "C6", tint: "rgba(217,107,107,0.11)" },
  ];

  function penColor(pen) {
    if (pen >= 50) return "#f87171";
    if (pen >= 40) return "#f5b041";
    if (pen >= 30) return "#d7b981";
    if (pen >= 20) return "#a9c8df";
    if (pen >= 10) return "#91ad7b";
    return "#98a296";
  }

  function reliableClass(pen) {
    if (pen >= 55) return "Clase 6";
    if (pen >= 45) return "Clase 5";
    if (pen >= 37) return "Clase 4";
    if (pen >= 27) return "Clase 3";
    if (pen >= 18) return "Clase 2";
    return "Clase 1 / Flesh";
  }

  function renderBallisticsScatter(hostEl, rows, opts = {}) {
    if (!hostEl) return;
    const data = Array.isArray(rows) ? rows.filter(a => Number(a?.damage || 0) > 0 || Number(a?.penetration_power || 0) > 0) : [];
    const onSelectAmmo = typeof opts.onSelectAmmo === "function" ? opts.onSelectAmmo : null;
    const activeName = String(opts.activeAmmoName || "");

    if (!data.length) {
      hostEl.innerHTML = `<div style="padding:18px;text-align:center;color:var(--ti-text-muted);font-size:12.5px">Sin proyectiles para graficar con el filtro actual.</div>`;
      return;
    }

    const W = 920;
    const H = 290;
    const padL = 46;
    const padR = 44;
    const padT = 18;
    const padB = 34;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const rawMaxDmg = Math.max(...data.map(a => Number(a.damage || 0)), 100);
    const maxDmg = rawMaxDmg <= 120 ? 120 : (rawMaxDmg <= 180 ? 180 : Math.ceil(rawMaxDmg / 50) * 50);
    const maxPen = 72;

    const sx = (dmg) => padL + (Math.max(0, Math.min(maxDmg, dmg)) / maxDmg) * plotW;
    const sy = (pen) => padT + plotH - (Math.max(0, Math.min(maxPen, pen)) / maxPen) * plotH;

    const xTicks = [];
    const xStep = maxDmg <= 120 ? 20 : (maxDmg <= 200 ? 40 : 50);
    for (let v = 0; v <= maxDmg; v += xStep) xTicks.push(v);

    const bandsSvg = ARMOR_BANDS.map(b => {
      const yTop = sy(b.max);
      const yBot = sy(b.min);
      const h = Math.max(0, yBot - yTop);
      return `
        <rect x="${padL}" y="${yTop.toFixed(1)}" width="${plotW}" height="${h.toFixed(1)}" fill="${b.tint}" />
        <line x1="${padL}" y1="${yTop.toFixed(1)}" x2="${padL + plotW}" y2="${yTop.toFixed(1)}" stroke="var(--ti-border)" stroke-opacity="0.75" stroke-dasharray="4 4" />
        <text x="${padL + plotW + 8}" y="${(yTop + h / 2 + 4).toFixed(1)}" fill="var(--ti-text-dim)" font-size="10.5" font-weight="700" font-family="var(--font-mono)">${b.label}</text>
      `;
    }).join("");

    const yTicksSvg = [0, 10, 20, 30, 40, 50, 60, 70].map(v => `
      <text x="${padL - 8}" y="${(sy(v) + 3.5).toFixed(1)}" text-anchor="end" fill="var(--ti-text-dim)" font-size="10" font-family="var(--font-mono)">${v}</text>
    `).join("");

    const xTicksSvg = xTicks.map(v => `
      <line x1="${sx(v).toFixed(1)}" y1="${padT}" x2="${sx(v).toFixed(1)}" y2="${padT + plotH}" stroke="var(--ti-border)" stroke-opacity="0.45" />
      <text x="${sx(v).toFixed(1)}" y="${H - 12}" text-anchor="middle" fill="var(--ti-text-dim)" font-size="10" font-family="var(--font-mono)">${v}</text>
    `).join("");

    const dotsSvg = data.map((a, idx) => {
      const dmg = Number(a.damage || 0);
      const pen = Number(a.penetration_power || 0);
      const cx = sx(dmg).toFixed(1);
      const cy = sy(pen).toFixed(1);
      const isAct = activeName && a.name === activeName;
      const r = isAct ? 6.5 : (data.length <= 40 ? 5.2 : 4.1);
      const col = penColor(pen);
      return `<circle class="ttc-scatter-dot ${isAct ? "is-active" : ""}" data-idx="${idx}" cx="${cx}" cy="${cy}" r="${r}" fill="${col}" fill-opacity="${isAct ? "1" : "0.86"}" stroke="var(--ti-inset)" stroke-width="1.1" />`;
    }).join("");

    hostEl.innerHTML = `
      <div class="ttc-scatter-wrap">
        <svg class="ttc-scatter-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Gráfico de dispersión Daño vs Penetración">
          ${bandsSvg}
          ${xTicksSvg}
          ${yTicksSvg}
          <line id="ttc-cross-x" x1="${padL}" y1="${padT}" x2="${padL + plotW}" y2="${padT}" stroke="var(--ti-gold)" stroke-opacity="0.45" stroke-dasharray="3 3" visibility="hidden" />
          <line id="ttc-cross-y" x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="var(--ti-gold)" stroke-opacity="0.45" stroke-dasharray="3 3" visibility="hidden" />
          <line x1="${padL}" y1="${padT + plotH}" x2="${padL + plotW}" y2="${padT + plotH}" stroke="var(--ti-border-strong)" />
          <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="var(--ti-border-strong)" />
          <text x="${padL + plotW / 2}" y="${H - 1}" text-anchor="middle" fill="var(--ti-text-muted)" font-size="10.5" font-weight="700" letter-spacing="0.06em">DAÑO (FLESH)</text>
          <text transform="translate(12, ${padT + plotH / 2}) rotate(-90)" text-anchor="middle" fill="var(--ti-text-muted)" font-size="10.5" font-weight="700" letter-spacing="0.06em">PENETRACIÓN</text>
          ${dotsSvg}
        </svg>
        <div class="ttc-chart-tooltip" id="ttc-scatter-tip"></div>
      </div>
    `;

    const wrap = hostEl.querySelector(".ttc-scatter-wrap");
    const svg = hostEl.querySelector(".ttc-scatter-svg");
    const tip = hostEl.querySelector("#ttc-scatter-tip");
    const crossX = hostEl.querySelector("#ttc-cross-x");
    const crossY = hostEl.querySelector("#ttc-cross-y");

    svg.querySelectorAll(".ttc-scatter-dot").forEach(dot => {
      dot.addEventListener("mouseenter", () => {
        const a = data[Number(dot.dataset.idx)];
        if (!a) return;
        const cx = dot.getAttribute("cx");
        const cy = dot.getAttribute("cy");
        crossX.setAttribute("y1", cy);
        crossX.setAttribute("y2", cy);
        crossX.setAttribute("visibility", "visible");
        crossY.setAttribute("x1", cx);
        crossY.setAttribute("x2", cx);
        crossY.setAttribute("visibility", "visible");
        dot.setAttribute("r", "7.2");

        const pen = Number(a.penetration_power || 0);
        const dmg = Number(a.damage || 0);
        const arm = Number(a.armor_damage || 0);
        tip.innerHTML = `
          <div style="font-weight:800;color:var(--ti-text);margin-bottom:2px">${escapeHtml(a.name)}</div>
          <div style="font-size:11px;color:var(--ti-text-muted);margin-bottom:6px">${escapeHtml(a.caliber_label || a.caliber || "")}</div>
          <div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px;font-family:var(--font-mono);font-size:11.5px">
            <span>Daño: <strong style="color:var(--ti-gold-bright)">${dmg}</strong></span>
            <span>Pen: <strong style="color:${penColor(pen)}">${pen}</strong></span>
            <span>Arm.: <strong style="color:var(--ti-blue)">${arm}%</strong></span>
            <span>Vel.: <strong>${a.initial_speed ? Math.round(a.initial_speed) : "—"}</strong></span>
          </div>
          <div style="margin-top:6px;padding-top:5px;border-top:1px solid var(--ti-divider);font-size:11px;color:var(--ti-text-soft)">
            Perfora confiable: <strong style="color:${penColor(pen)}">${reliableClass(pen)}</strong>
          </div>
          ${onSelectAmmo ? `<div style="margin-top:3px;font-size:10.5px;color:var(--ti-gold)">Clic para simular en Ammo vs Armour →</div>` : ""}
        `;
        const wRect = wrap.getBoundingClientRect();
        const dRect = dot.getBoundingClientRect();
        let left = dRect.left - wRect.left + 14;
        let top = dRect.top - wRect.top - 18;
        if (left + 235 > wRect.width) left = Math.max(8, dRect.left - wRect.left - 235);
        if (top + 135 > wRect.height) top = Math.max(8, wRect.height - 140);
        if (top < 6) top = 6;
        tip.style.left = `${left}px`;
        tip.style.top = `${top}px`;
        tip.classList.add("visible");
      });

      dot.addEventListener("mouseleave", () => {
        const a = data[Number(dot.dataset.idx)];
        const isAct = activeName && a?.name === activeName;
        dot.setAttribute("r", String(isAct ? 6.5 : (data.length <= 40 ? 5.2 : 4.1)));
        crossX.setAttribute("visibility", "hidden");
        crossY.setAttribute("visibility", "hidden");
        tip.classList.remove("visible");
      });

      dot.addEventListener("click", () => {
        const a = data[Number(dot.dataset.idx)];
        if (a && onSelectAmmo) onSelectAmmo(a);
      });
    });
  }

  return {
    renderBallisticsScatter,
    penColor,
    reliableClass,
  };
})();
