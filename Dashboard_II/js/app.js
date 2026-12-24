/* ============================================================
   Dashboard II — Main Application
   js/app.js

   Wires together data loading, KPI cards, filters, and chart
   redraws. Pure vanilla JS — no build step, no server required.
   ============================================================ */

const App = {
  data: null,
  filters: {
    view: 'all',
    vehicle: 'all',
    roadClass: 'all',
    period: '2018-2024',
  },

  init() {
    this.renderKPIs();
    this.renderCharts();
    this.bindFilters();
    this.bindDrawer();
    this.bindActions();
    this.updateTimestamp();
    // Keep canvases matched to their cards if the window is resized
    window.addEventListener('resize', Utils.debounce(() => {
      Object.values(Charts.instances).forEach(c => c && c.resize());
    }, 150));
  },

  // ------------------------------------------------------------------
  // KPI Cards
  // ------------------------------------------------------------------
  renderKPIs() {
    const k = this.data.kpis;
    const grid = document.getElementById('kpiGrid');

    const cards = [
      {
        label: 'Latest Year',
        value: k.latestCrashYear,
        trend: null,
        trendLabel: null,
      },
      {
        label: 'Crashes (Latest)',
        value: Utils.formatNumber(k.latestCrashCount),
        trend: k.crashYoYPct,
        trendLabel: 'vs prior year',
        // Rising crash count = bad news → red; falling = good → green
        trendClass: k.crashYoYDirection === 'up' ? 'bad' : 'good',
      },
      {
        label: 'Road Segments',
        value: Utils.formatNumber(k.totalSegments),
        trend: null,
        trendLabel: null,
      },
      {
        label: 'Transit Stops',
        value: Utils.formatNumber(k.totalStops),
        trend: null,
        trendLabel: null,
      },
      {
        label: 'AADT Growth',
        value: k.aadtGrowthPct == null ? '—' : ((k.aadtGrowthPct >= 0 ? '+' : '') + k.aadtGrowthPct.toFixed(1) + '%'),
        trend: k.aadtGrowthPct == null ? null : k.aadtGrowthPct,
        trendLabel: 'vs baseline',
        trendClass: 'neutral',
      },
      {
        label: 'Data Completeness',
        value: k.dataQualityPct.toFixed(1) + '%',
        trend: null,
        trendLabel: null,
      },
    ];

    grid.innerHTML = cards.map(card => `
      <div class="kpi-card">
        <div class="kpi-label">${card.label}</div>
        <div class="kpi-value">${card.value}</div>
        ${card.trend !== null ? `
          <div class="kpi-trend ${card.trendClass || 'neutral'}">
            <span></span>
            ${card.trend >= 0 ? '+' : ''}${card.trend.toFixed(1)}% ${card.trendLabel}
          </div>
        ` : ''}
      </div>
    `).join('');
  },

  // ------------------------------------------------------------------
  // Charts
  // ------------------------------------------------------------------
  renderCharts() {
    Charts.renderAll(this.data);
  },

  redrawCharts() {
    Charts.renderAll(this.data);
  },

  // ------------------------------------------------------------------
  // Filters
  // ------------------------------------------------------------------
  bindFilters() {
    const selView = document.getElementById('filterView');
    const selVehicle = document.getElementById('filterVehicle');
    const selRoadClass = document.getElementById('filterRoadClass');
    const selPeriod = document.getElementById('filterPeriod');

    const apply = () => {
      this.filters.view = selView.value;
      this.filters.vehicle = selVehicle.value;
      this.filters.roadClass = selRoadClass.value;
      this.filters.period = selPeriod.value;
      this.applyFilters();
    };

    [selView, selVehicle, selRoadClass, selPeriod].forEach(el => {
      el.addEventListener('change', apply);
    });
  },

  // ------------------------------------------------------------------
  // Slide-over filter drawer (narrow screens) + reset
  // ------------------------------------------------------------------
  bindDrawer() {
    const sidebar = document.getElementById('filterSidebar');
    const backdrop = document.getElementById('drawerBackdrop');
    const toggle = document.getElementById('btnToggleFilters');
    const closeBtn = document.getElementById('btnCloseFilters');
    const resetBtn = document.getElementById('btnResetFilters');

    const close = () => {
      sidebar.classList.remove('open');
      backdrop.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    };

    toggle.addEventListener('click', () => {
      if (sidebar.classList.contains('open')) {
        close();
      } else {
        sidebar.classList.add('open');
        backdrop.classList.add('open');
        toggle.setAttribute('aria-expanded', 'true');
        document.body.style.overflow = 'hidden';
      }
    });

    closeBtn.addEventListener('click', close);
    backdrop.addEventListener('click', close);
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') close();
    });

    resetBtn.addEventListener('click', () => {
      document.getElementById('filterView').value = 'all';
      document.getElementById('filterVehicle').value = 'all';
      document.getElementById('filterRoadClass').value = 'all';
      document.getElementById('filterPeriod').value = '2018-2024';
      // One change event re-reads all four selects and redraws once
      document.getElementById('filterView').dispatchEvent(new Event('change'));
    });
  },

  applyFilters() {
    const { view, vehicle, roadClass, period } = this.filters;

    // Build filtered crash dataset
    let crashes = DataLoader.filterCrashesByPeriod(DataLoader.crashes, period);

    // Build filtered AADT dataset
    let aadt = DataLoader.filterByVehicle(DataLoader.aadt, vehicle);
    // Note: road class filter applies to road network chart; vehicle filter applies to AADT

    // Build filtered road dataset
    let roads = DataLoader.filterByRoadClass(DataLoader.roads, roadClass);

    // Build filtered crash density (apply view filter)
    let crashDensity = DataLoader.crashDensity;
    if (view !== 'all') {
      crashDensity = crashDensity.filter(r => {
        const t = r.thoroughfare.toLowerCase();
        if (view === 'edsa') return t.includes('edsa');
        if (view === 'commonwealth') return t.includes('commonwealth');
        if (view === 'quezon_ave') return t.includes('quezon');
        if (view === 'circumferential') return t.includes('circumferential');
        if (view === 'radial') return t.includes('radial');
        return true;
      });
    }

    // Build filtered road quality
    let roadQuality = DataLoader.filterByRoadClass(DataLoader.roadQuality, roadClass);

    // Recompute KPIs on filtered crashes
    const latest = crashes[crashes.length - 1];
    const previous = crashes[crashes.length - 2];
    const crashYoY = previous ? ((latest.crash_count - previous.crash_count) / previous.crash_count) * 100 : 0;

    const detailRows = aadt.filter(r => r.record_type === 'detail' && r.thoroughfare !== 'GRAND TOTAL');
    const totalBaseline = detailRows.reduce((s, r) => s + r.aadt_baseline, 0);
    const total2023 = detailRows.reduce((s, r) => s + r.aadt_2023, 0);
    // null = no AADT rows for current filters → show "—" instead of a fake 0%
    const aadtGrowth = detailRows.length > 0 && totalBaseline > 0 ? ((total2023 - totalBaseline) / totalBaseline) * 100 : null;

    const avgSurface = roadQuality.length > 0 ? roadQuality.reduce((s, r) => s + r.surface_coverage, 0) / roadQuality.length : 0;
    const avgLanes = roadQuality.length > 0 ? roadQuality.reduce((s, r) => s + r.lanes_coverage, 0) / roadQuality.length : 0;
    const dataQuality = Math.round((avgSurface + avgLanes) / 2);

    const filteredData = {
      crashes,
      kpis: {
        latestCrashYear: latest.year,
        latestCrashCount: latest.crash_count,
        crashYoYPct: crashYoY,
        crashYoYDirection: crashYoY >= 0 ? 'up' : 'down',
        totalSegments: roads.reduce((s, r) => s + r.segment_count, 0),
        totalStops: DataLoader.transportStops.reduce((s, r) => s + r.stop_count, 0),
        aadtGrowthPct: aadtGrowth,
        aadtGrowthDirection: aadtGrowth == null ? null : (aadtGrowth >= 0 ? 'up' : 'down'),
        dataQualityPct: dataQuality,
        dataQualityDirection: dataQuality >= 85 ? 'up' : 'down',
        totalCrashes: latest.crash_count,
      },
      aadt,
      roads,
      transportStops: DataLoader.transportStops,
      roadQuality,
      crashDensity,
    };

    this.data = filteredData;
    this.renderKPIs();
    this.redrawCharts();
    this.updateFilterHint();
  },

  updateFilterHint() {
    const active = [];
    if (this.filters.view !== 'all') active.push(`View: ${this.filters.view}`);
    if (this.filters.vehicle !== 'all') active.push(`Vehicle: ${this.filters.vehicle}`);
    if (this.filters.roadClass !== 'all') active.push(`Road: ${this.filters.roadClass}`);
    if (this.filters.period !== '2018-2024') active.push(`Period: ${this.filters.period}`);

    const hint = document.getElementById('filterHint');
    if (active.length > 0) {
      hint.textContent = `Active filters: ${active.join(', ')}. Change any dropdown to explore.`;
      hint.style.color = DASHBOARD_CONFIG.colors.primary;
      hint.style.fontWeight = '600';
    } else {
      hint.textContent = 'Filters apply across all charts. Change any dropdown to explore.';
      hint.style.color = 'var(--text-muted)';
      hint.style.fontWeight = '400';
    }
  },

  // ------------------------------------------------------------------
  // Actions
  // ------------------------------------------------------------------
  bindActions() {
    document.getElementById('btnRefresh').addEventListener('click', () => {
      const btn = document.getElementById('btnRefresh');
      const original = btn.innerHTML;
      btn.innerHTML = '<span>⟳</span> Refreshing…';
      btn.disabled = true;
      setTimeout(() => {
        // Re-apply filters (simulates data refresh)
        this.applyFilters();
        btn.innerHTML = original;
        btn.disabled = false;
      }, 800);
    });

    document.getElementById('btnExport').addEventListener('click', () => {
      this.exportReport();
    });

    // Print-friendly report via the browser's native print dialog
    document.getElementById('btnPrint').addEventListener('click', () => {
      window.print();
    });
  },

  // ------------------------------------------------------------------
  // Export (print-friendly report)
  // ------------------------------------------------------------------
  exportReport() {
    const k = this.data.kpis;
    // Pre-compute data-quality averages so the template can embed them safely
    const rq = this.data.roadQuality;
    const avgPct = (vals) => vals.length
      ? (vals.reduce((s, v) => s + v, 0) / vals.length).toFixed(1) + '%'
      : 'n/a (no road-class data)';
    const surfacePct = avgPct(rq.map(r => r.surface_coverage));
    const lanesPct = avgPct(rq.map(r => r.lanes_coverage));
    const report = `
PHILIPPINE ROAD SAFETY DASHBOARD II — EXPORT REPORT
====================================================
Generated: ${new Date().toLocaleString()}
Filters: ${JSON.stringify(this.filters)}

KEY PERFORMANCE INDICATORS
--------------------------
Latest Crash Year: ${k.latestCrashYear}
Crash Incidents (Latest): ${Utils.formatNumber(k.latestCrashCount)}
Crash YoY Change: ${k.crashYoYPct >= 0 ? '+' : ''}${k.crashYoYPct.toFixed(1)}% (${k.crashYoYDirection})
Road Segments (OSM): ${Utils.formatNumber(k.totalSegments)}
Transport Stops (OSM): ${Utils.formatNumber(k.totalStops)}
AADT Growth (2013→2023): ${k.aadtGrowthPct == null ? 'n/a (no AADT rows for current filters)' : (k.aadtGrowthPct >= 0 ? '+' : '') + k.aadtGrowthPct.toFixed(1) + '%'}
Data Completeness: ${k.dataQualityPct.toFixed(1)}%

TOP DANGEROUS ROADS (Crashes per Kilometer)
---------------------------------------------
${this.data.crashDensity
  .slice()
  .sort((a, b) => b.crashesPerKm - a.crashesPerKm)
  .map(r => `  ${r.thoroughfare.padEnd(28)} ${r.crashesPerKm.toFixed(0)} crashes/km (${r.crashes} crashes, ${r.roadLengthKm} km)`)
  .join('\n')}

DATA QUALITY GAP
----------------
Surface completeness: ${surfacePct}
Lanes completeness: ${lanesPct}

NOTE: Crash data has no GPS geometry. Danger-road rankings are approximations
based on road-network lengths by thoroughfare.
      `;

    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `road-safety-report-${new Date().toISOString().slice(0, 10)}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  },

  // ------------------------------------------------------------------
  // Timestamp
  // ------------------------------------------------------------------
  updateTimestamp() {
    const now = new Date();
    document.getElementById('footerTime').textContent = now.toLocaleString();
    setInterval(() => {
      document.getElementById('footerTime').textContent = new Date().toLocaleString();
    }, 1000);
  },
};

// ------------------------------------------------------------------
// Boot
// ------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  App.data = DataLoader.load();
  App.init();
});
