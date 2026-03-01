/* ========== STATE ========== */
const state = {
    currentView: 'search',
    quizMode: null,       // 'group' | 'solo'
    quizQuestions: [],
    quizIndex: 0,
    soloCorrect: 0,
    soloTotal: 0,
    searchTimeout: null,
    filtersOpen: false,
};

/* ========== NAVIGATION ========== */
function navigate(view) {
    state.currentView = view;
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    document.getElementById(`${view}-view`).classList.add('active');

    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.view === view);
    });

    if (view === 'quiz') {
        showQuizSetup();
    }
}

/* ========== INIT ========== */
async function init() {
    try {
        const res = await fetch('/api/stats');
        const stats = await res.json();

        const leagueSelects = [
            document.getElementById('filter-league'),
            document.getElementById('quiz-filter-league'),
        ];

        leagueSelects.forEach(sel => {
            sel.innerHTML = '<option value="">All Leagues</option>';
            stats.leagues.forEach(league => {
                const opt = document.createElement('option');
                opt.value = league;
                opt.textContent = league;
                sel.appendChild(opt);
            });
        });
    } catch {
        // Stats endpoint may fail on first load before any data exists
    }

    const searchInput = document.getElementById('search-input');
    searchInput.addEventListener('input', () => {
        clearTimeout(state.searchTimeout);
        state.searchTimeout = setTimeout(doSearch, 250);
    });

    searchInput.addEventListener('keydown', e => {
        if (e.key === 'Enter') {
            clearTimeout(state.searchTimeout);
            doSearch();
        }
    });

    document.getElementById('filter-league').addEventListener('change', doSearch);
    document.getElementById('filter-year-start').addEventListener('change', doSearch);
    document.getElementById('filter-year-end').addEventListener('change', doSearch);

    document.getElementById('solo-guess-input').addEventListener('keydown', e => {
        if (e.key === 'Enter') submitGuess();
    });
}

/* ========== SEARCH ========== */
async function doSearch() {
    const q = document.getElementById('search-input').value.trim();
    const league = document.getElementById('filter-league').value;
    const yearStart = document.getElementById('filter-year-start').value;
    const yearEnd = document.getElementById('filter-year-end').value;

    if (!q && !league && !yearStart && !yearEnd) {
        document.getElementById('search-results').innerHTML = '';
        document.getElementById('search-empty').style.display = 'none';
        document.getElementById('search-initial').style.display = '';
        return;
    }

    document.getElementById('search-initial').style.display = 'none';

    const params = new URLSearchParams();
    if (q) params.set('q', q);
    if (league) params.set('league', league);
    if (yearStart) params.set('year_start', yearStart);
    if (yearEnd) params.set('year_end', yearEnd);

    try {
        const res = await fetch(`/api/search?${params}`);
        const players = await res.json();

        const container = document.getElementById('search-results');
        const emptyEl = document.getElementById('search-empty');

        if (players.length === 0) {
            container.innerHTML = '';
            emptyEl.style.display = '';
            return;
        }

        emptyEl.style.display = 'none';
        container.innerHTML = players.map(renderPlayerCard).join('');
    } catch {
        // Network error — ignore
    }
}

function renderPlayerCard(player) {
    const colleges = player.colleges.map((c, i) => {
        const years = (c.year_start && c.year_end)
            ? `<div class="college-years">${c.year_start}–${c.year_end}</div>`
            : '';
        const arrow = i > 0 ? '<div class="transfer-arrow">↓ transferred</div>' : '';
        return `${arrow}<div class="college-entry"><div class="college-name">${esc(c.college)}</div>${years}</div>`;
    }).join('');

    return `
        <div class="player-card">
            <div class="player-info">
                <h3>${esc(player.name)}</h3>
                <span class="player-league">${esc(player.league || player.sport)}</span>
            </div>
            <div class="player-colleges">${colleges}</div>
        </div>
    `;
}

/* ========== FILTERS ========== */
function toggleFilters() {
    state.filtersOpen = !state.filtersOpen;
    document.getElementById('filters-panel').classList.toggle('open', state.filtersOpen);
    document.getElementById('filter-toggle-btn').classList.toggle('active', state.filtersOpen);
}

/* ========== QUIZ ========== */
function showQuizSetup() {
    document.getElementById('quiz-setup').style.display = '';
    document.getElementById('quiz-group').style.display = 'none';
    document.getElementById('quiz-solo').style.display = 'none';
    state.quizMode = null;
}

async function startQuiz(mode) {
    state.quizMode = mode;
    state.quizIndex = 0;
    state.soloCorrect = 0;
    state.soloTotal = 0;

    const league = document.getElementById('quiz-filter-league').value;
    const yearStart = document.getElementById('quiz-filter-year-start').value;
    const yearEnd = document.getElementById('quiz-filter-year-end').value;

    const params = new URLSearchParams({ count: '20' });
    if (league) params.set('league', league);
    if (yearStart) params.set('year_start', yearStart);
    if (yearEnd) params.set('year_end', yearEnd);

    try {
        const res = await fetch(`/api/quiz/question?${params}`);
        state.quizQuestions = await res.json();

        if (state.quizQuestions.length === 0) {
            alert('No players found with those filters. Try broadening your selection.');
            return;
        }
    } catch {
        alert('Failed to load quiz questions. Please try again.');
        return;
    }

    document.getElementById('quiz-setup').style.display = 'none';

    if (mode === 'group') {
        document.getElementById('quiz-group').style.display = '';
        document.getElementById('quiz-solo').style.display = 'none';
        showGroupQuestion();
    } else {
        document.getElementById('quiz-group').style.display = 'none';
        document.getElementById('quiz-solo').style.display = '';
        updateSoloScore();
        showSoloQuestion();
    }
}

function endQuiz() {
    showQuizSetup();
}

/* ========== GROUP MODE ========== */
function showGroupQuestion() {
    const q = state.quizQuestions[state.quizIndex];
    if (!q) return;

    document.getElementById('group-counter').textContent = `Question ${state.quizIndex + 1} of ${state.quizQuestions.length}`;
    document.getElementById('group-player-name').textContent = q.name;
    document.getElementById('group-player-sport').textContent = q.league || q.sport;

    // Reset card
    const card = document.getElementById('group-card');
    card.classList.remove('flipped');
    document.getElementById('group-answer').textContent = '';
    document.getElementById('group-years').textContent = '';
}

async function flipCard(mode) {
    const card = document.getElementById(`${mode}-card`);
    if (card.classList.contains('flipped')) return;

    const q = state.quizQuestions[state.quizIndex];
    try {
        const res = await fetch(`/api/quiz/answer/${q.id}`);
        const answer = await res.json();

        if (mode === 'group') {
            document.getElementById('group-answer').innerHTML = answer.colleges
                .map(c => esc(c.college)).join('<br>');
            document.getElementById('group-years').innerHTML = answer.colleges
                .map(c => (c.year_start && c.year_end) ? `${c.year_start}–${c.year_end}` : '').filter(Boolean).join('<br>');
        }

        card.classList.add('flipped');
    } catch {
        // ignore
    }
}

async function nextGroupQuestion() {
    state.quizIndex++;
    if (state.quizIndex >= state.quizQuestions.length) {
        await loadMoreQuestions();
    }
    showGroupQuestion();
}

/* ========== SOLO MODE ========== */
function showSoloQuestion() {
    const q = state.quizQuestions[state.quizIndex];
    if (!q) return;

    document.getElementById('solo-player-name').textContent = q.name;
    document.getElementById('solo-player-sport').textContent = q.league || q.sport;

    const card = document.getElementById('solo-card');
    card.classList.remove('flipped');

    const back = card.querySelector('.flip-card-back');
    back.classList.remove('correct', 'incorrect');

    document.getElementById('solo-answer').textContent = '';
    document.getElementById('solo-years').textContent = '';
    document.getElementById('solo-result-icon').textContent = '';
    document.getElementById('solo-result-label').textContent = '';
    document.getElementById('solo-your-guess').textContent = '';

    document.getElementById('solo-input-area').style.display = '';
    document.getElementById('solo-next-area').style.display = 'none';

    const input = document.getElementById('solo-guess-input');
    input.value = '';
    input.focus();
}

async function submitGuess() {
    const input = document.getElementById('solo-guess-input');
    const guess = input.value.trim();
    if (!guess) return;

    const q = state.quizQuestions[state.quizIndex];

    try {
        const res = await fetch('/api/quiz/guess', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ player_id: q.id, guess }),
        });
        const result = await res.json();

        state.soloTotal++;
        if (result.correct) state.soloCorrect++;
        updateSoloScore();

        const card = document.getElementById('solo-card');
        const back = card.querySelector('.flip-card-back');

        back.classList.toggle('correct', result.correct);
        back.classList.toggle('incorrect', !result.correct);

        document.getElementById('solo-result-icon').textContent = result.correct ? '✅' : '❌';
        document.getElementById('solo-result-label').textContent = result.correct ? 'Correct!' : 'Not quite...';
        document.getElementById('solo-answer').innerHTML = result.actual_colleges
            .map(c => esc(c.college)).join('<br>');
        document.getElementById('solo-years').innerHTML = result.actual_colleges
            .map(c => (c.year_start && c.year_end) ? `${c.year_start}–${c.year_end}` : '').filter(Boolean).join('<br>');
        document.getElementById('solo-your-guess').textContent = `Your guess: ${guess}`;

        card.classList.add('flipped');

        document.getElementById('solo-input-area').style.display = 'none';
        document.getElementById('solo-next-area').style.display = '';
    } catch {
        // ignore
    }
}

async function nextSoloQuestion() {
    state.quizIndex++;
    if (state.quizIndex >= state.quizQuestions.length) {
        await loadMoreQuestions();
    }
    showSoloQuestion();
}

function updateSoloScore() {
    document.getElementById('solo-correct').textContent = state.soloCorrect;
    document.getElementById('solo-total').textContent = state.soloTotal;
}

/* ========== HELPERS ========== */
async function loadMoreQuestions() {
    const league = document.getElementById('quiz-filter-league').value;
    const yearStart = document.getElementById('quiz-filter-year-start').value;
    const yearEnd = document.getElementById('quiz-filter-year-end').value;

    const params = new URLSearchParams({ count: '20' });
    if (league) params.set('league', league);
    if (yearStart) params.set('year_start', yearStart);
    if (yearEnd) params.set('year_end', yearEnd);

    try {
        const res = await fetch(`/api/quiz/question?${params}`);
        const newQuestions = await res.json();
        state.quizQuestions = newQuestions;
        state.quizIndex = 0;
    } catch {
        // ignore
    }
}

function esc(str) {
    const el = document.createElement('span');
    el.textContent = str;
    return el.innerHTML;
}

/* ========== BOOT ========== */
document.addEventListener('DOMContentLoaded', init);
