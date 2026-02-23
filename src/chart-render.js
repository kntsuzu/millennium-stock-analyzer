/**
 * Chart rendering module — Radar chart using Chart.js CDN
 */
var ChartRenderer = {
    instance: null,

    getScoreColor: function (score) {
        if (score >= 90) return '#f59e0b';
        if (score >= 75) return '#10b981';
        if (score >= 60) return '#06b6d4';
        if (score >= 45) return '#f97316';
        return '#ef4444';
    },

    getScoreClass: function (total) {
        if (total >= 900) return 'score-legendary';
        if (total >= 750) return 'score-strong';
        if (total >= 600) return 'score-buy';
        if (total >= 450) return 'score-hold';
        return 'score-avoid';
    },

    getScoreLabel: function (total) {
        if (total >= 900) return '🏆 Legendary — 最大比率で保有推奨';
        if (total >= 750) return '💪 Strong Buy — 主力銘柄候補';
        if (total >= 600) return '👍 Buy — 打診買い推奨';
        if (total >= 450) return '🤔 Hold/Watch — 様子見';
        return '❌ Avoid — 投資対象外';
    },

    createRadarChart: function (canvas, items) {
        if (this.instance) {
            this.instance.destroy();
            this.instance = null;
        }

        var labels = items.map(function (i) { return i.name; });
        var scores = items.map(function (i) { return i.score; });

        var ctx = canvas.getContext('2d');
        var gradient = ctx.createLinearGradient(0, 0, 0, canvas.height);
        gradient.addColorStop(0, 'rgba(99, 102, 241, 0.35)');
        gradient.addColorStop(1, 'rgba(6, 182, 212, 0.05)');

        this.instance = new Chart(ctx, {
            type: 'radar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'スコア',
                    data: scores,
                    backgroundColor: gradient,
                    borderColor: 'rgba(99, 102, 241, 0.8)',
                    borderWidth: 2,
                    pointBackgroundColor: '#6366f1',
                    pointBorderColor: '#818cf8',
                    pointBorderWidth: 2,
                    pointRadius: 5,
                    pointHoverRadius: 8,
                    pointHoverBackgroundColor: '#818cf8',
                    fill: true,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                scales: {
                    r: {
                        min: 0,
                        max: 100,
                        ticks: {
                            stepSize: 20,
                            color: 'rgba(148, 163, 184, 0.5)',
                            backdropColor: 'transparent',
                            font: { size: 10 },
                        },
                        angleLines: {
                            color: 'rgba(99, 102, 241, 0.1)',
                        },
                        grid: {
                            color: 'rgba(99, 102, 241, 0.08)',
                        },
                        pointLabels: {
                            color: '#94a3b8',
                            font: {
                                size: 11,
                                weight: '600',
                                family: "'Inter', 'Noto Sans JP', sans-serif",
                            },
                        },
                    },
                },
                plugins: {
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        titleColor: '#f1f5f9',
                        bodyColor: '#94a3b8',
                        borderColor: 'rgba(99, 102, 241, 0.3)',
                        borderWidth: 1,
                        padding: 12,
                        cornerRadius: 8,
                        titleFont: { weight: '700' },
                        callbacks: {
                            label: function (ctx) { return ctx.label + ': ' + ctx.raw + '/100'; },
                        },
                    },
                    legend: {
                        display: false,
                    },
                },
                animation: {
                    duration: 1200,
                    easing: 'easeOutQuart',
                },
            },
        });

        return this.instance;
    },

    animateScoreBars: function (container) {
        var bars = container.querySelectorAll('.score-item-bar');
        bars.forEach(function (bar, i) {
            var target = bar.getAttribute('data-score');
            setTimeout(function () {
                bar.style.width = target + '%';
            }, 100 + i * 80);
        });
    },
};
