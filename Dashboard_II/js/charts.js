/* ============================================================
   Dashboard II — Charts
   js/charts.js

   Chart.js v4 implementations for all dashboard visualizations:
   - Comparative dual-axis (Crashes vs AADT growth)
   - Data Quality Gap (donut + bar)
   - Crashes per Kilometer (ranked bar)
   - Crash Trends (line)
   - AADT Growth (grouped bar)
   - Road Network Composition (bar)
   - Transport Stops (donut)
   ============================================================ */

const Charts = {
  instances: {}, // store chart instances for redraw on filter

  // ------------------------------------------------------------------
  // 1. Comparative View — Dual Axis: Crashes vs Traffic Growth
  // ------------------------------------------------------------------
  renderComparative(data, containerId = 'chartComparative') {
    const ctx = document.getElementById(containerId).getContext('2d');
    if (data.crashes.length === 0) {
      this.showEmptyState(containerId, 'No crash records in the selected period. Widen the Time Period filter.');
      return;
    }

    // Crash incidents (left axis) vs AADT growth 2013→2023 as a reference line (right axis).
    // AADT growth is a single decade-level figure (MMDA Tables 1/6), so plotting it
    // per crash-year (2018–2024) is not possible — one horizontal reference line
    // keeps the comparison honest without inventing data.
    const years = data.crashes.map(c => c.year);
    const crashCounts = data.crashes.map(c => c.crash_count);
    const aadtGrowth = data.kpis.aadtGrowthPct;

    const datasets = [
      {
        label: 'Crash Incidents (Left Axis)',
        data: crashCounts,
        type: 'line',
        yAxisID: 'y',
        borderColor: DASHBOARD_CONFIG.colors.danger,
        backgroundColor: 'rgba(248, 113, 113, 0.18)',
        borderWidth: 3,
        pointRadius: 3,
        pointHoverRadius: 5,
        fill: true,
        tension: 0.3,
        order: 2,
      },
    ];

    if (aadtGrowth != null) {
      datasets.push({
        label: `AADT Growth ${aadtGrowth >= 0 ? '+' : ''}${aadtGrowth.toFixed(1)}% (2013→2023)`,
        data: years.map(() => aadtGrowth),
        type: 'line',
        yAxisID: 'y1',
        borderColor: DASHBOARD_CONFIG.colors.primary,
        borderWidth: 2,
        borderDash: [6, 4],
        pointRadius: 0,
        order: 1,
      });
    }

    this.showEmptyState(containerId, null); // clear overlay and destroy previous instance
    this.instances[containerId] = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: years.map(y => String(y)),
        datasets,
      },
      options: {
        ...DASHBOARD_CONFIG.chartDefaults,
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'nearest', axis: 'x', intersect: false },
        scales: {
          y: {
            type: 'linear',
            display: true,
            position: 'left',
            title: { display: false },
            ticks: { color: DASHBOARD_CONFIG.colors.danger, font: { size: 9 } },
            grid: { color: 'rgba(255, 255, 255, 0.08)', drawBorder: false },
            suggestedMin: 0,
          },
          y1: {
            type: 'linear',
            display: true,
            position: 'right',
            title: { display: false },
            ticks: { color: DASHBOARD_CONFIG.colors.primary, font: { size: 9 }, callback: v => v + '%' },
            grid: { drawOnChartArea: false },
            suggestedMin: 0,
            suggestedMax: 30,
          },
          x: {
            grid: { display: false },
            ticks: { font: { size: 9 } },
          },
        },
        plugins: {
          ...DASHBOARD_CONFIG.chartDefaults.plugins,
          title: {
            display: false,
          },
        },
      },
    });

    this.generateComparativeInsight(data);
  },

  generateComparativeInsight(data) {
    const kpis = data.kpis;
    const el = document.getElementById('insightComparativeText');
    const badge = document.querySelector('#insightComparative .insight-badge');

    const crashUp = kpis.crashYoYDirection === 'up';
    const aadtUp = kpis.aadtGrowthDirection === 'up';

    let message, type = 'neutral';

    // No AADT rows for current filters → don't make up a comparison
    if (kpis.aadtGrowthPct == null) {
      message = 'AADT data is unavailable for the current filters (MMDA Tables 5–6 cover Car, PUJ, PUB, Motorcycles), so the crash trend is shown alone. Switch Vehicle Type back to "All" to compare against traffic growth.';
      type = 'warning';
    } else if (crashUp && aadtUp) {
      message = INSIGHT_TEMPLATES.comparative.bothUp;
      type = 'danger';
    } else if (!crashUp && aadtUp) {
      message = INSIGHT_TEMPLATES.comparative.trafficUpCrashDown;
      type = 'success';
    } else if (crashUp && !aadtUp) {
      message = INSIGHT_TEMPLATES.comparative.trafficDownCrashUp;
      type = 'warning';
    } else {
      message = INSIGHT_TEMPLATES.comparative.bothDown;
      type = 'success';
    }

    el.textContent = message;
    badge.className = `insight-badge ${type}`;
    badge.textContent = type === 'danger' ? 'INTERVENTION' : type === 'success' ? 'SUCCESS' : 'REVIEW';
  },

  // ------------------------------------------------------------------
  // 2. Data Quality Gap — Donut showing complete vs missing
  // ------------------------------------------------------------------
  renderQualityGap(data, containerId = 'chartQualityGap') {
    const ctx = document.getElementById(containerId).getContext('2d');

    if (data.roadQuality.length === 0) {
      this.showEmptyState(containerId, 'No road-network rows match the current Road Class filter.');
      return;
    }

    const qualityPct = data.kpis.dataQualityPct;
    const gapPct = 100 - qualityPct;

    this.showEmptyState(containerId, null);
    this.instances[containerId] = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: ['Data Collected', 'Data Quality Gap (Not Set)'],
        datasets: [{
          data: [qualityPct, gapPct],
          backgroundColor: [
            DASHBOARD_CONFIG.colors.success,
            DASHBOARD_CONFIG.colors.warning,
          ],
          borderWidth: 0,
          hoverBorderWidth: 2,
          hoverBorderColor: '#fff',
        }],
      },
      options: {
        ...DASHBOARD_CONFIG.chartDefaults,
        cutout: '70%',
        plugins: {
          ...DASHBOARD_CONFIG.chartDefaults.plugins,
          datalabels: {
            display: true,
            color: '#fff',
            font: { size: 10, weight: '700' },
            formatter: v => v + '%',
            anchor: 'center',
            align: 'center',
          },
          legend: { position: 'bottom', labels: { usePointStyle: true, padding: 8, font: { size: 9 } } },
          tooltip: {
            callbacks: {
              label: ctx => {
                const label = ctx.label || '';
                const value = ctx.parsed || 0;
                if (label.includes('Gap')) {
                  return `${label}: ${value.toFixed(1)}% — treat as data quality gap`;
                }
                return `${label}: ${value.toFixed(1)}%`;
              },
            },
          },
        },
      },
    });

    this.generateQualityGapInsight(data);
  },

  generateQualityGapInsight(data) {
    const qualityPct = data.kpis.dataQualityPct;
    const el = document.getElementById('insightQualityGapText');
    const badge = document.querySelector('#insightQualityGap .insight-badge');

    let message, type;
    if (qualityPct < 50) {
      message = INSIGHT_TEMPLATES.qualityGap.high;
      type = 'gap';
    } else if (qualityPct < 85) {
      message = INSIGHT_TEMPLATES.qualityGap.medium;
      type = 'gap';
    } else {
      message = INSIGHT_TEMPLATES.qualityGap.low;
      type = 'neutral';
    }

    el.textContent = `Completeness: ${qualityPct.toFixed(1)}%. ${message}`;
    badge.className = `insight-badge ${type}`;
    badge.textContent = type === 'gap' ? 'DATA GAP' : 'GOOD';
  },

  // ------------------------------------------------------------------
  // 3. Crashes per Kilometer — Ranked Bar
  // ------------------------------------------------------------------
  renderDangerRoads(data, containerId = 'chartDangerRoads') {
    const ctx = document.getElementById(containerId).getContext('2d');

    // Sort descending by crashes per km
    const sorted = [...data.crashDensity].sort((a, b) => b.crashesPerKm - a.crashesPerKm);
    const top6 = sorted.slice(0, 6);

    if (top6.length === 0) {
      this.showEmptyState(containerId, 'No thoroughfares match the current View filter. Try "All Metro Manila".');
      return;
    }

    this.showEmptyState(containerId, null);
    this.instances[containerId] = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: top6.map(r => r.thoroughfare),
        datasets: [{
          label: 'Crashes per Kilometer',
          data: top6.map(r => r.crashesPerKm),
          backgroundColor: top6.map((r, i) => {
            // Color scale: redder = higher risk
            const intensity = Math.round(220 - (i * 20));
            return `rgba(220, ${Math.max(38, intensity)}, ${Math.max(38, intensity)}, 0.85)`;
          }),
          borderColor: top6.map(() => DASHBOARD_CONFIG.colors.danger),
          borderWidth: 1,
          borderRadius: 4,
        }],
      },
      options: {
        ...DASHBOARD_CONFIG.chartDefaults,
        indexAxis: 'y',
        scales: {
          x: {
            title: { display: true, text: 'Crashes per Kilometer', font: { weight: '600', size: 10 } },
            ticks: { font: { size: 9 } },
            grid: { color: 'rgba(255, 255, 255, 0.08)', drawBorder: false },
            beginAtZero: true,
          },
          y: {
            title: { display: false },
            ticks: { font: { size: 9 } },
            grid: { drawOnChartArea: false },
          },
        },
        plugins: {
          ...DASHBOARD_CONFIG.chartDefaults.plugins,
          datalabels: {
            display: true,
            anchor: 'end',
            align: 'end',
            color: DASHBOARD_CONFIG.colors.danger,
            font: { weight: '700', size: 9 },
            formatter: v => v.toFixed(0),
          },
        },
      },
    });

    this.generateDangerRoadsInsight(data);
  },

  generateDangerRoadsInsight(data) {
    const top = [...data.crashDensity].sort((a, b) => b.crashesPerKm - a.crashesPerKm)[0];
    const el = document.getElementById('insightDangerRoadsText');
    const badge = document.querySelector('#insightDangerRoads .insight-badge');

    if (!top) {
      el.textContent = 'No thoroughfare data available for the current filters.';
      badge.className = 'insight-badge gap';
      badge.textContent = 'NO DATA';
      return;
    }

    // Pick the insight variant that matches the actual top road
    const name = top.thoroughfare.toLowerCase();
    let recommendation = INSIGHT_TEMPLATES.dangerRoads.generic;
    if (name.includes('edsa')) recommendation = INSIGHT_TEMPLATES.dangerRoads.topIsEdsa;
    else if (name.includes('commonwealth')) recommendation = INSIGHT_TEMPLATES.dangerRoads.topIsCommonwealth;

    el.textContent = `${top.thoroughfare} has the highest crash density at ${top.crashesPerKm.toFixed(0)} crashes/km. ${recommendation}`;
    badge.className = 'insight-badge priority';
    badge.textContent = 'PRIORITY';
  },

  // ------------------------------------------------------------------
  // 4. Crash Trends — Line Chart
  // ------------------------------------------------------------------
  renderCrashTrends(data, containerId = 'chartCrashTrends') {
    const ctx = document.getElementById(containerId).getContext('2d');

    if (data.crashes.length === 0) {
      this.showEmptyState(containerId, 'No crash records in the selected period.');
      return;
    }

    const years = data.crashes.map(c => String(c.year));
    const counts = data.crashes.map(c => c.crash_count);

    // Compute YoY change for annotation
    const yoyChanges = counts.map((c, i) => i === 0 ? 0 : ((c - counts[i - 1]) / counts[i - 1]) * 100);

    this.showEmptyState(containerId, null);
    this.instances[containerId] = new Chart(ctx, {
      type: 'line',
      data: {
        labels: years,
        datasets: [{
          label: 'Crash Incidents',
          data: counts,
          borderColor: DASHBOARD_CONFIG.colors.danger,
          backgroundColor: 'rgba(248, 113, 113, 0.18)',
          borderWidth: 3,
          pointRadius: 3,
          pointHoverRadius: 5,
          pointBackgroundColor: DASHBOARD_CONFIG.colors.danger,
          fill: true,
          tension: 0.3,
        }],
      },
      options: {
        ...DASHBOARD_CONFIG.chartDefaults,
        scales: {
          y: {
            title: { display: true, text: 'Crash Incidents', font: { weight: '600', size: 10 } },
            ticks: { font: { size: 9 }, callback: v => Utils.formatNumber(v) },
            grid: { color: 'rgba(255, 255, 255, 0.08)', drawBorder: false },
            beginAtZero: true,
          },
          x: {
            title: { display: false },
            ticks: { font: { size: 9 } },
            grid: { drawOnChartArea: false },
          },
        },
        plugins: {
          ...DASHBOARD_CONFIG.chartDefaults.plugins,
          datalabels: {
            display: false,
            align: 'top',
            color: DASHBOARD_CONFIG.colors.danger,
            font: { weight: '700', size: 9 },
            formatter: v => Utils.formatNumber(v),
          },
          tooltip: {
            callbacks: {
              label: ctx => {
                const idx = ctx.dataIndex;
                const change = yoyChanges[idx];
                const dir = change >= 0 ? '▲' : '▼';
                return [`${Utils.formatNumber(ctx.parsed.y)} incidents`, `${dir} ${Math.abs(change).toFixed(1)}% vs prior year`];
              },
            },
          },
        },
      },
    });
  },

  // ------------------------------------------------------------------
  // 5. AADT Growth — Grouped Bar by Thoroughfare
  // ------------------------------------------------------------------
  renderAadtGrowth(data, containerId = 'chartAadtGrowth') {
    const ctx = document.getElementById(containerId).getContext('2d');

    // Use detail rows only (exclude grand totals), filter out nulls
    const detailRows = data.aadt.filter(r => r.record_type === 'detail');
    // Limit to top 8 by absolute growth
    const top8 = [...detailRows]
      .sort((a, b) => Math.abs(b.growth_percentage) - Math.abs(a.growth_percentage))
      .slice(0, 8);

    if (top8.length === 0) {
      this.showEmptyState(containerId, 'No AADT records for the selected Vehicle Type (MMDA Tables 5–6 cover Car, PUJ, PUB, Motorcycles).');
      return;
    }

    this.showEmptyState(containerId, null);
    this.instances[containerId] = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: top8.map(r => `${r.thoroughfare} (T${r.source_table})`),
        datasets: [{
          label: 'Growth % (2013 → 2023)',
          data: top8.map(r => r.growth_percentage),
          backgroundColor: top8.map(r => r.growth_percentage >= 0 ? DASHBOARD_CONFIG.colors.primary : DASHBOARD_CONFIG.colors.danger),
          borderWidth: 0,
          borderRadius: 4,
        }],
      },
      options: {
        ...DASHBOARD_CONFIG.chartDefaults,
        indexAxis: 'y',
        scales: {
          x: {
            title: { display: true, text: 'Growth %', font: { weight: '600', size: 10 } },
            ticks: { font: { size: 9 }, callback: v => v + '%' },
            grid: { color: 'rgba(255, 255, 255, 0.08)', drawBorder: false },
          },
          y: {
            title: { display: false },
            ticks: { font: { size: 9 } },
            grid: { drawOnChartArea: false },
          },
        },
        plugins: {
          ...DASHBOARD_CONFIG.chartDefaults.plugins,
          datalabels: {
            display: true,
            anchor: 'end',
            align: 'right',
            clamp: true,
            color: ctx => ctx.raw < 0 ? '#ffffff' : '#d4d4d8',
            font: { weight: '700', size: 8 },
            formatter: v => (v >= 0 ? '+' : '') + Math.round(v) + '%',
          },
        },
      },
    });
  },

  // ------------------------------------------------------------------
  // 6. Road Network Composition — Bar by Highway Class
  // ------------------------------------------------------------------
  renderRoadNetwork(data, containerId = 'chartRoadNetwork') {
    const ctx = document.getElementById(containerId).getContext('2d');

    const sorted = [...data.roads].sort((a, b) => b.segment_count - a.segment_count);

    if (sorted.length === 0) {
      this.showEmptyState(containerId, 'No road segments match the current Road Class filter.');
      return;
    }

    this.showEmptyState(containerId, null);
    this.instances[containerId] = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: sorted.map(r => r.highway),
        datasets: [{
          label: 'Segment Count',
          data: sorted.map(r => r.segment_count),
          backgroundColor: sorted.map(() => DASHBOARD_CONFIG.colors.info),
          borderWidth: 0,
          borderRadius: 4,
        }, {
          label: 'Named Segments',
          data: sorted.map(r => r.named_segment_count),
          backgroundColor: sorted.map(() => DASHBOARD_CONFIG.colors.teal),
          borderWidth: 0,
          borderRadius: 4,
        }],
      },
      options: {
        ...DASHBOARD_CONFIG.chartDefaults,
        scales: {
          x: {
            title: { display: true, text: 'Segments', font: { weight: '600', size: 10 } },
            ticks: { font: { size: 9 } },
            grid: { color: 'rgba(255, 255, 255, 0.08)', drawBorder: false },
            beginAtZero: true,
          },
          y: {
            title: { display: false },
            ticks: { font: { size: 9 } },
            grid: { drawOnChartArea: false },
          },
        },
        plugins: {
          ...DASHBOARD_CONFIG.chartDefaults.plugins,
          datalabels: {
            display: false,
            align: 'end',
            color: '#d4d4d8',
            font: { weight: '700', size: 8 },
            formatter: v => Utils.formatNumber(v),
          },
        },
      },
    });
  },

  // ------------------------------------------------------------------
  // 7. Transport Stops — Donut by Stop Kind
  // ------------------------------------------------------------------
  renderTransportStops(data, containerId = 'chartTransportStops') {
    const ctx = document.getElementById(containerId).getContext('2d');

    const labels = data.transportStops.map(r => r.stop_kind);
    const values = data.transportStops.map(r => r.stop_count);

    this.destroy(containerId);
    this.instances[containerId] = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: labels.map(l => Utils.friendlyLabel(l)),
        datasets: [{
          data: values,
          backgroundColor: values.map((_, i) => Utils.getColor(i)),
          borderWidth: 0,
          hoverBorderWidth: 2,
          hoverBorderColor: '#fff',
        }],
      },
      options: {
        ...DASHBOARD_CONFIG.chartDefaults,
        cutout: '70%',
        plugins: {
          ...DASHBOARD_CONFIG.chartDefaults.plugins,
          datalabels: {
            display: false,
            color: '#fff',
            font: { size: 9, weight: '700' },
            formatter: v => Utils.formatNumber(v),
            anchor: 'center',
            align: 'center',
          },
          legend: { position: 'right', labels: { usePointStyle: true, padding: 10, font: { size: 9 } } },
          tooltip: {
            callbacks: {
              label: ctx => {
                const idx = ctx.dataIndex;
                const row = data.transportStops[idx];
                const pct = ((row.stop_count / data.transportStops.reduce((s, r) => s + r.stop_count, 0)) * 100).toFixed(1);
                return `${row.stop_kind}: ${Utils.formatNumber(row.stop_count)} (${pct}%)`;
              },
            },
          },
        },
      },
    });
  },

  // ------------------------------------------------------------------
  // Utility: destroy existing chart instance
  // ------------------------------------------------------------------
  destroy(containerId) {
    if (this.instances[containerId]) {
      this.instances[containerId].destroy();
      this.instances[containerId] = null;
    }
  },

  // Utility: overlay message when a filtered dataset has zero rows
  showEmptyState(containerId, message) {
    const wrapper = document.getElementById(containerId).parentElement;
    const canvas = document.getElementById(containerId);
    let overlay = wrapper.querySelector('.chart-empty-overlay');

    this.destroy(containerId);

    if (message) {
      if (!overlay) {
        overlay = document.createElement('div');
        overlay.className = 'empty-state chart-empty-overlay';
        wrapper.appendChild(overlay);
      }
      overlay.innerHTML = '<span>📭</span><p></p>';
      overlay.querySelector('p').textContent = message;
      canvas.style.display = 'none';
    } else {
      if (overlay) overlay.remove();
      canvas.style.display = '';
    }
  },

  // ------------------------------------------------------------------
  // Render all charts
  // ------------------------------------------------------------------
  renderAll(data) {
    this.renderComparative(data);
    this.renderQualityGap(data);
    this.renderDangerRoads(data);
    this.renderCrashTrends(data);
    this.renderAadtGrowth(data);
    this.renderRoadNetwork(data);
    this.renderTransportStops(data);
  },
};
