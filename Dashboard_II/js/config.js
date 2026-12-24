/* ============================================================
   Dashboard II — Configuration
   js/config.js
   ============================================================ */

// Chart.js v4 requires explicit plugin registration for datalabels
if (window.Chart && window.ChartDataLabels) {
  Chart.register(window.ChartDataLabels);
}

// Global dark-theme defaults: any tick/label text or gridline not explicitly
// colored in a chart config falls back to these values.
if (window.Chart) {
  Chart.defaults.color = '#d4d4d8';
  Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.08)';
}

const DASHBOARD_CONFIG = {
  appName: 'Road Safety Dashboard II',
  dataVersion: '1.0.0',
  lastUpdated: new Date().toISOString(),

  // Chart.js color palette (colorblind-friendly, tuned for dark background)
  colors: {
    primary: '#38bdf8',
    danger: '#f87171',
    warning: '#fbbf24',
    success: '#34d399',
    info: '#818cf8',
    purple: '#a78bfa',
    pink: '#f472b6',
    gray: '#94a3b8',
    teal: '#2dd4bf',
    orange: '#fb923c',
    lime: '#a3e635',
  },

  // Semantic color mapping for chart series
  seriesColors: [
    '#38bdf8', '#f87171', '#fbbf24', '#34d399', '#818cf8',
    '#a78bfa', '#f472b6', '#2dd4bf', '#fb923c', '#a3e635',
  ],

  // Dark-theme UI tokens for canvas text
  textColors: {
    label: '#d4d4d8',
    muted: '#8f8f98',
    faint: '#5b5b64',
    grid: 'rgba(255, 255, 255, 0.08)',
  },

  // Data quality threshold: below this % complete = "gap"
  qualityGapThreshold: 85,

  // Chart options shared across all charts (dark theme)
  chartDefaults: {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'top', labels: { usePointStyle: true, padding: 10, font: { size: 10 }, color: '#d4d4d8' } },
      tooltip: { mode: 'index', intersect: false, backgroundColor: 'rgba(0, 0, 0, 0.92)', titleColor: '#fff', bodyColor: '#d4d4d8', borderColor: 'rgba(255, 90, 31, 0.55)', borderWidth: 1, padding: 8, displayColors: false },
      datalabels: { display: false },
    },
    interaction: { mode: 'nearest', axis: 'x', intersect: false },
    animation: { duration: 400, easing: 'easeOutQuart' },
  },
};

// Mapping for "not set" -> user-friendly labels
const DATA_QUALITY_LABELS = {
  not_set: 'Data Not Collected',
  null: 'Data Not Collected',
  undefined: 'Data Not Collected',
  '': 'Data Not Collected',
};

// Insight message templates
const INSIGHT_TEMPLATES = {
  comparative: {
    bothUp: 'Both traffic and crashes are rising — this corridor needs immediate safety intervention.',
    trafficUpCrashDown: 'Traffic is growing but crashes are falling — safety measures appear effective here.',
    trafficDownCrashUp: 'Traffic is falling but crashes are rising — investigate road conditions or reporting changes.',
    bothDown: 'Both traffic and crashes are declining — sustained improvement.',
    mixed: 'Mixed signals — review individual thoroughfares for targeted action.',
  },
  qualityGap: {
    high: 'Significant data gaps detected. Prioritize field verification before making infrastructure decisions.',
    medium: 'Moderate data gaps. Spot-check high-traffic segments for attribute completeness.',
    low: 'Data quality is good. Proceed with confidence on network-wide analysis.',
  },
  dangerRoads: {
    topIsEdsa: 'EDSA leads crash density — focus enforcement and engineering here.',
    topIsCommonwealth: 'Commonwealth Avenue shows highest crash density per kilometer.',
    generic: 'Roads at the top of this list need site inspections first — highest risk per kilometer.',
  },
};

// ============================================================
// Utility helpers
// ============================================================
const Utils = {
  formatNumber(n) {
    if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M';
    if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
    return n.toString();
  },

  formatPct(n, decimals = 1) {
    return n.toFixed(decimals) + '%';
  },

  round(n, d = 2) {
    return Math.round(n * Math.pow(10, d)) / Math.pow(10, d);
  },

  friendlyLabel(label) {
    if (!label) return 'Unknown';
    const key = String(label).trim().toLowerCase();
    return DATA_QUALITY_LABELS[key] || String(label);
  },

  getColor(index) {
    return DASHBOARD_CONFIG.seriesColors[index % DASHBOARD_CONFIG.seriesColors.length];
  },

  debounce(fn, ms) {
    let t; return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
  },
};
