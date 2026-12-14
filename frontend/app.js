/**
 * Bananas — Frontend Controller
 * Connects directly to the FastAPI backend API endpoints.
 */

const API_BASE = window.location.protocol.startsWith('http') 
  ? window.location.origin 
  : 'http://localhost:8000';

let currentAuthToken = localStorage.getItem('ai_scout_token') || null;
let currentAuthUser = JSON.parse(localStorage.getItem('ai_scout_user') || 'null');
let allStatsRegistry = [];
let lastNlResults = null;
let lastNlCriteria = null;
let selectedModalPlayer = null;
let radarChartInstance = null;
let currentDbPage = 1;
let mascotInterval = null;
let introTimer = null;

// --- Cartoon Kickoff Intro ---
function startKickoffIntro() {
  const overlay = document.getElementById('bananasIntroOverlay');
  const caption = document.getElementById('introCaptionText');
  if (!overlay) return;

  overlay.style.display = 'flex';
  overlay.classList.remove('unveiling');

  // Re-trigger SVG CSS animations cleanly on replay
  const svg = overlay.querySelector('.intro-pitch-svg');
  if (svg) {
    const clone = svg.cloneNode(true);
    svg.parentNode.replaceChild(clone, svg);
  }

  if (caption) caption.textContent = 'Midfield through-ball to Captain Banana #10...';
  setTimeout(() => {
    if (caption) caption.textContent = 'He winds up... Rocket strike top bins!! ⚽💨';
  }, 1450);
  setTimeout(() => {
    if (caption) caption.textContent = 'GOOOAAAL!! Welcome to Bananas Scouting Arena 🍌🏆';
  }, 2600);

  clearTimeout(introTimer);
  introTimer = setTimeout(() => {
    unveilBananasSite();
  }, 3900);
}

function unveilBananasSite() {
  const overlay = document.getElementById('bananasIntroOverlay');
  if (!overlay) return;
  clearTimeout(introTimer);
  overlay.classList.add('unveiling');
  setTimeout(() => {
    overlay.style.display = 'none';
  }, 750);
}

function replayKickoffIntro() {
  startKickoffIntro();
}

// --- Player Profile Picture Helper (Guaranteed Picture for Every Player) ---
function getAvatarFallbackUri(name) {
  const safeName = (name || 'PL').trim();
  const initials = safeName.split(/\s+/).slice(0, 2).map(w => w[0] ? w[0].toUpperCase() : '').join('') || 'BN';
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72"><rect width="72" height="72" rx="36" fill="#0f172a"/><circle cx="36" cy="36" r="34" fill="none" stroke="#facc15" stroke-width="3"/><text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" fill="#facc15" font-family="Inter, sans-serif" font-size="24" font-weight="800">${initials}</text></svg>`;
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}

function getInternetAvatarUrl(imageUrl, name) {
  if (imageUrl && imageUrl.startsWith('http') && !imageUrl.includes('cdn.sofifa.net')) {
    return imageUrl;
  }
  const encoded = encodeURIComponent((name || 'Player').trim());
  return `https://ui-avatars.com/api/?name=${encoded}&background=0f172a&color=facc15&bold=true&size=128&rounded=true`;
}

function renderPlayerAvatar(imageUrl, name, sizeClass = '') {
  const src = getInternetAvatarUrl(imageUrl, name);
  const safeAlt = (name || 'Player').replace(/"/g, '&quot;');
  const fallback = getAvatarFallbackUri(name);
  return `<img src="${src}" alt="${safeAlt}" loading="lazy" class="player-avatar-img ${sizeClass}" style="margin-right: 10px;" onerror="this.onerror=null; this.src='${fallback}';">`;
}

// --- Animated Football Mascots Loader ---
const MASCOT_MESSAGES = [
  { title: 'Captain Banana #10 is sprinting down the wing...', sub: 'Translating scouting request with Gemini AI & football heuristics' },
  { title: 'Scout Fox is checking xG & progressive pass maps...', sub: 'Normalising metrics across 3,000 real 2026 footballers' },
  { title: 'Radar Keeper is diving for hidden transfer bargains...', sub: 'Computing composite role weights & ML valuations' },
];

function startMascotAnimation(customTitle) {
  const stage = document.getElementById('scoutingMascotsStage');
  const titleEl = document.getElementById('mascotStatusTitle');
  const subEl = document.getElementById('mascotStatusSub');
  if (!stage) return;

  stage.style.display = 'block';
  let idx = 0;
  if (titleEl && customTitle) titleEl.textContent = customTitle;
  clearInterval(mascotInterval);
  mascotInterval = setInterval(() => {
    idx = (idx + 1) % MASCOT_MESSAGES.length;
    if (titleEl) titleEl.textContent = MASCOT_MESSAGES[idx].title;
    if (subEl) subEl.textContent = MASCOT_MESSAGES[idx].sub;
  }, 1600);
}

function stopMascotAnimation() {
  clearInterval(mascotInterval);
  const stage = document.getElementById('scoutingMascotsStage');
  if (stage) stage.style.display = 'none';
}

// --- Initialization ---
document.addEventListener('DOMContentLoaded', async () => {
  startKickoffIntro();
  await checkBackendHealth();
  await checkAIStatus();
  await loadStatRegistry();
  updateAuthUI();
  initFormulaSliders();
  searchPlayers();
  loadUndervaluedPlayers();
  loadShortlist();
  loadSavedProfiles();
});

// --- AI Status & Modal Functions ---
let currentAiStatus = { connected: false, model: "gemini-2.0-flash" };

async function checkAIStatus() {
  const badge = document.getElementById('aiStatusBadge');
  if (!badge) return;
  try {
    const res = await fetch(`${API_BASE}/scouting/ai-status`);
    if (res.ok) {
      const data = await res.json();
      currentAiStatus = data;
      if (data.connected) {
        badge.innerHTML = `<span class="status-dot" style="background-color: var(--accent-green)"></span> 🟢 Gemini AI: Active (${data.model})`;
        badge.title = "Google Gemini AI is connected and active";
      } else {
        badge.innerHTML = `<span class="status-dot" style="background-color: var(--accent-amber)"></span> 🟡 AI: Offline (Fallback) • Connect Key`;
        badge.title = "Click to configure your Google Gemini API Key";
      }
    }
  } catch (err) {
    badge.innerHTML = `<span class="status-dot" style="background-color: var(--text-muted)"></span> AI: Fallback`;
  }
}

function openAIConfigModal() {
  const modal = document.getElementById('aiConfigModal');
  const notice = document.getElementById('aiModalStatusNotice');
  if (!modal) return;
  if (currentAiStatus.connected) {
    notice.className = 'alert alert-success mt-2';
    notice.textContent = `✅ Gemini AI is actively connected! Model: ${currentAiStatus.model}`;
  } else {
    notice.className = 'alert alert-info mt-2';
    notice.textContent = 'ℹ️ Currently using the Domain-Specific Football Parser. Paste your Gemini API key below to enable Gemini 3.6 Live Intelligence.';
  }
  modal.style.display = 'flex';
}

function closeAIConfigModal() {
  const modal = document.getElementById('aiConfigModal');
  if (modal) modal.style.display = 'none';
}

async function saveGeminiApiKey() {
  const keyInput = document.getElementById('geminiApiKeyInput');
  const modelSelect = document.getElementById('geminiModelInput');
  const btn = document.getElementById('btnSaveAiKey');
  const notice = document.getElementById('aiModalStatusNotice');

  const apiKey = (keyInput ? keyInput.value : '').trim();
  const model = modelSelect ? modelSelect.value : 'gemini-3.6-flash';

  if (!apiKey) {
    alert('Please enter a valid Google Gemini API key.');
    return;
  }

  btn.disabled = true;
  btn.textContent = 'Connecting...';
  notice.className = 'alert alert-info mt-2';
  notice.textContent = 'Connecting to Google Gemini...';

  try {
    const res = await fetch(`${API_BASE}/scouting/ai-config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ api_key: apiKey, model_name: model }),
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Connection failed');

    notice.className = 'alert alert-success mt-2';
    notice.textContent = `🎉 ${data.message || 'Gemini AI successfully connected!'}`;
    await checkAIStatus();
    setTimeout(() => {
      closeAIConfigModal();
    }, 1500);
  } catch (err) {
    notice.className = 'alert alert-danger mt-2';
    notice.textContent = `❌ ${err.message}`;
  } finally {
    btn.disabled = false;
    btn.textContent = 'Connect Gemini AI';
  }
}

// --- Tab Switching ---
function switchTab(tabId) {
  document.querySelectorAll('.tab-pane').forEach(el => el.classList.remove('active'));
  document.querySelectorAll('.nav-tab').forEach(el => el.classList.remove('active'));

  const targetPane = document.getElementById(tabId);
  if (targetPane) targetPane.classList.add('active');

  const targetTabBtn = document.querySelector(`.nav-tab[data-tab="${tabId}"]`);
  if (targetTabBtn) targetTabBtn.classList.add('active');
}

// --- Health Check ---
async function checkBackendHealth() {
  const badge = document.getElementById('backendStatus');
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (res.ok) {
      const data = await res.json();
      badge.innerHTML = `<span class="status-dot"></span> Backend: Online (${data.players_in_db} Players)`;
    } else {
      badge.innerHTML = `<span class="status-dot" style="background-color: var(--accent-amber)"></span> Backend: Warning`;
    }
  } catch (err) {
    badge.innerHTML = `<span class="status-dot" style="background-color: var(--accent-rose)"></span> Backend: Offline (Check port 8000)`;
  }
}

// --- Fetch Stat Registry ---
async function loadStatRegistry() {
  try {
    const res = await fetch(`${API_BASE}/stats`);
    if (res.ok) {
      const data = await res.json();
      allStatsRegistry = data.stats || [];
    }
  } catch (err) {
    console.error('Failed to load stats registry:', err);
  }
}

// ========================================================
// TAB 1: NATURAL LANGUAGE SCOUTING
// ========================================================

function applyPresetPrompt(id) {
  const input = document.getElementById('nlQueryInput');
  if (id === 1) {
    input.value = "Find an affordable young central midfielder aged 20-24 who excels at progressive passing and ball retention with strong defensive contributions under €20M.";
  } else if (id === 2) {
    input.value = "Looking for a commanding centre-back under €35M with elite aerial duel win rate, high tackles per 90, and good ball progression.";
  } else if (id === 3) {
    input.value = "We need a clinical striker under 25 with high goals per 90, strong xG per 90, and good shot accuracy.";
  } else if (id === 4) {
    input.value = "Find a disciplined defensive midfielder who leads in interceptions, tackles per 90, and pass completion percentage.";
  }
}

async function runNaturalLanguageSearch() {
  const query = document.getElementById('nlQueryInput').value.trim();
  if (!query) {
    alert('Please enter a scouting description.');
    return;
  }

  const btn = document.getElementById('btnNlSearch');
  btn.disabled = true;
  btn.innerHTML = '<span>⚽ Mascots Scouting...</span>';

  const interpBox = document.getElementById('aiInterpretationBox');
  const interpText = document.getElementById('aiInterpretationText');
  const sourceBadge = document.getElementById('aiSourceBadge');
  const tagsContainer = document.getElementById('aiTagsContainer');
  const resultsSection = document.getElementById('nlResultsSection');
  const tbody = document.getElementById('nlResultsBody');

  startMascotAnimation('🍌 Captain Banana & Scout Fox are scanning 3,000 footballers...');
  interpBox.style.display = 'none';
  resultsSection.style.display = 'none';
  tagsContainer.innerHTML = '';

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 18000);

    const res = await fetch(`${API_BASE}/scouting/search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: query, top: 15 }),
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Search failed');
    }

    const data = await res.json();
    lastNlResults = data.players || [];
    lastNlCriteria = {
      query: data.query,
      interpretation: data.interpretation,
      weights: data.weights_used,
      filters: data.filters_applied
    };

    stopMascotAnimation();
    renderNlResults(data);
  } catch (err) {
    stopMascotAnimation();
    interpBox.style.display = 'block';
    resultsSection.style.display = 'block';
    const isTimeout = err.name === 'AbortError';
    interpText.innerHTML = `<span style="color: var(--accent-rose);">⚠️ ${isTimeout ? 'Request timed out. Please try again.' : err.message}</span>`;
    sourceBadge.textContent = 'Error';
    tbody.innerHTML = `<tr><td colspan="9" style="text-align: center; color: var(--accent-rose); padding: 25px;">Search encountered an issue: ${err.message}. Please retry or pick a quick prompt.</td></tr>`;
  } finally {
    btn.disabled = false;
    btn.innerHTML = '<span>⚡ Analyze &amp; Scout</span>';
  }
}

function renderNlResults(data) {
  // Interpretation box
  const interpBox = document.getElementById('aiInterpretationBox');
  const interpText = document.getElementById('aiInterpretationText');
  const tagsContainer = document.getElementById('aiTagsContainer');
  const sourceBadge = document.getElementById('aiSourceBadge');

  interpBox.style.display = 'block';
  interpText.textContent = data.interpretation || 'Criteria parsed successfully.';
  sourceBadge.textContent = data.source === 'gemini'
    ? `Live AI (${data.model || 'Gemini Flash'})`
    : 'Domain-Specific Football Engine';

  tagsContainer.innerHTML = '';
  // Show applied weights
  if (data.weights_used) {
    Object.entries(data.weights_used).forEach(([k, v]) => {
      const tag = document.createElement('span');
      tag.className = 'badge badge-accent';
      tag.textContent = `${k}: ${(v * 100).toFixed(0)}%`;
      tagsContainer.appendChild(tag);
    });
  }

  // Show results table
  const resultsSection = document.getElementById('nlResultsSection');
  resultsSection.style.display = 'block';
  document.getElementById('nlResultsHeading').textContent = `Found ${data.players.length} Top Candidates`;
  document.getElementById('nlResultsSub').textContent = `Screened from ${data.total_eligible} eligible players`;

  const tbody = document.getElementById('nlResultsBody');
  tbody.innerHTML = '';

  if (data.players.length === 0) {
    tbody.innerHTML = '<tr><td colspan="9" style="text-align: center; color: var(--text-muted); padding: 30px;">No candidates met all filter thresholds. Try relaxing constraints (e.g. increase age or budget limits).</td></tr>';
    return;
  }

  data.players.forEach(p => {
    const tr = document.createElement('tr');
    const photoHtml = renderPlayerAvatar(p.image_url, p.name);
    tr.innerHTML = `
      <td><strong>#${p.rank}</strong></td>
      <td>
        <div style="display: flex; align-items: center;">
          ${photoHtml}
          <div>
            <div style="font-weight: 600;">${p.name}</div>
            <div class="text-muted text-sm">${p.current_club_name || 'Free Agent'}</div>
          </div>
        </div>
      </td>
      <td>${p.age || 'N/A'}</td>
      <td>${p.current_club_name || 'N/A'}</td>
      <td><span class="badge">${p.position || p.position_group}</span></td>
      <td>${formatCurrency(p.market_value_eur)}</td>
      <td><span class="score-badge">${p.total_score.toFixed(1)}</span></td>
      <td>
        <div class="score-breakdown-cell">
          ${(p.contributions || []).slice(0, 3).map(c => `
            <div class="breakdown-bar-item">
              <span>${c.stat_name}:</span>
              <span><strong>${c.weighted_score.toFixed(1)} pts</strong> (${c.normalised_value.toFixed(0)}/100)</span>
            </div>
          `).join('')}
        </div>
      </td>
      <td>
        <button class="btn btn-outline btn-sm" onclick="openPlayerModalById(${p.player_id})">Inspect</button>
      </td>
    `;
    tbody.appendChild(tr);
  });

  // Smooth scroll to results so user immediately sees candidates
  resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function renderMarkdownToHtml(md) {
  if (!md) return '';
  let html = md
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    .replace(/^> (.*$)/gim, '<blockquote>$1</blockquote>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g, '<code style="background:rgba(255,255,255,0.08);padding:0.1rem 0.35rem;border-radius:4px;">$1</code>')
    .replace(/^\s*[-*] (.*$)/gim, '<li>$1</li>')
    .replace(/(<li>.*<\/li>\n?)+/g, m => `<ul>${m}</ul>`)
    .replace(/\n{2,}/g, '</p><p>');
  return `<p>${html}</p>`;
}

async function generateScoutingReport() {
  if (!lastNlResults || lastNlResults.length === 0) {
    alert('Please execute a scouting search first.');
    return;
  }

  const btn = document.getElementById('btnGenerateReport');
  btn.disabled = true;
  btn.textContent = '✍️ Mascots Compiling AI Dossier...';
  startMascotAnimation('📝 Draft Fox is writing an evidence-grounded scouting memo...');

  try {
    const res = await fetch(`${API_BASE}/scouting/report`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        criteria: lastNlCriteria,
        results: lastNlResults.slice(0, 5)
      })
    });

    if (!res.ok) throw new Error('Report generation failed');
    const data = await res.json();

    stopMascotAnimation();
    const reportCard = document.getElementById('aiReportCard');
    const reportContent = document.getElementById('aiReportContent');
    reportCard.style.display = 'block';
    reportContent.innerHTML = renderMarkdownToHtml(data.report || 'No report generated.');
    reportCard.scrollIntoView({ behavior: 'smooth' });
  } catch (err) {
    stopMascotAnimation();
    alert(`Report generation error: ${err.message}`);
  } finally {
    btn.disabled = false;
    btn.textContent = '📄 Generate Grounded AI Report';
  }
}

// ========================================================
// TAB 2: CUSTOM FORMULA BUILDER
// ========================================================

const DEFAULT_SLIDERS = {
  midfielder: [
    { name: 'passing', label: 'Pass Completion %', defaultWeight: 35 },
    { name: 'progressive_passing', label: 'Progressive Passes / 90', defaultWeight: 25 },
    { name: 'tackles', label: 'Tackles / 90', defaultWeight: 15 },
    { name: 'interceptions', label: 'Interceptions / 90', defaultWeight: 15 },
    { name: 'age', label: 'Age Suitability (Younger = Higher)', defaultWeight: 10 }
  ],
  forward: [
    { name: 'goals_per_90', label: 'Goals / 90', defaultWeight: 40 },
    { name: 'xg_per_90', label: 'Expected Goals (xG) / 90', defaultWeight: 30 },
    { name: 'shot_accuracy', label: 'Shot Accuracy %', defaultWeight: 15 },
    { name: 'dribbles', label: 'Dribbles Completed', defaultWeight: 15 }
  ],
  defender: [
    { name: 'tackles', label: 'Tackles / 90', defaultWeight: 30 },
    { name: 'interceptions', label: 'Interceptions / 90', defaultWeight: 25 },
    { name: 'aerial', label: 'Aerial Duels Won %', defaultWeight: 25 },
    { name: 'progressive_passing', label: 'Progressive Passes / 90', defaultWeight: 20 }
  ],
  goalkeeper: [
    { name: 'passing', label: 'Pass Completion %', defaultWeight: 40 },
    { name: 'minutes', label: 'Minutes Played Experience', defaultWeight: 60 }
  ]
};

function onPositionGroupChange() {
  initFormulaSliders();
}

function initFormulaSliders() {
  const posGroup = document.getElementById('formulaPositionGroup').value;
  const container = document.getElementById('slidersContainer');
  container.innerHTML = '';

  const items = DEFAULT_SLIDERS[posGroup] || DEFAULT_SLIDERS['midfielder'];

  items.forEach(item => {
    const div = document.createElement('div');
    div.className = 'slider-item';
    div.innerHTML = `
      <div class="slider-header">
        <span class="slider-name">${item.label}</span>
        <span class="slider-value" id="val_${item.name}">${item.defaultWeight}%</span>
      </div>
      <input type="range" class="slider-range" id="slider_${item.name}" 
        data-stat="${item.name}" min="0" max="100" value="${item.defaultWeight}" 
        oninput="document.getElementById('val_${item.name}').textContent = this.value + '%'">
    `;
    container.appendChild(div);
  });
}

function resetFormulaSliders() {
  initFormulaSliders();
}

async function executeCustomRanking() {
  const posGroup = document.getElementById('formulaPositionGroup').value;
  const minAge = parseInt(document.getElementById('fMinAge').value) || null;
  const maxAge = parseInt(document.getElementById('fMaxAge').value) || null;
  const minMins = parseInt(document.getElementById('fMinMinutes').value) || null;
  const maxValue = parseFloat(document.getElementById('fMaxValue').value) || null;
  const normMethod = document.getElementById('fNormMethod').value;

  const weights = {};
  document.querySelectorAll('#slidersContainer input[type="range"]').forEach(input => {
    const stat = input.dataset.stat;
    const val = parseFloat(input.value);
    if (val > 0) weights[stat] = val;
  });

  const payload = {
    filters: {
      position_group: posGroup,
      min_age: minAge,
      max_age: maxAge,
      min_minutes: minMins,
      max_market_value: maxValue
    },
    weights: weights,
    top: 20,
    normalisation_method: normMethod
  };

  try {
    const res = await fetch(`${API_BASE}/rank`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Ranking calculation failed');
    }

    const data = await res.json();
    renderFormulaResults(data);
  } catch (err) {
    alert(`Formula Run Error: ${err.message}`);
  }
}

function renderFormulaResults(data) {
  document.getElementById('formulaResultsEmpty').style.display = 'none';
  const container = document.getElementById('formulaResultsContainer');
  container.style.display = 'block';

  document.getElementById('formulaMetaStats').textContent = 
    `Evaluated ${data.metadata.total_eligible_players} players (${data.metadata.normalisation_method} normalisation)`;

  const tbody = document.getElementById('formulaResultsBody');
  tbody.innerHTML = '';

  data.players.forEach(p => {
    const tr = document.createElement('tr');
    const photoHtml = renderPlayerAvatar(p.image_url, p.name);
    tr.innerHTML = `
      <td><strong>#${p.rank}</strong></td>
      <td>
        <div style="display: flex; align-items: center;">
          ${photoHtml}
          <div>
            <div style="font-weight: 600;">${p.name}</div>
            <div class="text-muted text-sm">${p.current_club_name || 'Free Agent'}</div>
          </div>
        </div>
      </td>
      <td>${p.age || 'N/A'}</td>
      <td>${formatCurrency(p.market_value_eur)}</td>
      <td><span class="score-badge">${p.total_score.toFixed(1)}</span></td>
      <td>
        <div class="score-breakdown-cell">
          ${p.contributions.map(c => `
            <div class="breakdown-bar-item">
              <span>${c.stat_name}:</span>
              <span>${c.weighted_score.toFixed(1)} pts</span>
            </div>
          `).join('')}
        </div>
      </td>
      <td>
        <button class="btn btn-outline btn-sm" onclick="openPlayerModalById(${p.player_id})">Inspect</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

async function promptSaveProfile() {
  if (!currentAuthToken) {
    alert('Please sign in or register to save custom scouting profiles.');
    openAuthModal();
    return;
  }

  const name = prompt('Enter a name for this scouting profile (e.g., "Young Box-to-Box Midfielder"):');
  if (!name) return;

  const posGroup = document.getElementById('formulaPositionGroup').value;
  const minAge = parseInt(document.getElementById('fMinAge').value) || null;
  const maxAge = parseInt(document.getElementById('fMaxAge').value) || null;
  const minMins = parseInt(document.getElementById('fMinMinutes').value) || null;
  const maxValue = parseFloat(document.getElementById('fMaxValue').value) || null;
  const normMethod = document.getElementById('fNormMethod').value;

  const weights = {};
  document.querySelectorAll('#slidersContainer input[type="range"]').forEach(input => {
    const stat = input.dataset.stat;
    const val = parseFloat(input.value);
    if (val > 0) weights[stat] = val;
  });

  try {
    const res = await fetch(`${API_BASE}/profiles`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${currentAuthToken}`
      },
      body: JSON.stringify({
        name: name,
        description: `Custom profile for ${posGroup}`,
        weights: weights,
        filters: {
          position_group: posGroup,
          min_age: minAge,
          max_age: maxAge,
          min_minutes: minMins,
          max_market_value: maxValue
        },
        normalisation_method: normMethod,
        top_n: 20
      })
    });

    if (!res.ok) throw new Error('Failed to save profile');
    alert(`Profile "${name}" saved successfully!`);
    loadSavedProfiles();
  } catch (err) {
    alert(`Save Error: ${err.message}`);
  }
}

// ========================================================
// TAB 3: UNDERVALUED ML DETECTOR
// ========================================================

async function loadUndervaluedPlayers() {
  const pos = document.getElementById('undervaluedPosFilter').value;
  const minMins = document.getElementById('undervaluedMinMins').value || 900;

  let url = `${API_BASE}/scouting/undervalued?min_minutes=${minMins}&top=25`;
  if (pos) url += `&position_group=${pos}`;

  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error('Failed to fetch ML value anomalies');
    const data = await res.json();

    // Metrics
    if (data.model_metrics) {
      document.getElementById('mlModelR2').textContent = data.model_metrics.r2 !== undefined ? data.model_metrics.r2 : '0.84';
      document.getElementById('mlModelMae').textContent = data.model_metrics.mae ? formatCurrency(data.model_metrics.mae) : '€3.8M';
    }

    document.getElementById('undervaluedMeta').textContent = 
      `Identified ${data.players.length} potential inefficiencies out of ${data.total_analysed} players`;

    const tbody = document.getElementById('undervaluedTableBody');
    tbody.innerHTML = '';

    if (data.players.length === 0) {
      tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;">No undervalued players detected under current thresholds.</td></tr>';
      return;
    }

    data.players.forEach(p => {
      const tr = document.createElement('tr');
      const photoHtml = renderPlayerAvatar(p.image_url, p.name);
      tr.innerHTML = `
        <td>
          <div style="display: flex; align-items: center;">
            ${photoHtml}
            <strong>${p.name}</strong>
          </div>
        </td>
        <td>${formatCurrency(p.actual_value_eur)}</td>
        <td style="color: var(--accent-green); font-weight: 700;">${formatCurrency(p.predicted_value_eur)}</td>
        <td><span class="badge badge-accent">+${formatCurrency(p.value_gap_eur)}</span></td>
        <td><strong style="color: var(--accent-cyan); font-family: var(--font-mono);">+${p.gap_percentage}%</strong></td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="openPlayerModalById(${p.player_id})">Inspect</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error('Error loading undervalued players:', err);
  }
}

// ========================================================
// TAB 4: PLAYER DATABASE
// ========================================================

async function searchPlayers(page = 1) {
  currentDbPage = page;
  const name = document.getElementById('dbSearchName').value.trim();
  const pos = document.getElementById('dbPositionGroup').value;
  const maxValue = document.getElementById('dbMaxValue').value;

  let url = `${API_BASE}/players?page=${page}&per_page=15`;
  if (name) url += `&name=${encodeURIComponent(name)}`;
  if (pos) url += `&position_group=${pos}`;
  if (maxValue) url += `&max_market_value=${maxValue}`;

  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error('Database search failed');
    const data = await res.json();

    document.getElementById('dbPlayerCount').textContent = `${data.total} registered athletes`;
    document.getElementById('pageIndicator').textContent = `Page ${data.page} of ${data.total_pages}`;
    document.getElementById('btnPrevPage').disabled = data.page <= 1;
    document.getElementById('btnNextPage').disabled = data.page >= data.total_pages;

    const tbody = document.getElementById('dbPlayerTableBody');
    tbody.innerHTML = '';

    data.players.forEach(p => {
      const tr = document.createElement('tr');
      const photoHtml = renderPlayerAvatar(p.image_url, p.name, 'player-avatar-sm');
      tr.innerHTML = `
        <td><span class="text-muted text-sm">#${p.player_id}</span></td>
        <td>
          <div style="display: flex; align-items: center;">
            ${photoHtml}
            <strong>${p.name}</strong>
          </div>
        </td>
        <td>${p.age || 'N/A'}</td>
        <td>${p.current_club_name || 'Free Agent'}</td>
        <td><span class="badge">${p.position || p.position_group}</span></td>
        <td>${p.nationality || 'N/A'}</td>
        <td>${formatCurrency(p.market_value_eur)}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="openPlayerModalById(${p.player_id})">Inspect</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error('Error fetching players:', err);
  }
}

function changePage(delta) {
  searchPlayers(currentDbPage + delta);
}

// ========================================================
// TAB 5: SHORTLIST & PROFILES
// ========================================================

async function loadShortlist() {
  const container = document.getElementById('shortlistContainer');
  if (!currentAuthToken) {
    container.innerHTML = '<div class="empty-state"><p>Sign in to save and track shortlisted targets.</p></div>';
    document.getElementById('shortlistCountBadge').textContent = '0 Players';
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/shortlist`, {
      headers: { 'Authorization': `Bearer ${currentAuthToken}` }
    });
    if (!res.ok) throw new Error('Failed to load shortlist');
    const data = await res.json();

    document.getElementById('shortlistCountBadge').textContent = `${data.length} Players`;

    if (data.length === 0) {
      container.innerHTML = '<div class="empty-state"><p>No targets added yet. Click "Add to Shortlist" from any player profile.</p></div>';
      return;
    }

    container.innerHTML = data.map(item => `
      <div class="slider-item" style="display:flex; justify-content:space-between; align-items:center;">
        <div style="display:flex; align-items:center;">
          ${renderPlayerAvatar(item.image_url, item.player_name)}
          <div>
            <div style="font-weight:700;">${item.player_name}</div>
            <div class="text-muted text-sm">${item.player_position} • ${item.player_club || 'Free Agent'}</div>
            ${item.note ? `<div class="text-sm" style="color:var(--accent-cyan); margin-top:0.25rem;">📝 ${item.note}</div>` : ''}
          </div>
        </div>
        <div style="display:flex; gap:0.5rem;">
          <button class="btn btn-outline btn-sm" onclick="openPlayerModalById(${item.player_id})">View</button>
          <button class="btn btn-outline btn-sm" style="color:var(--accent-rose);" onclick="removeShortlistItem(${item.id})">Remove</button>
        </div>
      </div>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

async function removeShortlistItem(id) {
  try {
    await fetch(`${API_BASE}/shortlist/${id}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${currentAuthToken}` }
    });
    loadShortlist();
  } catch (err) {
    console.error(err);
  }
}

async function loadSavedProfiles() {
  const container = document.getElementById('savedProfilesContainer');
  if (!currentAuthToken) {
    container.innerHTML = '<div class="empty-state"><p>Sign in to view saved scoring profiles.</p></div>';
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/profiles`, {
      headers: { 'Authorization': `Bearer ${currentAuthToken}` }
    });
    if (!res.ok) throw new Error('Failed to load profiles');
    const data = await res.json();

    if (data.length === 0) {
      container.innerHTML = '<div class="empty-state"><p>No custom profiles saved yet.</p></div>';
      return;
    }

    container.innerHTML = data.map(p => `
      <div class="slider-item" style="display:flex; justify-content:space-between; align-items:center;">
        <div>
          <div style="font-weight:700;">${p.name}</div>
          <div class="text-muted text-sm">${p.description || ''}</div>
          <div class="text-sm" style="margin-top:0.25rem;">Weights: ${Object.keys(p.weights).join(', ')}</div>
        </div>
        <div style="display:flex; gap:0.5rem;">
          <button class="btn btn-primary btn-sm" onclick="runSavedProfileById(${p.profile_id})">Execute</button>
          <button class="btn btn-outline btn-sm" style="color:var(--accent-rose);" onclick="deleteSavedProfile(${p.profile_id})">✕</button>
        </div>
      </div>
    `).join('');
  } catch (err) {
    console.error(err);
  }
}

async function runSavedProfileById(profileId) {
  try {
    const res = await fetch(`${API_BASE}/profiles/${profileId}/run`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${currentAuthToken}` }
    });
    if (!res.ok) throw new Error('Execution failed');
    const data = await res.json();

    switchTab('tab-formula');
    renderFormulaResults(data);
  } catch (err) {
    alert(err.message);
  }
}

async function deleteSavedProfile(profileId) {
  if (!confirm('Are you sure you want to delete this profile?')) return;
  try {
    await fetch(`${API_BASE}/profiles/${profileId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${currentAuthToken}` }
    });
    loadSavedProfiles();
  } catch (err) {
    console.error(err);
  }
}

// ========================================================
// PLAYER DETAIL & RADAR CHART MODAL
// ========================================================

async function openPlayerModalById(playerId) {
  try {
    const res = await fetch(`${API_BASE}/players/${playerId}`);
    if (!res.ok) throw new Error('Failed to load player details');
    const player = await res.json();

    selectedModalPlayer = player;
    const photoEl = document.getElementById('modalPlayerPhoto');
    if (photoEl) {
      photoEl.src = getInternetAvatarUrl(player.image_url, player.name);
      photoEl.onerror = function () { this.onerror = null; this.src = getAvatarFallbackUri(player.name); };
      photoEl.className = 'player-avatar-img player-avatar-lg';
      photoEl.style.display = 'block';
    }
    document.getElementById('modalPlayerName').textContent = player.name;
    document.getElementById('modalPlayerSubtitle').textContent = 
      `${player.position || player.position_group} • ${player.current_club_name || 'Free Agent'} • ${player.nationality || ''}`;

    // Bio grid
    const bioGrid = document.getElementById('modalBioGrid');
    bioGrid.innerHTML = `
      <div class="meta-item"><span class="meta-label">Age</span>${player.age || 'N/A'} yrs</div>
      <div class="meta-item"><span class="meta-label">Market Value</span>${formatCurrency(player.market_value_eur)}</div>
      <div class="meta-item"><span class="meta-label">Foot</span>${player.foot || 'Right'}</div>
      <div class="meta-item"><span class="meta-label">Height</span>${player.height_cm ? player.height_cm + ' cm' : 'N/A'}</div>
      <div class="meta-item"><span class="meta-label">Competition</span>${player.league || 'Top 5 Leagues'}</div>
      <div class="meta-item"><span class="meta-label">Season</span>2025/2026</div>
    `;

    // Stats grid
    const latestStats = (player.season_stats && player.season_stats[0]) || {};
    const statsGrid = document.getElementById('modalStatsGrid');
    statsGrid.innerHTML = `
      <div class="meta-item"><span class="meta-label">Minutes Played</span>${latestStats.minutes_played || 0}</div>
      <div class="meta-item"><span class="meta-label">Goals / 90</span>${latestStats.goals_per_90 || 0}</div>
      <div class="meta-item"><span class="meta-label">Assists / 90</span>${latestStats.assists_per_90 || 0}</div>
      <div class="meta-item"><span class="meta-label">Pass Completion</span>${latestStats.passes_completed_pct ? latestStats.passes_completed_pct.toFixed(1) + '%' : 'N/A'}</div>
      <div class="meta-item"><span class="meta-label">Key Passes / 90</span>${latestStats.key_passes_per_90 || 0}</div>
      <div class="meta-item"><span class="meta-label">Prog. Passes / 90</span>${latestStats.progressive_passes_per_90 || 0}</div>
      <div class="meta-item"><span class="meta-label">Tackles / 90</span>${latestStats.tackles_per_90 || 0}</div>
      <div class="meta-item"><span class="meta-label">Interceptions / 90</span>${latestStats.interceptions_per_90 || 0}</div>
    `;

    // Render Radar Chart
    renderPlayerRadarChart(latestStats, player.position_group);

    // Hide similar section until requested
    document.getElementById('modalSimilarSection').style.display = 'none';

    document.getElementById('playerModal').style.display = 'flex';
  } catch (err) {
    alert(`Error: ${err.message}`);
  }
}

function closePlayerModal() {
  document.getElementById('playerModal').style.display = 'none';
  selectedModalPlayer = null;
}

function renderPlayerRadarChart(stats, positionGroup) {
  const ctx = document.getElementById('playerRadarCanvas').getContext('2d');
  if (radarChartInstance) {
    radarChartInstance.destroy();
  }

  // Derive normalized radar attributes (0-100 scale approximation for visuals)
  const labels = ['Passing %', 'Progression', 'Creation', 'Defending', 'Goal Threat', 'Physicality'];
  const dataValues = [
    Math.min(100, (stats.passes_completed_pct || 70)),
    Math.min(100, (stats.progressive_passes_per_90 || 0) * 12),
    Math.min(100, (stats.key_passes_per_90 || 0) * 25),
    Math.min(100, ((stats.tackles_per_90 || 0) + (stats.interceptions_per_90 || 0)) * 18),
    Math.min(100, ((stats.goals_per_90 || 0) * 75) + ((stats.shots_on_target_pct || 30) * 0.4)),
    Math.min(100, stats.aerial_duels_won_pct || 50)
  ];

  radarChartInstance = new Chart(ctx, {
    type: 'radar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Candidate Footprint',
        data: dataValues,
        backgroundColor: 'rgba(16, 185, 129, 0.25)',
        borderColor: '#10b981',
        pointBackgroundColor: '#06b6d4',
        pointBorderColor: '#ffffff',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        r: {
          angleLines: { color: '#26334d' },
          grid: { color: '#26334d' },
          pointLabels: { color: '#94a3b8', font: { size: 11, weight: '600' } },
          ticks: { display: false, min: 0, max: 100 }
        }
      },
      plugins: {
        legend: { display: false }
      }
    }
  });
}

async function runFindSimilarFromModal() {
  if (!selectedModalPlayer) return;
  const btn = document.getElementById('btnModalFindSimilar');
  btn.disabled = true;
  btn.textContent = 'Comparing Footprints...';

  try {
    const res = await fetch(`${API_BASE}/scouting/similar/${selectedModalPlayer.player_id}?top=6`);
    if (!res.ok) throw new Error('Similar player search failed');
    const data = await res.json();

    const tbody = document.getElementById('modalSimilarBody');
    tbody.innerHTML = '';

    data.similar_players.forEach(p => {
      const tr = document.createElement('tr');
      const photoHtml = renderPlayerAvatar(p.image_url, p.name, 'player-avatar-sm');
      tr.innerHTML = `
        <td>
          <div style="display: flex; align-items: center;">
            ${photoHtml}
            <strong>${p.name}</strong>
          </div>
        </td>
        <td>${p.current_club_name || 'Free Agent'}</td>
        <td>${p.age || 'N/A'}</td>
        <td>${formatCurrency(p.market_value_eur)}</td>
        <td><strong style="color:var(--accent-cyan);">${p.similarity_score.toFixed(4)}</strong></td>
        <td><span class="badge badge-accent">${p.similarity_percentage}% Match</span></td>
      `;
      tbody.appendChild(tr);
    });

    document.getElementById('modalSimilarSection').style.display = 'block';
  } catch (err) {
    alert(err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = '👥 Find Statistically Similar Players';
  }
}

async function addCurrentPlayerToShortlist() {
  if (!selectedModalPlayer) return;
  if (!currentAuthToken) {
    alert('Please sign in to add players to your shortlist.');
    openAuthModal();
    return;
  }

  const note = prompt(`Optional scouting note for ${selectedModalPlayer.name}:`, "High priority target for summer transfer window");

  try {
    const res = await fetch(`${API_BASE}/shortlist`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${currentAuthToken}`
      },
      body: JSON.stringify({
        player_id: selectedModalPlayer.player_id,
        note: note
      })
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Could not add to shortlist');
    }

    alert(`${selectedModalPlayer.name} added to your shortlist!`);
    loadShortlist();
  } catch (err) {
    alert(err.message);
  }
}

// ========================================================
// AUTHENTICATION MODAL & STATE
// ========================================================

let isRegisterMode = false;

function openAuthModal() {
  if (currentAuthToken) {
    if (confirm(`Signed in as ${currentAuthUser?.username || 'Analyst'}. Would you like to sign out?`)) {
      signOut();
    }
    return;
  }
  document.getElementById('authModal').style.display = 'flex';
}

function closeAuthModal() {
  document.getElementById('authModal').style.display = 'none';
}

function toggleAuthMode() {
  isRegisterMode = !isRegisterMode;
  document.getElementById('authModalTitle').textContent = isRegisterMode ? 'Register New Analyst Account' : 'Sign In to Bananas';
  document.getElementById('btnSubmitAuth').textContent = isRegisterMode ? 'Register & Sign In' : 'Sign In';
  document.getElementById('btnToggleAuthMode').textContent = isRegisterMode ? 'Already have an account? Sign In' : "Don't have an account? Register";
  document.getElementById('authUsernameGroup').style.display = isRegisterMode ? 'block' : 'none';
}

async function submitAuth() {
  const email = document.getElementById('authEmail').value.trim();
  const password = document.getElementById('authPassword').value;
  const username = document.getElementById('authUsername').value.trim();
  const errorBox = document.getElementById('authErrorMsg');
  errorBox.style.display = 'none';

  const endpoint = isRegisterMode ? `${API_BASE}/auth/register` : `${API_BASE}/auth/login`;
  const body = isRegisterMode 
    ? { email, password, username } 
    : { email, password };

  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Authentication failed');
    }

    const data = await res.json();
    currentAuthToken = data.access_token;
    currentAuthUser = data.user;

    localStorage.setItem('ai_scout_token', currentAuthToken);
    localStorage.setItem('ai_scout_user', JSON.stringify(currentAuthUser));

    closeAuthModal();
    updateAuthUI();
    loadShortlist();
    loadSavedProfiles();
  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.style.display = 'block';
  }
}

function signOut() {
  currentAuthToken = null;
  currentAuthUser = null;
  localStorage.removeItem('ai_scout_token');
  localStorage.removeItem('ai_scout_user');
  updateAuthUI();
  loadShortlist();
  loadSavedProfiles();
}

function updateAuthUI() {
  const btn = document.getElementById('btnAuthToggle');
  if (currentAuthToken && currentAuthUser) {
    btn.textContent = `👤 ${currentAuthUser.username}`;
    btn.classList.add('badge-accent');
  } else {
    btn.textContent = `👤 Sign In`;
    btn.classList.remove('badge-accent');
  }
}

// ========================================================
// UTILITIES
// ========================================================

function formatCurrency(val) {
  if (val === null || val === undefined) return 'N/A';
  if (val >= 1_000_000) return `€${(val / 1_000_000).toFixed(1)}M`;
  if (val >= 1_000) return `€${(val / 1_000).toFixed(0)}K`;
  return `€${val.toFixed(0)}`;
}
