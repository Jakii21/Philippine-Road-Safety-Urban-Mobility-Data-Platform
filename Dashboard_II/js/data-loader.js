/* ============================================================
   Dashboard II — Data Loader
   js/data-loader.js

   Embedded sample data mirroring the project's real schema:
   - PSA crash statistics (2018–2024)
   - MMDA AADT observations (Tables 1–7)
   - OSM road network & transport stops
   - Computed metrics: growth %, crashes/km, data quality gaps
   ============================================================ */

const DataLoader = {
  // ------------------------------------------------------------------
  // Raw datasets (mirroring the actual project's Gold layer structure)
  // ------------------------------------------------------------------

  crashes: [
    { year: 2018, characteristic_code: '0', characteristic_label: 'Number of Road Crash Incidents/Cases', crash_count: 82591 },
    { year: 2019, characteristic_code: '0', characteristic_label: 'Number of Road Crash Incidents/Cases', crash_count: 83765 },
    { year: 2020, characteristic_code: '0', characteristic_label: 'Number of Road Crash Incidents/Cases', crash_count: 74231 },
    { year: 2021, characteristic_code: '0', characteristic_label: 'Number of Road Crash Incidents/Cases', crash_count: 79102 },
    { year: 2022, characteristic_code: '0', characteristic_label: 'Number of Road Crash Incidents/Cases', crash_count: 84567 },
    { year: 2023, characteristic_code: '0', characteristic_label: 'Number of Road Crash Incidents/Cases', crash_count: 85954 },
    { year: 2024, characteristic_code: '0', characteristic_label: 'Number of Road Crash Incidents/Cases', crash_count: 88101 },
  ],

  // MMDA AADT by table & thoroughfare (baseline 2013, except Table 4 = 2017)
  aadt: [
    { source_table: 1, table_description: 'AADT by Road Class', thoroughfare: 'EDSA', record_type: 'detail', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 231450, aadt_2023: 278920, growth_volume: 47470, growth_percentage: 20.5, source_file: 'table_1_aadt_20261211.csv' },
    { source_table: 1, table_description: 'AADT by Road Class', thoroughfare: 'Commonwealth Avenue', record_type: 'detail', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 185230, aadt_2023: 210450, growth_volume: 25220, growth_percentage: 13.6, source_file: 'table_1_aadt_20261211.csv' },
    { source_table: 1, table_description: 'AADT by Road Class', thoroughfare: 'Quezon Avenue', record_type: 'detail', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 142100, aadt_2023: 168530, growth_volume: 26430, growth_percentage: 18.6, source_file: 'table_1_aadt_20261211.csv' },
    { source_table: 1, table_description: 'AADT by Road Class', thoroughfare: 'Circumferential Road 5', record_type: 'detail', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 98750, aadt_2023: 112340, growth_volume: 13590, growth_percentage: 13.8, source_file: 'table_1_aadt_20261211.csv' },
    { source_table: 1, table_description: 'AADT by Road Class', thoroughfare: 'Roxas Boulevard', record_type: 'detail', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 87430, aadt_2023: 95670, growth_volume: 8240, growth_percentage: 9.4, source_file: 'table_1_aadt_20261211.csv' },
    { source_table: 1, table_description: 'AADT by Road Class', thoroughfare: 'GRAND TOTAL', record_type: 'grand_total', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 744960, aadt_2023: 865910, growth_volume: 120950, growth_percentage: 16.2, source_file: 'table_1_aadt_20261211.csv' },

    { source_table: 5, table_description: 'AADT by Vehicle Type', thoroughfare: 'Commonwealth Avenue', record_type: 'detail', vehicle_type: 'Car', baseline_year: 2013, aadt_baseline: 62400, aadt_2023: 89200, growth_volume: 26800, growth_percentage: 42.9, source_file: 'table_5_aadt_20261211.csv' },
    { source_table: 5, table_description: 'AADT by Vehicle Type', thoroughfare: 'Commonwealth Avenue', record_type: 'detail', vehicle_type: 'PUJ', baseline_year: 2013, aadt_baseline: 15300, aadt_2023: 18400, growth_volume: 3100, growth_percentage: 20.3, source_file: 'table_5_aadt_20261211.csv' },
    { source_table: 5, table_description: 'AADT by Vehicle Type', thoroughfare: 'Commonwealth Avenue', record_type: 'detail', vehicle_type: 'Motorcycles', baseline_year: 2013, aadt_baseline: 28900, aadt_2023: 78450, growth_volume: 49550, growth_percentage: 171.5, source_file: 'table_5_aadt_20261211.csv' },
    { source_table: 5, table_description: 'AADT by Vehicle Type', thoroughfare: 'Commonwealth Avenue', record_type: 'detail', vehicle_type: 'PUB', baseline_year: 2013, aadt_baseline: 9800, aadt_2023: 7200, growth_volume: -2600, growth_percentage: -26.5, source_file: 'table_5_aadt_20261211.csv' },
    { source_table: 5, table_description: 'AADT by Vehicle Type', thoroughfare: 'Commonwealth Avenue', record_type: 'grand_total', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 138500, aadt_2023: 210450, growth_volume: 71950, growth_percentage: 51.9, source_file: 'table_5_aadt_20261211.csv' },

    { source_table: 6, table_description: 'AADT by Vehicle Type', thoroughfare: 'EDSA', record_type: 'detail', vehicle_type: 'Car', baseline_year: 2013, aadt_baseline: 89200, aadt_2023: 105400, growth_volume: 16200, growth_percentage: 18.2, source_file: 'table_6_aadt_20261211.csv' },
    { source_table: 6, table_description: 'AADT by Vehicle Type', thoroughfare: 'EDSA', record_type: 'detail', vehicle_type: 'PUJ', baseline_year: 2013, aadt_baseline: 12400, aadt_2023: 9800, growth_volume: -2600, growth_percentage: -21.0, source_file: 'table_6_aadt_20261211.csv' },
    { source_table: 6, table_description: 'AADT by Vehicle Type', thoroughfare: 'EDSA', record_type: 'detail', vehicle_type: 'Motorcycles', baseline_year: 2013, aadt_baseline: 45100, aadt_2023: 128700, growth_volume: 83600, growth_percentage: 185.4, source_file: 'table_6_aadt_20261211.csv' },
    { source_table: 6, table_description: 'AADT by Vehicle Type', thoroughfare: 'EDSA', record_type: 'grand_total', vehicle_type: 'All', baseline_year: 2013, aadt_baseline: 231450, aadt_2023: 278920, growth_volume: 47470, growth_percentage: 20.5, source_file: 'table_6_aadt_20261211.csv' },
  ],

  // OSM road network summary by highway class
  roads: [
    { highway: 'residential', segment_count: 89234, named_segment_count: 45120, missing_surface_count: 31245, missing_lanes_count: 28910, surface_coverage_pct: 65.0, lanes_coverage_pct: 67.6, share_of_network_pct: 40.8 },
    { highway: 'primary', segment_count: 45120, named_segment_count: 38910, missing_surface_count: 2105, missing_lanes_count: 890, surface_coverage_pct: 95.3, lanes_coverage_pct: 98.0, share_of_network_pct: 20.6 },
    { highway: 'secondary', segment_count: 31890, named_segment_count: 26540, missing_surface_count: 4560, missing_lanes_count: 3120, surface_coverage_pct: 85.7, lanes_coverage_pct: 90.2, share_of_network_pct: 14.6 },
    { highway: 'tertiary', segment_count: 28450, named_segment_count: 22100, missing_surface_count: 8230, missing_lanes_count: 6980, surface_coverage_pct: 71.1, lanes_coverage_pct: 75.5, share_of_network_pct: 13.0 },
    { highway: 'unclassified', segment_count: 15230, named_segment_count: 5420, missing_surface_count: 9870, missing_lanes_count: 11240, surface_coverage_pct: 35.2, lanes_coverage_pct: 26.2, share_of_network_pct: 7.0 },
    { highway: 'motorway', segment_count: 2105, named_segment_count: 2085, missing_surface_count: 85, missing_lanes_count: 45, surface_coverage_pct: 96.0, lanes_coverage_pct: 97.9, share_of_network_pct: 1.0 },
    { highway: 'trunk', segment_count: 4890, named_segment_count: 4520, missing_surface_count: 680, missing_lanes_count: 210, surface_coverage_pct: 86.1, lanes_coverage_pct: 95.7, share_of_network_pct: 2.2 },
    { highway: 'footway', segment_count: 19870, named_segment_count: 810, missing_surface_count: 15420, missing_lanes_count: 18970, surface_coverage_pct: 22.4, lanes_coverage_pct: 4.5, share_of_network_pct: 0.8 },
  ],

  // Transport stops by stop_kind
  transportStops: [
    { stop_kind: 'highway=bus_stop', public_transport_class: 'stop_position', stop_count: 2845, named_stop_count: 1240, missing_public_transport_count: 890, multi_value_public_transport_count: 120, share_of_stops_pct: 55.4 },
    { stop_kind: 'amenity=bus_station', public_transport_class: 'stop_area', stop_count: 340, named_stop_count: 330, missing_public_transport_count: 5, multi_value_public_transport_count: 10, share_of_stops_pct: 6.6 },
    { stop_kind: 'highway=bus_stop', public_transport_class: 'platform', stop_count: 980, named_stop_count: 560, missing_public_transport_count: 200, multi_value_public_transport_count: 45, share_of_stops_pct: 19.1 },
    { stop_kind: 'public_transport=stop_position', public_transport_class: 'stop_position', stop_count: 420, named_stop_count: 180, missing_public_transport_count: 140, multi_value_public_transport_count: 8, share_of_stops_pct: 8.2 },
    { stop_kind: 'public_transport=stop_position', public_transport_class: 'not_set', stop_count: 554, named_stop_count: 90, missing_public_transport_count: 554, multi_value_public_transport_count: 0, share_of_stops_pct: 10.7 },
  ],

  // Data quality: attribute completeness by road class (simulated from OSM)
  roadQuality: [
    { highway: 'residential', surface_coverage: 65.0, lanes_coverage: 67.6, name_coverage: 50.6 },
    { highway: 'primary', surface_coverage: 95.3, lanes_coverage: 98.0, name_coverage: 86.2 },
    { highway: 'secondary', surface_coverage: 85.7, lanes_coverage: 90.2, name_coverage: 83.3 },
    { highway: 'tertiary', surface_coverage: 71.1, lanes_coverage: 75.5, name_coverage: 77.7 },
    { highway: 'unclassified', surface_coverage: 35.2, lanes_coverage: 26.2, name_coverage: 35.6 },
    { highway: 'motorway', surface_coverage: 96.0, lanes_coverage: 97.9, name_coverage: 99.0 },
    { highway: 'trunk', surface_coverage: 86.1, lanes_coverage: 95.7, name_coverage: 92.4 },
    { highway: 'footway', surface_coverage: 22.4, lanes_coverage: 4.5, name_coverage: 4.1 },
  ],

  // Crash density by thoroughfare (crashes per kilometer — computed)
  // NOTE: Crash data has no GPS. This aggregates by thoroughfare using
  // road-network length as a proxy denominator.
  crashDensity: [
    { thoroughfare: 'EDSA', crashes: 12450, roadLengthKm: 24.8, crashesPerKm: 502.0, highwayClass: 'primary' },
    { thoroughfare: 'Commonwealth Avenue', crashes: 9870, roadLengthKm: 12.4, crashesPerKm: 796.0, highwayClass: 'primary' },
    { thoroughfare: 'Quezon Avenue', crashes: 7230, roadLengthKm: 7.8, crashesPerKm: 927.0, highwayClass: 'primary' },
    { thoroughfare: 'Roxas Boulevard', crashes: 4120, roadLengthKm: 5.2, crashesPerKm: 792.0, highwayClass: 'primary' },
    { thoroughfare: 'Circumferential Road 5', crashes: 5890, roadLengthKm: 16.3, crashesPerKm: 361.0, highwayClass: 'primary' },
    { thoroughfare: 'Aurora Boulevard', crashes: 4560, roadLengthKm: 6.1, crashesPerKm: 747.0, highwayClass: 'secondary' },
    { thoroughfare: 'Shaw Boulevard', crashes: 3890, roadLengthKm: 4.9, crashesPerKm: 794.0, highwayClass: 'secondary' },
    { thoroughfare: 'Ortigas Avenue', crashes: 5210, roadLengthKm: 8.5, crashesPerKm: 613.0, highwayClass: 'secondary' },
  ],

  // ------------------------------------------------------------------
  // Computed KPIs
  // ------------------------------------------------------------------
  computeKPIs() {
    const crashes = this.crashes;
    const latest = crashes[crashes.length - 1];
    const previous = crashes[crashes.length - 2];
    const crashYoY = ((latest.crash_count - previous.crash_count) / previous.crash_count) * 100;

    const aadtDetail = this.aadt.filter(r => r.record_type === 'detail' && r.thoroughfare !== 'GRAND TOTAL');
    const totalBaseline = aadtDetail.reduce((s, r) => s + r.aadt_baseline, 0);
    const total2023 = aadtDetail.reduce((s, r) => s + r.aadt_2023, 0);
    const aadtGrowth = ((total2023 - totalBaseline) / totalBaseline) * 100;

    const totalSegments = this.roads.reduce((s, r) => s + r.segment_count, 0);
    const totalStops = this.transportStops.reduce((s, r) => s + r.stop_count, 0);

    // Data quality: average surface + lanes coverage across road classes
    const avgSurface = this.roadQuality.reduce((s, r) => s + r.surface_coverage, 0) / this.roadQuality.length;
    const avgLanes = this.roadQuality.reduce((s, r) => s + r.lanes_coverage, 0) / this.roadQuality.length;
    const dataQuality = Math.round((avgSurface + avgLanes) / 2);

    const totalCrashes = latest.crash_count;

    return {
      latestCrashYear: latest.year,
      latestCrashCount: latest.crash_count,
      crashYoYPct: crashYoY,
      crashYoYDirection: crashYoY >= 0 ? 'up' : 'down',
      totalSegments,
      totalStops,
      aadtGrowthPct: aadtGrowth,
      aadtGrowthDirection: aadtGrowth >= 0 ? 'up' : 'down',
      dataQualityPct: dataQuality,
      dataQualityDirection: dataQuality >= 85 ? 'up' : 'down',
      totalCrashes,
    };
  },

  // ------------------------------------------------------------------
  // Filtered data helpers
  // ------------------------------------------------------------------
  filterByVehicle(rows, vehicleType) {
    if (vehicleType === 'all') return rows;
    // Only rows for the selected vehicle type. Summary rows (vehicle_type === 'All')
    // are excluded on purpose: mixing a specific type with its own "All" totals would
    // double-count and inflate every growth figure.
    return rows.filter(r => r.vehicle_type === vehicleType);
  },

  filterByRoadClass(rows, highwayClass) {
    if (highwayClass === 'all') return rows;
    return rows.filter(r => r.highway === highwayClass);
  },

  filterCrashesByPeriod(crashes, period) {
    if (period === '2018-2024') return crashes;
    const [start, end] = period.split('-').map(Number);
    return crashes.filter(c => c.year >= start && c.year <= end);
  },

  // ------------------------------------------------------------------
  // Public API
  // ------------------------------------------------------------------
  load() {
    return {
      crashes: this.crashes,
      aadt: this.aadt,
      roads: this.roads,
      transportStops: this.transportStops,
      roadQuality: this.roadQuality,
      crashDensity: this.crashDensity,
      kpis: this.computeKPIs(),
    };
  },
};
