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
  try {
    const res = await fetch('/api/weather/warnings');
    const json = await res.json();
    if (json.status === 'success') {
      const container = document.getElementById('weatherWarningsContainer');
      container.innerHTML = '';
      json.data.warnings.forEach(w => {
        const div = document.createElement('div');
        div.className = `weather-warning-card ${w.level.includes('Red') ? '' : (w.level.includes('Orange') ? 'orange' : 'yellow')}`;
        div.innerHTML = `
          <div class="d-flex justify-between align-center">
            <strong>${w.type}</strong>
            <span class="badge" style="background:${w.color_hex}; color:#fff;">${w.level}</span>
          </div>
          <div class="small mt-2"><strong>Areas Affected:</strong> ${w.affected_areas.join(', ')}</div>
          <div class="small text-muted mt-1">${w.severity_description} &bull; Valid: ${w.valid_until}</div>
          <button class="btn btn-sm btn-outline mt-2" onclick="applyWeatherToSimulator(${w.recommended_simulator_parameters.suggested_disruption_days}, ${w.recommended_simulator_parameters.suggested_physical_damage_rm})">
            Apply Threat to Simulator (${w.recommended_simulator_parameters.suggested_disruption_days}d / RM ${w.recommended_simulator_parameters.suggested_physical_damage_rm}) &rarr;
          </button>
        `;
        container.appendChild(div);
      });
    }
  } catch (err) {
    console.error('Weather warning error:', err);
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
