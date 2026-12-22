/* Chart.js configuration helpers for the Phase F dashboard. */
(function (global) {
  "use strict";

  const COLORS = {
    navy: "#102a43",
    blue: "#2563eb",
    teal: "#0f766e",
    amber: "#d97706",
    red: "#dc2626",
    green: "#15803d",
    slate: "#64748b",
    grid: "#e6edf5",
    palette: ["#0f766e", "#2563eb", "#d97706", "#7c3aed", "#0891b2", "#be123c", "#4d7c0f", "#64748b"],
  };

  const instances = new Map();

  const numberFmt = new Intl.NumberFormat("en-PH");
  const compactFmt = new Intl.NumberFormat("en-PH", { notation: "compact", maximumFractionDigits: 1 });
  const formatNumber = (value) =>
    value === null || value === undefined ? "—" : numberFmt.format(Math.round(value));
  const formatPct = (value) =>
    value === null || value === undefined ? "—" : `${Number(value).toFixed(1)}%`;
  const formatSignedPct = (value) =>
    value === null || value === undefined
      ? "—"
      : `${Number(value) > 0 ? "+" : ""}${Number(value).toFixed(1)}%`;

  function getCanvas(id) {
    const canvas = document.getElementById(id);
    if (!canvas) return null;
    const empty = canvas.parentElement.querySelector(".chart-empty");
    if (empty) empty.remove();
    canvas.style.display = "";
    return canvas;
  }

  function destroy(id) {
    const existing = instances.get(id);
    if (existing) {
      existing.destroy();
      instances.delete(id);
    }
  }

  function showEmpty(id, message) {
    destroy(id);
    const canvas = document.getElementById(id);
    if (!canvas) return;
    canvas.style.display = "none";
    let empty = canvas.parentElement.querySelector(".chart-empty");
    if (!empty) {
      empty = document.createElement("div");
      empty.className = "chart-empty";
      canvas.parentElement.appendChild(empty);
    }
    empty.textContent = message || "No data available";
  }

  function render(id, config) {
    const canvas = getCanvas(id);
    if (!canvas || typeof global.Chart === "undefined") return;
    destroy(id);
    const chart = new global.Chart(canvas, config);
    instances.set(id, chart);
  }

  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 350 },
    plugins: {
      legend: { labels: { color: COLORS.navy, font: { size: 11 }, boxWidth: 12 } },
      tooltip: {
        backgroundColor: COLORS.navy,
        padding: 10,
        callbacks: {
          label: (ctx) => {
            const value = ctx.parsed.y !== undefined ? ctx.parsed.y : ctx.parsed.x;
            const label = ctx.dataset.label || "";
            return `${label ? label + ": " : ""}${formatNumber(value)}`;
          },
        },
      },
    },
    scales: {
      x: {
        ticks: { color: COLORS.slate, font: { size: 11 } },
        grid: { color: COLORS.grid },
      },
      y: {
        ticks: {
          color: COLORS.slate,
          font: { size: 11 },
          callback: (value) => formatNumber(value),
        },
        grid: { color: COLORS.grid },
      },
    },
  };

  function merge(target, source) {
    return Object.assign({}, target, source, {
      plugins: Object.assign({}, target.plugins, source.plugins || {}),
      scales: Object.assign({}, target.scales, source.scales || {}),
    });
  }

  function line(id, labels, values, label, color) {
    if (!labels.length) return showEmpty(id);
    render(id, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label,
            data: values,
            borderColor: color || COLORS.blue,
            backgroundColor: "rgba(37, 99, 235, .12)",
            fill: true,
            tension: 0.35,
            borderWidth: 2.5,
            pointRadius: 4,
            pointHoverRadius: 6,
          },
        ],
      },
      options: merge(baseOptions, {
        plugins: {
          tooltip: {
            backgroundColor: COLORS.navy,
            padding: 10,
            callbacks: { label: (ctx) => `${label}: ${formatNumber(ctx.parsed.y)} cases` },
          },
        },
      }),
    });
  }

  function bar(id, labels, values, label, options) {
    if (!labels.length) return showEmpty(id);
    const opts = options || {};
    render(id, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label,
            data: values,
            backgroundColor: opts.colors || COLORS.teal,
            borderRadius: 4,
            maxBarThickness: opts.maxBarThickness || 42,
          },
        ],
      },
      options: merge(baseOptions, {
        indexAxis: opts.horizontal ? "y" : "x",
        plugins: {
          legend: { display: !!opts.showLegend },
          tooltip: {
            backgroundColor: COLORS.navy,
            padding: 10,
            callbacks: {
              label: (ctx) => {
                const value = opts.isPct
                  ? formatSignedPct(ctx.parsed[opts.horizontal ? "x" : "y"])
                  : formatNumber(ctx.parsed[opts.horizontal ? "x" : "y"]);
                return `${label}: ${value}${opts.unit ? " " + opts.unit : ""}`;
              },
            },
          },
        },
        scales: opts.horizontal
          ? {
              x: {
                ticks: {
                  color: COLORS.slate,
                  font: { size: 11 },
                  callback: (v) => (opts.isPct ? `${v}%` : compactFmt.format(v)),
                },
                grid: { color: COLORS.grid },
              },
              y: {
                ticks: { color: COLORS.navy, font: { size: 11 }, maxRotation: 0, minRotation: 0 },
                grid: { display: false },
              },
            }
          : {
              x: { ticks: { color: COLORS.slate, font: { size: 11 } }, grid: { color: COLORS.grid } },
              y: {
                ticks: {
                  color: COLORS.slate,
                  font: { size: 11 },
                  callback: (v) => (opts.isPct ? `${v}%` : formatNumber(v)),
                },
                grid: { color: COLORS.grid },
              },
            },
      }),
    });
  }

  function groupedHorizontalBar(id, labels, series) {
    if (!labels.length) return showEmpty(id);
    render(id, {
      type: "bar",
      data: {
        labels,
        datasets: series.map((s) => ({
          label: s.label,
          data: s.values,
          backgroundColor: s.color,
          borderRadius: 3,
          maxBarThickness: 16,
        })),
      },
      options: merge(baseOptions, {
        indexAxis: "y",
        plugins: {
          tooltip: {
            backgroundColor: COLORS.navy,
            padding: 10,
            callbacks: {
              label: (ctx) => `${ctx.dataset.label}: ${formatNumber(ctx.parsed.x)} veh/day`,
            },
          },
        },
        scales: {
          x: {
            ticks: { color: COLORS.slate, font: { size: 11 }, callback: (v) => compactFmt.format(v) },
            grid: { color: COLORS.grid },
          },
          y: {
            ticks: { color: COLORS.navy, font: { size: 11 }, maxRotation: 0, minRotation: 0 },
            grid: { display: false },
          },
        },
      }),
    });
  }

  function doughnut(id, labels, values) {
    if (!labels.length) return showEmpty(id);
    render(id, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: labels.map((_, i) => COLORS.palette[i % COLORS.palette.length]),
            borderColor: "#fff",
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "58%",
        plugins: {
          legend: {
            position: "right",
            labels: { color: COLORS.navy, font: { size: 11 }, boxWidth: 12, padding: 10 },
          },
          tooltip: {
            backgroundColor: COLORS.navy,
            padding: 10,
            callbacks: {
              label: (ctx) => `${ctx.label}: ${formatNumber(ctx.parsed)} (${formatPct(
                (100 * ctx.parsed) / values.reduce((a, b) => a + b, 0)
              )})`,
            },
          },
        },
      },
    });
  }

  global.DashboardCharts = {
    COLORS,
    formatNumber,
    formatPct,
    formatSignedPct,
    render,
    destroy,
    showEmpty,
    line,
    bar,
    groupedHorizontalBar,
    doughnut,
  };
})(window);
