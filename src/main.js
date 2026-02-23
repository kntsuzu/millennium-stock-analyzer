/**
 * Millennium Stock Analyzer v2.2 — Main Application (Gemini + Groq + OpenAI)
 */
(function () {
    'use strict';

    // --- DOM Refs ---
    var form = document.getElementById('analysis-form');
    var resultsSection = document.getElementById('results-section');
    var summaryEl = document.getElementById('stock-summary');
    var phaseContent = document.getElementById('phase-content');
    var tabsContainer = document.getElementById('phase-tabs');
    var dateInput = document.getElementById('analysis-date');
    var loadingOverlay = document.getElementById('loading-overlay');
    var errorCard = document.getElementById('error-card');
    var errorMessage = document.getElementById('error-message');
    var apiKeyInput = document.getElementById('api-key');
    var apiKeyStatus = document.getElementById('api-key-status');
    var analyzeBtn = document.getElementById('analyze-btn');
    var analyzeBtnText = document.getElementById('analyze-btn-text');
    var apiStatusBadge = document.getElementById('api-status-badge');

    // Set default date to today
    dateInput.value = new Date().toISOString().split('T')[0];

    // --- State ---
    var currentPhase = 1;
    var data = null;
    var isLoading = false;

    // --- API Key Management ---
    var openaiKeyInput = document.getElementById('openai-key');
    var groqKeyInput = document.getElementById('groq-key');

    function getApiKey() {
        return localStorage.getItem('gemini_api_key') || '';
    }

    function getOpenaiKey() {
        return localStorage.getItem('openai_api_key') || '';
    }

    function getGroqKey() {
        return localStorage.getItem('groq_api_key') || '';
    }

    function maskKey(key) {
        if (!key || key.length < 10) return '';
        return key.substring(0, 6) + '...' + key.substring(key.length - 4);
    }

    window.saveApiKey = function () {
        var gKey = apiKeyInput.value.trim();
        var oKey = openaiKeyInput.value.trim();
        var qKey = groqKeyInput.value.trim();

        if (gKey && !gKey.includes('...')) {
            localStorage.setItem('gemini_api_key', gKey);
            apiKeyInput.value = maskKey(gKey);
        }
        if (oKey && !oKey.includes('...')) {
            localStorage.setItem('openai_api_key', oKey);
            openaiKeyInput.value = maskKey(oKey);
        }
        if (qKey && !qKey.includes('...')) {
            localStorage.setItem('groq_api_key', qKey);
            groqKeyInput.value = maskKey(qKey);
        }
        updateApiKeyStatus();
    };

    function updateApiKeyStatus() {
        var gKey = getApiKey();
        var oKey = getOpenaiKey();
        var qKey = getGroqKey();
        var hasAny = gKey || oKey || qKey;

        if (hasAny) {
            var parts = [];
            if (qKey) parts.push('Groq⭐');
            if (gKey) parts.push('Gemini');
            if (oKey) parts.push('OpenAI');
            apiKeyStatus.textContent = '✅ ' + parts.join(' + ');
            apiKeyStatus.className = 'api-key-status configured';
            apiStatusBadge.textContent = '🤖 AI接続準備完了';
            apiStatusBadge.className = 'badge badge-connected';
        } else {
            apiKeyStatus.textContent = '⚠️ 未設定';
            apiKeyStatus.className = 'api-key-status missing';
            apiStatusBadge.textContent = 'APIキー未設定';
            apiStatusBadge.className = 'badge badge-disconnected';
        }
    }

    // Initialize API keys from storage
    (function initApiKey() {
        var gKey = getApiKey();
        var oKey = getOpenaiKey();
        var qKey = getGroqKey();
        if (gKey) apiKeyInput.value = maskKey(gKey);
        if (oKey) openaiKeyInput.value = maskKey(oKey);
        if (qKey) groqKeyInput.value = maskKey(qKey);
        updateApiKeyStatus();
    })();

    // Check server health on load
    fetch('/api/health').then(function (r) { return r.json(); }).then(function (d) {
        if ((d.hasGeminiKey || d.hasOpenaiKey || d.hasGroqKey) && !getApiKey() && !getOpenaiKey() && !getGroqKey()) {
            apiKeyStatus.textContent = '✅ サーバー側で設定済み';
            apiKeyStatus.className = 'api-key-status configured';
            apiStatusBadge.textContent = '🤖 AI接続準備完了';
            apiStatusBadge.className = 'badge badge-connected';
        }
    }).catch(function () { });

    // --- Phase Renderers Map ---
    var phaseRenderers = {
        1: function () { return PhaseRenderer.renderPhase1(data.competitors); },
        2: function () { return PhaseRenderer.renderPhase2(data.audit); },
        3: function () { return PhaseRenderer.renderPhase3(data.scores); },
        4: function () { return PhaseRenderer.renderPhase4(data.verdict); },
    };

    // --- Phase Switching ---
    function switchPhase(phase) {
        currentPhase = phase;

        tabsContainer.querySelectorAll('.phase-tab').forEach(function (tab) {
            tab.classList.toggle('active', parseInt(tab.getAttribute('data-phase')) === phase);
        });

        phaseContent.style.opacity = '0';
        phaseContent.style.transform = 'translateY(10px)';

        setTimeout(function () {
            phaseContent.innerHTML = phaseRenderers[phase]();

            if (phase === 3) {
                var canvas = document.getElementById('radar-chart');
                if (canvas) {
                    ChartRenderer.createRadarChart(canvas, data.scores.items);
                }
                requestAnimationFrame(function () {
                    ChartRenderer.animateScoreBars(phaseContent);
                });
            }

            phaseContent.querySelectorAll('.animate-slide-up').forEach(function (el, i) {
                el.style.animationDelay = (i * 80) + 'ms';
            });

            phaseContent.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
            phaseContent.style.opacity = '1';
            phaseContent.style.transform = 'translateY(0)';
        }, 150);
    }

    // --- Loading State ---
    function showLoading() {
        isLoading = true;
        loadingOverlay.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        errorCard.classList.add('hidden');
        analyzeBtn.disabled = true;
        analyzeBtnText.textContent = '分析中...';
        setLoadingStep(1);
    }

    function hideLoading() {
        isLoading = false;
        loadingOverlay.classList.add('hidden');
        analyzeBtn.disabled = false;
        analyzeBtnText.textContent = 'AI分析を開始';
    }

    function setLoadingStep(step) {
        for (var i = 1; i <= 3; i++) {
            var el = document.getElementById('step-' + i);
            if (!el) continue;
            var icon = el.querySelector('.step-icon');
            if (i < step) {
                el.className = 'loading-step done';
                icon.textContent = '✅';
            } else if (i === step) {
                el.className = 'loading-step active';
                icon.textContent = '🔄';
            } else {
                el.className = 'loading-step';
                icon.textContent = '⏳';
            }
        }
    }

    // --- Error Handling ---
    function showError(msg) {
        errorCard.classList.remove('hidden');
        errorMessage.style.whiteSpace = 'pre-line';
        errorMessage.textContent = msg;
        hideLoading();
    }

    window.hideError = function () {
        errorCard.classList.add('hidden');
    };

    // --- Display Results ---
    function displayResults(responseData) {
        data = responseData;
        resultsSection.classList.remove('hidden');
        summaryEl.innerHTML = PhaseRenderer.renderStockSummary(data.stock);
        switchPhase(1);
        setTimeout(function () {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    }

    // --- Main Analysis (API Call) ---
    function handleSubmit(e) {
        e.preventDefault();
        if (isLoading) return;

        var ticker = document.getElementById('ticker').value.trim();
        var market = document.getElementById('market').value;
        var analysisDate = dateInput.value;

        if (!ticker) return;

        var apiKey = getApiKey();
        var openaiKey = getOpenaiKey();
        var groqKey = getGroqKey();

        showLoading();

        // Simulate step progression while waiting
        setTimeout(function () { if (isLoading) setLoadingStep(2); }, 3000);
        setTimeout(function () { if (isLoading) setLoadingStep(3); }, 15000);

        fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                ticker: ticker,
                market: market,
                date: analysisDate,
                apiKey: apiKey,
                openaiKey: openaiKey,
                groqKey: groqKey,
            }),
        })
            .then(function (resp) {
                if (!resp.ok) {
                    return resp.json().then(function (err) {
                        throw new Error(err.error || 'サーバーエラーが発生しました');
                    });
                }
                return resp.json();
            })
            .then(function (responseData) {
                setLoadingStep(3);
                setTimeout(function () {
                    hideLoading();
                    displayResults(responseData);
                }, 500);
            })
            .catch(function (err) {
                var msg = err.message || '分析中にエラーが発生しました';
                if (msg.includes('API') || msg.includes('キー')) {
                    document.getElementById('api-key-section').open = true;
                }
                showError(msg);
            });
    }

    // --- Demo Mode ---
    window.loadDemo = function () {
        data = JSON.parse(JSON.stringify(DEMO_DATA));
        var ticker = document.getElementById('ticker').value.trim() || '7203';
        data.stock.ticker = ticker;
        data.stock.date = dateInput.value;
        data.stock.market = document.getElementById('market').value.replace('TSE-', '東証');

        resultsSection.classList.remove('hidden');
        errorCard.classList.add('hidden');
        summaryEl.innerHTML = PhaseRenderer.renderStockSummary(data.stock);
        switchPhase(1);
        setTimeout(function () {
            resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    };

    // --- PDF Export ---
    window.exportPDF = function () {
        if (!data) return;

        fetch('/api/export-pdf', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        })
            .then(function (resp) {
                if (!resp.ok) throw new Error('PDF生成に失敗しました');
                return resp.text();
            })
            .then(function (html) {
                var win = window.open('', '_blank');
                win.document.write(html);
                win.document.close();
            })
            .catch(function (err) {
                showError(err.message);
            });
    };

    // --- JSON Copy ---
    window.copyJSON = function () {
        if (!data) return;
        var text = JSON.stringify(data, null, 2);
        navigator.clipboard.writeText(text).then(function () {
            var btn = document.querySelector('[onclick="copyJSON()"]');
            var original = btn.innerHTML;
            btn.innerHTML = '<span class="btn-icon">✅</span> コピー完了';
            setTimeout(function () { btn.innerHTML = original; }, 2000);
        });
    };

    // --- Event Listeners ---
    form.addEventListener('submit', handleSubmit);

    tabsContainer.addEventListener('click', function (e) {
        var tab = e.target.closest('.phase-tab');
        if (tab) {
            var phase = parseInt(tab.getAttribute('data-phase'));
            if (phase && phase !== currentPhase) {
                switchPhase(phase);
            }
        }
    });

    document.addEventListener('keydown', function (e) {
        if (!data) return;
        if (e.key === 'ArrowRight' && currentPhase < 4) {
            switchPhase(currentPhase + 1);
        } else if (e.key === 'ArrowLeft' && currentPhase > 1) {
            switchPhase(currentPhase - 1);
        }
    });

    console.log('✨ Millennium Stock Analyzer v2.2 loaded');
})();
