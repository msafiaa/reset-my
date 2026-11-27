/**
 * RESET MY - Frontend Controller & API Integration
 * Connects UI interactions seamlessly to RESET MY Flask Backend endpoints.
 */

// Tab Navigation
function switchTab(tabId) {
  document.querySelectorAll('.tab-panel').forEach(panel => panel.classList.remove('active'));
  document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('active'));

  const targetPanel = document.getElementById(tabId);
  if (targetPanel) {
    targetPanel.classList.add('active');
  }

  const targetBtn = document.querySelector(`.nav-btn[data-tab="${tabId}"]`);
  if (targetBtn) {
    targetBtn.classList.add('active');
  }

  const top = tabId === 'analytics-module' && targetPanel
    ? window.scrollY + targetPanel.getBoundingClientRect().top - document.querySelector('.header').offsetHeight - 16
    : 300;
  window.scrollTo({ top, behavior: 'smooth' });
}

document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    switchTab(btn.dataset.tab);
  });
});

const powerbiViewer = document.getElementById('powerbi-viewer');
if (powerbiViewer) {
  const frame = document.getElementById('powerbi-frame');
  const loading = document.getElementById('powerbi-loading');
  const fullscreenButton = document.getElementById('powerbi-fullscreen');
  const fullscreenStatus = document.getElementById('powerbi-fullscreen-status');
  const phases = document.querySelectorAll('.powerbi-phase');
  let selectedPhase = document.querySelector('.powerbi-phase[aria-current="true"]');

  function resizePowerBI() {
    const availableWidth = powerbiViewer.clientWidth;
    if (!availableWidth) return;

    // Keep Actual Size pages at their native width inside the iframe.
    // Leave room for viewer gutters and the Publish to Web bottom bar.
    const reportWidth = Math.max(1280 + 32, availableWidth);
    const reportHeight = Number(selectedPhase.dataset.canvasHeight) + 56 + 16;
    const widthScale = availableWidth / reportWidth;
    const scale = document.fullscreenElement === powerbiViewer
      ? Math.min(widthScale, powerbiViewer.clientHeight / reportHeight)
      : widthScale;

    powerbiViewer.style.setProperty('--report-width', reportWidth + 'px');
    powerbiViewer.style.setProperty('--report-height', reportHeight + 'px');
    powerbiViewer.style.setProperty('--report-scale', scale);
    powerbiViewer.dataset.scaled = '';
  }

  phases.forEach(phase => {
    phase.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      selectedPhase.removeAttribute('aria-current');
      selectedPhase = phase;
      selectedPhase.setAttribute('aria-current', 'true');
      frame.title = 'RESET MY Power BI report ? ' + phase.dataset.phase;
      loading.hidden = false;
      resizePowerBI();
    });
  });

  new ResizeObserver(resizePowerBI).observe(powerbiViewer);
  document.addEventListener('fullscreenchange', resizePowerBI);

  if (document.fullscreenEnabled && powerbiViewer.requestFullscreen) {
    fullscreenButton.hidden = false;
    fullscreenButton.addEventListener('click', async () => {
      fullscreenStatus.textContent = '';
      try {
        await powerbiViewer.requestFullscreen();
      } catch {
        fullscreenStatus.textContent = 'Fullscreen is unavailable. Open the full report for a larger view.';
      }
    });
  }
}

// -----------------------------------------------------------------------------
// PROFILE DEFINITIONS & PRESETS
// -----------------------------------------------------------------------------
const PROFILES = {
  working_household: {
    income: 140,
    days: 10,
    damage: 4500,
    expenses: 60,
    savings: 3500,
    assistance: 1000,
  },
  gig_worker: {
    income: 120,
    days: 12,
    damage: 2500,
    expenses: 45,
    savings: 1200,
    assistance: 1000,
  },
  small_business: {
    income: 350,
    days: 14,
    damage: 12000,
    expenses: 120,
    savings: 6000,
    assistance: 2000,
  },
  student: {
    income: 35,
    days: 8,
    damage: 2800,
    expenses: 35,
    savings: 600,
    assistance: 500,
  },
  custom: {
    income: 120,
    days: 10,
    damage: 4000,
    expenses: 60,
    savings: 3500,
    assistance: 1000,
  }
};

let currentProfile = 'working_household';

function selectProfile(profileKey) {
  currentProfile = profileKey;
  document.querySelectorAll('.profile-btn').forEach(b => b.classList.remove('active'));
  const activeBtn = document.querySelector(`.profile-btn[data-profile="${profileKey}"]`);
  if (activeBtn) activeBtn.classList.add('active');

  const p = PROFILES[profileKey];
  if (p) {
    document.getElementById('inputIncome').value = p.income;
    document.getElementById('inputDays').value = p.days;
    document.getElementById('inputDamage').value = p.damage;
    document.getElementById('inputExpenses').value = p.expenses;
    document.getElementById('inputSavings').value = p.savings;
    document.getElementById('inputAssistance').value = p.assistance;
  }

  runLiveSimulation();
}

// -----------------------------------------------------------------------------
// MODULE 3 & 4: LIFE DISRUPTION SIMULATOR & DOMINO EFFECT
// -----------------------------------------------------------------------------
async function runLiveSimulation() {
  const income = parseFloat(document.getElementById('inputIncome').value);
  const days = parseInt(document.getElementById('inputDays').value);
  const damage = parseFloat(document.getElementById('inputDamage').value);
  const expenses = parseFloat(document.getElementById('inputExpenses').value);
  const savings = parseFloat(document.getElementById('inputSavings').value);
  const assistance = parseFloat(document.getElementById('inputAssistance').value);

  // Update slider badge labels
  document.getElementById('valIncome').textContent = `RM ${income.toLocaleString()}`;
  document.getElementById('valDays').textContent = `${days} days`;
  document.getElementById('valDamage').textContent = `RM ${damage.toLocaleString()}`;
  document.getElementById('valExpenses').textContent = `RM ${expenses.toLocaleString()}`;
  document.getElementById('valSavings').textContent = `RM ${savings.toLocaleString()}`;
  document.getElementById('valAssistance').textContent = `RM ${assistance.toLocaleString()}`;

  const payload = {
    profile_id: currentProfile,
    daily_income_lost: income,
    disruption_days: days,
    physical_damage: damage,
    additional_daily_expenses: expenses,
    emergency_savings: savings,
    assumed_financial_assistance: assistance,
  };

  try {
    const res = await fetch('/api/simulator/calculate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const json = await res.json();
    if (json.status === 'success') {
      updateSimulatorUI(json.data);
    }
  } catch (err) {
    console.error('Simulation error:', err);
  }
}

function updateSimulatorUI(data) {
  const cost = data.disruption_cost_breakdown;
  const funds = data.recovery_funds_breakdown;
  const pos = data.financial_position;
  const rrs = data.recovery_readiness_assessment;
  const domino = data.domino_effects;

  // Breakdown values
  document.getElementById('outDamage').textContent = `RM ${cost.physical_damage_rm.toLocaleString('en-MY', {minimumFractionDigits: 2})}`;
  document.getElementById('outIncomeLoss').textContent = `RM ${cost.income_loss_rm.toLocaleString('en-MY', {minimumFractionDigits: 2})}`;
  document.getElementById('outExpenses').textContent = `RM ${cost.additional_expenses_rm.toLocaleString('en-MY', {minimumFractionDigits: 2})}`;
  document.getElementById('outTotalLoss').textContent = `RM ${cost.total_disruption_cost_rm.toLocaleString('en-MY', {minimumFractionDigits: 2})}`;

  document.getElementById('outAvailableFunds').textContent = `RM ${funds.total_available_funds_rm.toLocaleString('en-MY', {minimumFractionDigits: 2})}`;
  document.getElementById('outFundingGap').textContent = `RM ${pos.funding_gap_rm.toLocaleString('en-MY', {minimumFractionDigits: 2})}`;

  // RRS Display
  const circle = document.getElementById('rrsCircle');
  const num = document.getElementById('rrsNumber');
  const badge = document.getElementById('rrsTierBadge');
  const title = document.getElementById('rrsTierTitle');
  const adv = document.getElementById('rrsAdvisoryText');

  num.textContent = `${rrs.recovery_readiness_score}%`;
  circle.style.borderColor = rrs.tier.color_hex;
  badge.textContent = rrs.tier.code;
  badge.style.backgroundColor = rrs.tier.color_hex;
  title.textContent = rrs.tier.name;
  adv.textContent = rrs.tier.advisory_action;

  // Domino Cascade Chain
  const chainCont = document.getElementById('dominoChain');
  chainCont.innerHTML = '';
  domino.cascade_chain.forEach(node => {
    const el = document.createElement('div');
    el.className = 'domino-node';
    el.innerHTML = `
      <div class="domino-tier">Tier ${node.tier}: ${node.stage}</div>
      <div class="domino-stage">${node.trigger}</div>
      <div class="domino-consequence">${node.consequence}</div>
      <span class="badge mt-2" style="background:#334155; color:#94a3b8;">Severity: ${node.severity}</span>
    `;
    chainCont.appendChild(el);
  });

  document.getElementById('dominoInsight').innerHTML = `
    <strong>Cascading Disruption Index: ${domino.cascading_disruption_index} / 100</strong><br>
    ${domino.cascading_insight}
  `;
}

function sendToPlanner() {
  const gapText = document.getElementById('outFundingGap').textContent.replace(/[^0-9.]/g, '');
  const gap = parseFloat(gapText) || 4000;
  document.getElementById('planUnfunded').value = gap;
  switchTab('recovery-module');
  runRecoveryPlan();
}

// -----------------------------------------------------------------------------
// MODULE 5: RESET RECOVERY PLANNER
// -----------------------------------------------------------------------------
async function runRecoveryPlan() {
  const unfunded = parseFloat(document.getElementById('planUnfunded').value) || 0;
  const assist = parseFloat(document.getElementById('planAssistance').value) || 0;
  const monthly = parseFloat(document.getElementById('planMonthly').value) || 500;

  const payload = {
    unfunded_recovery_costs: unfunded,
    additional_financial_assistance: assist,
    monthly_amount_available: monthly,
  };

  try {
    const res = await fetch('/api/recovery/plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const json = await res.json();
    if (json.status === 'success') {
      updateRecoveryUI(json.data);
    }
  } catch (err) {
    console.error('Recovery planning error:', err);
  }
}

function updateRecoveryUI(data) {
  const period = data.estimated_recovery_period_months;
  const stat = document.getElementById('recoveryPeriodStat');
  const rem = document.getElementById('remainingRequirementStat');
  const milestones = document.getElementById('milestonesList');
  const stressBox = document.getElementById('stressScenariosBox');
  const phasesCont = document.getElementById('recoveryPhases');

  if (period === 0) {
    stat.textContent = '0 Months';
    stat.className = 'stat-big text-green';
    rem.textContent = 'Fully Funded (No Unfunded Gap)';
  } else if (period === -1) {
    stat.textContent = 'Indefinite';
    stat.className = 'stat-big text-red';
    rem.textContent = 'Monthly contribution is RM 0; external grant required.';
  } else {
    stat.textContent = `${period} Months`;
    stat.className = 'stat-big text-blue';
    rem.textContent = `Remaining Requirement: RM ${data.remaining_funding_requirement_rm.toLocaleString('en-MY', {minimumFractionDigits: 2})}`;
  }

  // Milestones
  milestones.innerHTML = '';
  data.key_milestones.forEach(m => {
    const div = document.createElement('div');
    div.className = 'milestone-item';
    div.innerHTML = `
      <span><strong>Month ${m.month}:</strong> ${m.milestone}</span>
      <span class="bold text-blue">${m.pct_recovered}% (RM ${m.cumulative_repaid_rm.toLocaleString()})</span>
    `;
    milestones.appendChild(div);
  });

  // Stress Scenarios
  if (data.stress_scenarios && data.stress_scenarios.conservative_inflation_scenario) {
    const c = data.stress_scenarios.conservative_inflation_scenario;
    const a = data.stress_scenarios.accelerated_support_scenario;
    stressBox.innerHTML = `
      <div class="bold small mb-2">Sensitivity Stress-Testing:</div>
      <div class="insight-box small">
        &bull; <strong>Conservative (+20% post-disaster inflation):</strong> Extends recovery to <strong>${c.estimated_recovery_months} months</strong> (+${c.delta_months} mos) at RM ${c.monthly_contribution_rm}/mo.<br>
        &bull; <strong>Accelerated (+RM 200 side aid):</strong> Shortens recovery to <strong>${a.estimated_recovery_months} months</strong> (${a.delta_months} mos) at RM ${a.monthly_contribution_rm}/mo.
      </div>
    `;
  } else {
    stressBox.innerHTML = '';
  }

  // Checklist Phases
  phasesCont.innerHTML = '';
  data.recovery_checklist.forEach(phase => {
    const card = document.createElement('div');
    card.className = 'phase-card';
    let tasksHtml = '';
    phase.actions.forEach(act => {
      tasksHtml += `
        <div class="phase-task">
          <div class="bold">${act.task} ${act.critical ? '<span class="badge" style="background:#ef4444;color:#fff;font-size:0.65rem;">URGENT</span>' : ''}</div>
          <div class="small text-muted mt-1">${act.detail}</div>
        </div>
      `;
    });
    card.innerHTML = `
      <div class="phase-title">${phase.phase}</div>
      ${tasksHtml}
    `;
    phasesCont.appendChild(card);
  });
}

// -----------------------------------------------------------------------------
// MODULE 6: COMMUNITY RECOVERY LAB
// -----------------------------------------------------------------------------
async function runCommunitySimulation() {
  const households = parseInt(document.getElementById('commHouseholds').value) || 500;
  const budget = parseFloat(document.getElementById('commBudget').value) || 1000000;
  const avgDamage = parseFloat(document.getElementById('commAvgDamage').value) || 5000;
  const days = parseInt(document.getElementById('commDays').value) || 10;
  const pctB40 = parseFloat(document.getElementById('commPctB40').value) || 60;
  const pctM40 = parseFloat(document.getElementById('commPctM40').value) || 30;
  const pctT20 = parseFloat(document.getElementById('commPctT20').value) || 10;

  const payload = {
    affected_households: households,
    available_budget: budget,
    avg_physical_damage: avgDamage,
    avg_disruption_days: days,
    pct_b40: pctB40,
    pct_m40: pctM40,
    pct_t20: pctT20,
  };

  try {
    const res = await fetch('/api/community/allocate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const json = await res.json();
    if (json.status === 'success') {
      updateCommunityUI(json.data);
    }
  } catch (err) {
    console.error('Community simulation error:', err);
  }
}

function updateCommunityUI(data) {
  const over = data.community_overview;
  const kpiGrid = document.getElementById('commKpiGrid');
  kpiGrid.innerHTML = `
    <div class="kpi-card">
      <span class="kpi-label">Total Assistance Demand</span>
      <span class="kpi-value text-red">RM ${over.funding_status.total_assistance_demand_rm.toLocaleString()}</span>
      <span class="kpi-subtext">${over.affected_households.toLocaleString()} affected households</span>
    </div>
    <div class="kpi-card">
      <span class="kpi-label">Available Relief Pool</span>
      <span class="kpi-value text-green">RM ${over.funding_status.available_budget_rm.toLocaleString()}</span>
      <span class="kpi-subtext">${over.funding_status.overall_budget_coverage_pct}% macro coverage</span>
    </div>
  `;

  document.getElementById('policyBox').innerHTML = `
    <strong>Policy Recommendation:</strong> ${data.policy_recommendation.recommended_strategy}<br>
    <span class="small text-muted">${data.policy_recommendation.rationale}</span>
  `;

  // Strategies Table
  const tbody = document.getElementById('strategyBody');
  tbody.innerHTML = '';
  data.strategies_comparison.forEach(s => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><strong>${s.strategy_name}</strong></td>
      <td class="small text-muted">${s.concept}</td>
      <td class="bold text-green">RM ${s.allocation_per_household.b40_grant_rm.toLocaleString()}</td>
      <td>RM ${s.allocation_per_household.m40_grant_rm.toLocaleString()}</td>
      <td>RM ${s.allocation_per_household.t20_grant_rm.toLocaleString()}</td>
      <td class="bold">${s.b40_coverage_pct}%</td>
      <td><span class="badge" style="background:${s.equity_score_out_of_100 >= 80 ? '#10b981' : '#f59e0b'}; color:#0f172a;">${s.equity_score_out_of_100}</span></td>
      <td class="small">${s.implementation_complexity}</td>
    `;
    tbody.appendChild(tr);
  });
}

// -----------------------------------------------------------------------------
// MODULE 2: METMALAYSIA WEATHER FORECAST & WARNINGS
// -----------------------------------------------------------------------------
async function loadWeatherWarnings() {
  const container = document.getElementById('weatherWarningsContainer');
  try {
    const res = await fetch('/api/weather/warnings');
    const json = await res.json();
    if (!res.ok || json.status !== 'success') throw new Error('Warning feed unavailable');
    const { warnings, status } = json.data;
    const live = status === 'live';
    container.replaceChildren();
    if (!live) weatherElement(container, 'p', 'weather-feed-note',
      'The live METMalaysia feed is unavailable. Showing RESET MY practice scenarios.');
    if (!warnings.length && live) weatherElement(container, 'p', 'weather-feed-note',
      'No active warnings were returned by METMalaysia.');
    warnings.forEach(warning => renderWeatherWarning(container, warning, live));
  } catch (err) {
    container.textContent = 'Unable to load METMalaysia warnings.';
    console.error('Weather warning error:', err);
  }
}

function weatherElement(parent, tag, className, value) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (value != null) element.textContent = value;
  parent.appendChild(element);
  return element;
}

function formatWarningTime(value) {
  if (typeof value !== 'string') return '';
  if (/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? '' : new Intl.DateTimeFormat('en-MY', {
      dateStyle: 'medium', timeZone: 'Asia/Kuala_Lumpur'
    }).format(date);
  }
  if (!/^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}/.test(value)) return '';
  const iso = value.replace(' ', 'T');
  const date = new Date(/(?:Z|[+-]\d{2}:?\d{2})$/i.test(iso) ? iso : iso + '+08:00');
  if (Number.isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat('en-MY', {
    dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Kuala_Lumpur'
  }).format(date) + ' MYT';
}

const weatherGuidance = {
  marine: ['M2 8c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2M2 13c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2M2 18c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2', 'Rough seas can make boating and other marine activities hazardous.',
    'Postpone small-craft trips and water sports in the listed waters. Check port or ferry advisories before travel.'],
  rain: ['M6 15a4 4 0 1 1 1-7.9A6 6 0 0 1 18.5 8H19a3.5 3.5 0 0 1 0 7H6m2 3-1 3m6-3-1 3m6-3-1 3', 'Persistent rain can flood low-lying areas and disrupt travel.',
    'Avoid flooded roads and follow local instructions if told to evacuate.'],
  storm: ['M7 15H6a4 4 0 1 1 1-7.9A6 6 0 0 1 18.5 8H19a3.5 3.5 0 0 1 0 7h-2m-5-2-3 5h5l-3 4', 'Lightning, gusts and short bursts of heavy rain can make outdoor activity hazardous.',
    'Move into a substantial building. Stay away from open areas, isolated trees and water.'],
  wind: ['M2 8h12a2.5 2.5 0 1 0-2.5-2.5M2 12h17a2.5 2.5 0 1 0-2.5-2.5M2 16h12a2.5 2.5 0 1 1-2.5 2.5', 'Strong gusts can bring down branches and move loose objects.',
    'Secure loose items if safe and stay clear of trees and damaged power lines.'],
  other: ['M12 3 2 20h20L12 3zm0 6v4m0 3v.1', '', 'Monitor METMalaysia updates and follow instructions from local authorities.']
};

function renderWeatherWarning(container, warning, live) {
  const [icon, impact, action] = weatherGuidance[live ? warning.kind : 'rain'] || weatherGuidance.other;
  const card = weatherElement(container, 'article', 'weather-warning-card');
  const tone = { 'Bahaya (Red Alert)': 'red', 'Buruk (Orange Alert)': 'orange',
    'Waspada (Yellow Alert)': 'yellow', 'First Category': 'yellow',
    'Second Category': 'orange', 'Third Category': 'red' };
  card.dataset.severity = tone[warning.level] || 'neutral';
  const header = weatherElement(card, 'header', 'weather-alert-header');
  const svgNamespace = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(svgNamespace, 'svg');
  svg.setAttribute('class', 'weather-alert-icon');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  const path = document.createElementNS(svgNamespace, 'path');
  path.setAttribute('d', icon);
  svg.appendChild(path);
  header.appendChild(svg);
  weatherElement(header, 'h3', '', warning.type || 'Weather warning');
  weatherElement(header, 'span', 'weather-severity', warning.level || 'Severity not specified');

  const dates = [
    ['Issued', warning.issued_at], ['Bulletin valid from', warning.valid_from],
    ['Bulletin valid until', warning.valid_until]
  ].map(([label, value]) => [label, formatWarningTime(value)]).filter(([, value]) => value);
  if (dates.length) {
    const validity = weatherElement(card, 'dl', 'weather-alert-facts');
    dates.forEach(([label, value]) => {
      const fact = weatherElement(validity, 'div');
      weatherElement(fact, 'dt', '', label);
      weatherElement(fact, 'dd', '', value);
    });
  }

  const sections = warning.sections?.length ? warning.sections : [{ areas: warning.affected_areas }];
  sections.forEach(section => {
    const details = weatherElement(card, 'section', 'weather-alert-section');
    if (section.scope) weatherElement(details, 'p', 'weather-alert-label', section.scope);
    if (section.title) weatherElement(details, 'h4', '', section.title);
    if (section.period) weatherElement(details, 'p', 'weather-alert-period', section.period);
    weatherElement(details, 'h5', 'weather-alert-label mt-2', 'Affected areas');
    if (section.areas?.length) {
      const tags = weatherElement(details, 'ul', 'weather-location-tags');
      section.areas.forEach(area => weatherElement(tags, 'li', '', area));
    } else {
      weatherElement(details, 'p', 'text-muted', 'No areas available in the summary.');
    }
    if (section.metrics?.length) {
      const metrics = weatherElement(details, 'dl', 'weather-alert-facts weather-alert-metrics');
      section.metrics.forEach(metric => {
        const tile = weatherElement(metrics, 'div');
        weatherElement(tile, 'dt', '', metric.label);
        weatherElement(tile, 'dd', '', metric.value);
      });
    }
    if (section.impact) weatherElement(details, 'p', 'weather-alert-period', section.impact);
  });
  if (live && !formatWarningTime(warning.valid_until) && !sections.some(section => section.period)) {
    weatherElement(card, 'p', 'text-muted', 'Validity end unavailable.');
  }

  const guidance = weatherElement(card, 'section', 'weather-alert-guidance');
  if (impact) {
    weatherElement(guidance, 'h4', '', 'Potential impact');
    weatherElement(guidance, 'p', '', impact);
  }
  weatherElement(guidance, 'h4', '', 'RESET MY recommended safety actions');
  weatherElement(guidance, 'p', '', action);

  const official = warning.official_warning;
  if (live && (official?.en?.length || official?.bm?.length)) {
    const disclosure = weatherElement(card, 'details', 'weather-official');
    weatherElement(disclosure, 'summary', '', 'View full official warning');
    [['en', 'English'], ['bm', 'Bahasa Melayu']].forEach(([language, label]) => {
      if (!official[language]?.length) return;
      weatherElement(disclosure, 'h4', '', label);
      const original = weatherElement(disclosure, 'div', 'weather-official-text');
      original.lang = language === 'bm' ? 'ms' : 'en';
      official[language].forEach(part => weatherElement(original, 'p', '', part));
    });
  }
  const source = weatherElement(card, 'p', 'weather-alert-source', live ? 'Source ' : 'Source RESET MY practice scenario');
  if (live) weatherElement(source, 'a', '', 'METMalaysia · Malaysia Open Data').href =
    'https://developer.data.gov.my/realtime-api/weather';

  const { suggested_disruption_days: days, suggested_physical_damage_rm: damage } =
    warning.recommended_simulator_parameters || {};
  if (Number.isFinite(days) && Number.isFinite(damage)) {
    const scenario = weatherElement(card, 'section', 'weather-scenario');
    weatherElement(scenario, 'h4', '', 'Scenario simulation');
    weatherElement(scenario, 'p', 'weather-alert-label', 'RESET MY scenario assumptions');
    const values = weatherElement(scenario, 'dl', 'weather-alert-facts');
    const duration = weatherElement(values, 'div');
    weatherElement(duration, 'dt', '', 'Assumed disruption');
    weatherElement(duration, 'dd', '', `${days} ${days === 1 ? 'day' : 'days'}`);
    const loss = weatherElement(values, 'div');
    weatherElement(loss, 'dt', '', 'Assumed physical damage loss');
    weatherElement(loss, 'dd', '', new Intl.NumberFormat('en-MY', {
      style: 'currency', currency: 'MYR', maximumFractionDigits: 2, minimumFractionDigits: 0
    }).format(damage));
    const button = weatherElement(scenario, 'button', 'btn btn-outline', 'Apply Threat to Simulator');
    button.type = 'button';
    button.addEventListener('click', () => applyWeatherToSimulator(days, damage));
  }
}

function applyWeatherToSimulator(days, damage) {
  document.getElementById('inputDays').value = days;
  document.getElementById('inputDamage').value = damage;
  switchTab('simulator-module');
  runLiveSimulation();
}

async function loadStateForecast() {
  const state = document.getElementById('stateSelect').value;
  try {
    const res = await fetch(`/api/weather/forecast?state=${encodeURIComponent(state)}`);
    const json = await res.json();
    if (json.status === 'success') {
      const f = json.data.forecast;
      const g = json.data.preparedness_guidance;

      document.getElementById('stateForecastSummary').innerHTML = `
        <div class="d-flex justify-between align-center p-3" style="background:var(--bg-dark);border-radius:8px;padding:14px;">
          <div>
            <div class="bold" style="font-size:1.1rem;">${f.state} (${f.station})</div>
            <div class="text-muted small">${f.current_weather}</div>
          </div>
          <div class="text-right">
            <span class="bold" style="font-size:1.8rem;">${f.temperature_c}&deg;C</span>
            <div class="small text-muted">${f.humidity_pct}% Humidity</div>
          </div>
        </div>
      `;

      const checklistCont = document.getElementById('weatherChecklist');
      checklistCont.innerHTML = '';
      g.forEach(item => {
        const li = document.createElement('li');
        li.innerHTML = `<strong>${item.action}:</strong> ${item.detail}`;
        checklistCont.appendChild(li);
      });
    }
  } catch (err) {
    console.error('Forecast error:', err);
  }
}

// -----------------------------------------------------------------------------
// MODULE 1: HISTORICAL LOSSES & DISASTER AFFORDABILITY
// -----------------------------------------------------------------------------
async function loadNationalOverview() {
  try {
    const res = await fetch('/api/analytics/overview');
    const json = await res.json();
    if (json.status === 'success') {
      const data = json.data;

      // Render historical trend bars
      const trendBars = document.getElementById('trendBars');
      trendBars.innerHTML = '';
      const maxLoss = 6112500000;
      data.annual_totals.forEach(row => {
        const pctWidth = Math.max(8, (row.loss_rm / maxLoss) * 100);
        const div = document.createElement('div');
        div.className = 'trend-row';
        div.innerHTML = `
          <span class="trend-year">${row.year}</span>
          <div class="trend-bar-track">
            <div class="trend-bar-fill" style="width: ${pctWidth}%;"></div>
          </div>
          <span class="trend-val">${row.loss_fmt}</span>
        `;
        trendBars.appendChild(div);
      });

      // Render categories
      const catList = document.getElementById('categoryList');
      catList.innerHTML = '';
      data.categories_2025.forEach(cat => {
        const div = document.createElement('div');
        div.className = 'cat-item';
        div.innerHTML = `
          <span>${cat.damage_category}</span>
          <span class="bold text-blue">${cat.original_unit} ${cat.loss_amount_original}</span>
        `;
        catList.appendChild(div);
      });
    }
  } catch (err) {
    console.error('Overview error:', err);
  }
}

async function loadAffordability() {
  const loss = parseFloat(document.getElementById('affordabilityInput').value) || 5000;
  try {
    const res = await fetch(`/api/analytics/disaster-affordability?loss_rm=${loss}`);
    const json = await res.json();
    if (json.status === 'success') {
      const data = json.data;
      document.getElementById('affordabilityInsight').innerHTML = `
        <strong>Analytical Finding:</strong> ${data.disparity_insight}
      `;

      const tbody = document.getElementById('affordabilityBody');
      tbody.innerHTML = '';
      data.decile_breakdown.forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td><strong>${row.decile}</strong></td>
          <td><span class="badge-pill">${row.broad_group}</span></td>
          <td>RM ${row.median_monthly_income_rm.toLocaleString()}</td>
          <td class="bold ${row.months_of_income_required >= 1.5 ? 'text-red' : 'text-blue'}">${row.months_of_income_required} months</td>
          <td>${row.pct_of_annual_income}%</td>
          <td><span class="badge" style="background:${row.burden_severity === 'Catastrophic' ? '#ef4444' : (row.burden_severity === 'High' ? '#f59e0b' : '#10b981')}; color:#fff;">${row.burden_severity}</span></td>
        `;
        tbody.appendChild(tr);
      });
    }
  } catch (err) {
    console.error('Affordability error:', err);
  }
}

// -----------------------------------------------------------------------------
// INITIALIZATION ON PAGE LOAD
// -----------------------------------------------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  loadNationalOverview();
  loadAffordability();
  loadWeatherWarnings();
  loadStateForecast();
  selectProfile('working_household');
  runRecoveryPlan();
  runCommunitySimulation();
});
