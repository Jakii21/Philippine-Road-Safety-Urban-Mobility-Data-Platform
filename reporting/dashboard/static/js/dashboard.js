/* Frontend data loading and rendering for the Phase F reporting dashboard. */
(function () {
  "use strict";

  const C = window.DashboardCharts;
  const state = { aadt: null };

  const endpoints = {
    overview: "/api/overview",
    crash: "/api/crash-trends",
    aadt: "/api/aadt-comparison",
    road: "/api/road-network",
    stops: "/api/transport-stops",
  };

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function kpiCard(label, value, detail, tone) {
    const card = el("div", "kpi-card");
    card.appendChild(el("span", "kpi-label", label));
    card.appendChild(el("span", "kpi-value", value));
    if (detail) card.appendChild(el("span", "kpi-detail" + (tone ? " " + tone : ""), detail));
    return card;
  }

  function setGrid(id, cards) {
    const grid = document.getElementById(id);
    if (!grid) return;
    grid.replaceChildren(...cards);
  }

  function setNote(id, text) {
    const node = document.getElementById(id);
    if (node) node.textContent = text;
  }

  function makeTable(tableEl, columns, rows) {
    tableEl.replaceChildren();
    const thead = el("thead");
    const headRow = el("tr");
    columns.forEach((col) => {
      const th = el("th", col.className || "", col.label);
      headRow.appendChild(th);
    });
    thead.appendChild(headRow);
    const tbody = el("tbody");
    rows.forEach((row) => {
      const tr = el("tr");
      columns.forEach((col) => {
        const td = el("td", col.className || "");
        const value = typeof col.render === "function" ? col.render(row) : row[col.key];
        if (value instanceof Node) {
          td.appendChild(value);
        } else if (value && typeof value === "object" && value.badge) {
          td.appendChild(el("span", "badge " + value.badge, value.text));
        } else {
          td.textContent = value === null || value === undefined ? "—" : String(value);
        }
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    tableEl.appendChild(thead);
    tableEl.appendChild(tbody);
  }

  function toneForPct(value) {
    if (value === null || value === undefined) return "";
    return Number(value) >= 0 ? "positive" : "negative";
  }

  function colorForPct(values) {
    return values.map((v) => (v === null ? "#94a3b8" : Number(v) >= 0 ? C.COLORS.green : C.COLORS.red));
  }

  function shortText(value, max) {
    const text = value === null || value === undefined ? "—" : String(value);
    return text.length > max ? text.slice(0, max - 1) + "…" : text;
  }

  async function getJson(url) {
    const response = await fetch(url, { headers: { Accept: "application/json" } });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.error || `Request failed (${response.status})`);
    }
    return data;
  }

  function renderOverview(data) {
    const k = data.kpis || {};
    const detail = k.latest_crash_year
      ? `${C.formatSignedPct(k.crash_yoy_pct)} vs ${Number(k.latest_crash_year) - 1}`
      : "No crash data";
    setGrid("kpi-grid", [
      kpiCard(
        `Latest annual road crash cases${k.latest_crash_year ? " (" + k.latest_crash_year + ")" : ""}`,
        C.formatNumber(k.latest_crash_count),
        detail,
        toneForPct(k.crash_yoy_pct)
      ),
      kpiCard("Road network segments", C.formatNumber(k.road_segments), "OSM Metro Manila study bbox"),
      kpiCard("Transport stops", C.formatNumber(k.transport_stops), "OSM public-transport nodes"),
      kpiCard("MMDA AADT source records", C.formatNumber(k.aadt_source_records), "Tables 1–7 (grand totals excluded from sums)"),
      kpiCard(
        `Citywide AADT (${k.citywide_aadt_comparison_year || "2023"})`,
        C.formatNumber(k.citywide_aadt_comparison),
        `${C.formatSignedPct(k.citywide_aadt_growth_pct)} vs ${k.citywide_aadt_baseline_year || "2013"} · vehicles/day`,
        toneForPct(k.citywide_aadt_growth_pct)
      ),
    ]);

    const meta = document.getElementById("overview-meta");
    meta.replaceChildren();
    (data.sources || []).forEach((source) => meta.appendChild(el("span", "", source)));
    if (data.osm_loaded_at) {
      meta.appendChild(el("span", "", `OSM loaded: ${String(data.osm_loaded_at).slice(0, 10)}`));
    }
    setNote("loaded-at", data.osm_loaded_at ? `OSM data loaded ${String(data.osm_loaded_at).slice(0, 10)}` : "");
    setNote("limitations-footer", "Limitations: " + ((data.meta || {}).limitations || ""));
  }

  function renderCrash(data) {
    const rows = data.rows || [];
    setNote("crash-note", `${(data.characteristic || {}).label || "Crash cases"} · ${data.period ? data.period.start + "–" + data.period.end : ""} · Metro Manila`);
    const years = rows.map((r) => r.year);
    C.line("crash-line", years, rows.map((r) => r.crash_count), "Crash cases", C.COLORS.blue);
    C.bar("crash-yoy", years, rows.map((r) => r.year_over_year_change_pct), "YoY %", {
      isPct: true,
      unit: "",
      colors: colorForPct(rows.map((r) => r.year_over_year_change_pct)),
    });

    makeTable(
      document.getElementById("crash-table"),
      [
        { label: "Year", key: "year" },
        { label: "Crash cases", key: "crash_count", className: "num", render: (r) => C.formatNumber(r.crash_count) },
        { label: "Previous year", key: "previous_year_crash_count", className: "num", render: (r) => C.formatNumber(r.previous_year_crash_count) },
        { label: "YoY change", key: "year_over_year_change", className: "num", render: (r) => C.formatNumber(r.year_over_year_change) },
        {
          label: "YoY %",
          key: "year_over_year_change_pct",
          className: "num",
          render: (r) =>
            el(
              "span",
              r.year_over_year_change_pct === null ? "" : Number(r.year_over_year_change_pct) >= 0 ? "pos" : "neg",
              C.formatSignedPct(r.year_over_year_change_pct)
            ),
        },
      ],
      rows
    );
    setNote("crash-meta", `${(data.meta || {}).unit || ""} · ${(data.meta || {}).source || ""} · ${(data.meta || {}).note || ""}`);
  }

  function renderCitywide(data) {
    setGrid(
      "citywide-grid",
      (data.citywide || []).map((r) =>
        kpiCard(
          `Table ${r.source_table} · ${r.baseline_year}→${r.comparison_year}`,
          C.formatNumber(r.aadt_comparison),
          `${C.formatSignedPct(r.growth_percentage)} vs ${C.formatNumber(r.aadt_baseline)} veh/day`,
          toneForPct(r.growth_percentage)
        )
      )
    );
  }

  function renderAadtFiltered() {
    const data = state.aadt;
    if (!data) return;
    const tableFilter = document.getElementById("aadt-table-filter").value;
    const typeFilter = document.getElementById("aadt-type-filter").value;
    const rows = (data.rows || []).filter(
      (r) =>
        (tableFilter === "all" || String(r.source_table) === tableFilter) &&
        (typeFilter === "all" || r.record_type === typeFilter)
    );
    setNote("aadt-count", `${rows.length} of ${(data.rows || []).length} source rows shown`);

    const chartRows = [...rows]
      .sort((a, b) => (b.aadt_comparison || 0) - (a.aadt_comparison || 0))
      .slice(0, 6)
      .reverse();
    const labels = chartRows.map(
      (r) => `T${r.source_table} · ${shortText(r.vehicle_type || r.thoroughfare || r.section || r.category || r.record_type, 22)}`
    );
    C.groupedHorizontalBar("aadt-compare", labels, [
      { label: `Baseline (${(chartRows[0] || {}).baseline_year || "2013"})`, values: chartRows.map((r) => r.aadt_baseline), color: C.COLORS.blue },
      { label: `2023 AADT`, values: chartRows.map((r) => r.aadt_comparison), color: C.COLORS.teal },
    ]);
    C.bar("aadt-growth", labels, chartRows.map((r) => r.growth_percentage), "Growth %", {
      horizontal: true,
      isPct: true,
      colors: colorForPct(chartRows.map((r) => r.growth_percentage)),
      maxBarThickness: 16,
    });

    makeTable(
      document.getElementById("aadt-table"),
      [
        { label: "Table", key: "source_table" },
        {
          label: "Record type",
          key: "record_type",
          render: (r) =>
            el(
              "span",
              "badge " + (r.record_type === "grand_total" || r.record_type === "subtotal" || r.record_type === "section_total" ? "badge-total" : "badge-detail"),
              r.record_type
            ),
        },
        { label: "Section / category", render: (r) => shortText(r.section || r.category || "—", 28) },
        { label: "Thoroughfare", render: (r) => shortText(r.thoroughfare || "—", 26) },
        { label: "Vehicle type / purpose", render: (r) => shortText(r.vehicle_type || r.vehicle_purpose || "—", 26) },
        { label: "Baseline", key: "aadt_baseline", className: "num", render: (r) => C.formatNumber(r.aadt_baseline) },
        { label: "2023", key: "aadt_comparison", className: "num", render: (r) => C.formatNumber(r.aadt_comparison) },
        { label: "Growth vol", key: "growth_volume", className: "num", render: (r) => C.formatNumber(r.growth_volume) },
        {
          label: "Growth %",
          key: "growth_percentage",
          className: "num",
          render: (r) => el("span", Number(r.growth_percentage) >= 0 ? "pos" : "neg", C.formatSignedPct(r.growth_percentage)),
        },
      ],
      rows
    );
  }

  function renderAadt(data) {
    state.aadt = data;
    renderCitywide(data);
    const select = document.getElementById("aadt-table-filter");
    const allOption = el("option", "", "All tables");
    allOption.value = "all";
    select.replaceChildren(allOption);
    (data.tables || []).forEach((t) => {
      const opt = el("option", "", `Table ${t.source_table} · ${t.baseline_year}→${t.comparison_year} (${shortText(t.table_description, 40)})`);
      opt.value = String(t.source_table);
      select.appendChild(opt);
    });
    setNote("aadt-meta", (data.meta || {}).additivity_rule || "");
    renderAadtFiltered();
  }

  function renderRoad(data) {
    const t = data.totals || {};
    const pct = (part, total) => (total ? (100 * part) / total : 0);
    setGrid("road-coverage", [
      kpiCard("Total road segments", C.formatNumber(t.segments), `${t.groups} highway × one-way groups`),
      kpiCard("Surface coverage", C.formatPct(t.surface_coverage_pct), `${C.formatNumber(t.missing_surface)} missing surface`),
      kpiCard("Lanes coverage", C.formatPct(t.lanes_coverage_pct), `${C.formatNumber(t.missing_lanes)} missing lanes`),
      kpiCard("Named segments", C.formatPct(pct(t.named_segments, t.segments)), `${C.formatNumber(t.named_segments)} named`),
    ]);

    const highways = (data.by_highway || []).slice(0, 10).reverse();
    C.bar("road-highway", highways.map((r) => r.highway), highways.map((r) => r.count), "Segments", {
      horizontal: true,
      maxBarThickness: 18,
      unit: "segments",
    });
    const oneway = (data.by_oneway || []).slice(0, 6);
    C.doughnut("road-oneway", oneway.map((r) => r.oneway_class), oneway.map((r) => r.count));
    const surfaces = (data.surface_distribution || []).slice(0, 8).reverse();
    C.bar("road-surface", surfaces.map((r) => r.surface), surfaces.map((r) => r.count), "Segments", {
      horizontal: true,
      maxBarThickness: 18,
      unit: "segments",
    });
    C.bar(
      "road-coverage-chart",
      ["Surface tagged", "Lanes tagged", "Named"],
      [t.surface_coverage_pct, t.lanes_coverage_pct, pct(t.named_segments, t.segments)],
      "Coverage %",
      { horizontal: true, isPct: true, colors: [C.COLORS.teal, C.COLORS.blue, C.COLORS.amber] }
    );
    setNote("road-meta", (data.meta || {}).note || "");
  }

  function renderStops(data) {
    const t = data.totals || {};
    const pct = (part, total) => (total ? (100 * part) / total : 0);
    setGrid("stops-coverage", [
      kpiCard("Total transport stops", C.formatNumber(t.stops), `${t.groups} kind × classification groups`),
      kpiCard("Named stops", C.formatPct(pct(t.named_stops, t.stops)), `${C.formatNumber(t.named_stops)} named`),
      kpiCard("Missing public_transport", C.formatNumber(t.missing_public_transport), `${C.formatPct(pct(t.missing_public_transport, t.stops))} classified as 'not_set'`),
      kpiCard("Multi-value tags", C.formatNumber(t.multi_value_public_transport), "Preserved verbatim, not split"),
    ]);

    const kinds = (data.by_kind || []).slice(0, 8).reverse();
    C.bar("stops-kind", kinds.map((r) => r.stop_kind), kinds.map((r) => r.count), "Stops", {
      horizontal: true,
      maxBarThickness: 18,
      unit: "stops",
    });
    const classes = (data.by_public_transport || []).slice(0, 8);
    C.doughnut("stops-class", classes.map((r) => r.public_transport_class), classes.map((r) => r.count));
    setNote("stops-meta", (data.meta || {}).note || "");
  }

  function setStatus(ok, text) {
    const chip = document.getElementById("db-status");
    chip.className = "status-chip " + (ok ? "status-ok" : "status-error");
    chip.textContent = text;
  }

  async function loadAll() {
    const banner = document.getElementById("global-error");
    banner.replaceChildren();
    banner.classList.add("hidden");
    setStatus(false, "Loading…");
    document.getElementById("db-status").className = "status-chip status-loading";
    document.getElementById("db-status").textContent = "Connecting…";

    const results = await Promise.allSettled(
      Object.values(endpoints).map((url) => getJson(url))
    );
    const failures = [];
    Object.keys(endpoints).forEach((key, index) => {
      const result = results[index];
      if (result.status !== "fulfilled") {
        failures.push(`${key}: ${result.reason.message}`);
        return;
      }
      const data = result.value;
      if (key === "overview") renderOverview(data);
      if (key === "crash") renderCrash(data);
      if (key === "aadt") renderAadt(data);
      if (key === "road") renderRoad(data);
      if (key === "stops") renderStops(data);
    });

    if (failures.length) {
      setStatus(false, "Database unavailable");
      banner.classList.remove("hidden");
      banner.appendChild(el("strong", "", "Some dashboard sections could not load. "));
      banner.appendChild(el("span", "", failures.join(" · ")));
      const retry = el("button", "", " Retry");
      retry.type = "button";
      retry.style.cssText = "background:#991b1b;color:#fff;border:0;border-radius:6px;padding:4px 10px;cursor:pointer;margin-left:8px";
      retry.addEventListener("click", loadAll);
      banner.appendChild(retry);
    } else {
      setStatus(true, "Live PostgreSQL data");
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("aadt-table-filter").addEventListener("change", renderAadtFiltered);
    document.getElementById("aadt-type-filter").addEventListener("change", renderAadtFiltered);
    loadAll();
  });
})();
