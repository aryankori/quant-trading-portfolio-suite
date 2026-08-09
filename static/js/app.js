document.addEventListener('DOMContentLoaded', () => {
    // Tab Navigation Setup
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const pageTitle = document.getElementById('page-title');
    const pageSubtitle = document.getElementById('page-subtitle');

    const tabMeta = {
        'portfolio': {
            title: 'Institutional Fund Risk & AUM Desk',
            subtitle: 'Long/Short exposure, leverage budgeting, stress testing & benchmark alpha simulation.'
        },
        'tradingview': {
            title: 'TradingView Technical Analysis Terminal',
            subtitle: 'Real-time interactive candlestick charts with multi-asset indicators & drawing tools.'
        },
        'finscreener': {
            title: 'FinScreener Quant Factor Screener',
            subtitle: 'Filter stocks across sectors by P/E, Beta, RSI, Volatility, IV Rank, and Momentum score.'
        },
        'maxdama': {
            title: 'Max Dama Algos & AI/ML Strategy Lab',
            subtitle: 'Automated trading strategy backtester, technical crossovers, RSI mean reversion, and ML classifier.'
        },
        'options': {
            title: 'Black-Scholes Options & Volatility Desk',
            subtitle: 'Analytical option pricing, Delta/Gamma/Theta/Vega Greeks solver, and multi-leg payoff visualizer.'
        },
        'macro': {
            title: 'Global Macro & Prediction Market Feed',
            subtitle: 'Real-time probability signals from Polymarket & Kalshi correlated with market volatility.'
        },
        'education': {
            title: 'Quant Academy & Learning Hub',
            subtitle: 'Curated quantitative finance modules referencing Investopedia and Khan Academy Economics.'
        },
        'tvstreams': {
            title: 'Financial TV Broadcast Hub',
            subtitle: 'Live streams for CNBC American Markets and Bloomberg Global Quant News.'
        }
    };

    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            navButtons.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));

            btn.classList.add('active');
            document.getElementById(`tab-${targetTab}`).classList.add('active');

            if (tabMeta[targetTab]) {
                pageTitle.textContent = tabMeta[targetTab].title;
                pageSubtitle.textContent = tabMeta[targetTab].subtitle;
            }
        });
    });

    // TradingView Symbol Switcher
    const tvSymbolSelect = document.getElementById('tv-symbol-select');
    const tvIframe = document.getElementById('tv-iframe');
    if (tvSymbolSelect && tvIframe) {
        tvSymbolSelect.addEventListener('change', (e) => {
            const sym = e.target.value;
            tvIframe.src = `https://s.tradingview.com/widgetembed/?frameElementId=tradingview_widget&symbol=${sym}&interval=D&hidesidetoolbar=0&symboledit=1&saveimage=1&toolbarbg=f1f3f6&studies=%5B%5D&theme=dark&style=1&timezone=Etc%2FUTC`;
        });
    }

    // Chart.js Instances
    let fundChartInstance = null;
    let monteCarloChartInstance = null;
    let backtestChartInstance = null;
    let optionsPayoffChartInstance = null;

    // Load Initial Data
    loadFundData();
    loadScreenerData();
    runBacktest();
    calculateOptionsPayoff();
    loadMacroSignals();
    loadEducationGuides();

    // 1. Hedge Fund Portfolio & Risk Desk
    async function loadFundData() {
        try {
            // Load Fund Summary & Stress Tests
            const summaryRes = await fetch('/api/fund/summary');
            const fundData = await summaryRes.json();
            const s = fundData.summary;

            document.getElementById('fund-aum-val').textContent = `$${s.fund_equity.toLocaleString()}`;
            document.getElementById('fund-exposure').textContent = `$${(s.gross_exposure/1000).toFixed(1)}k / $${(s.net_exposure/1000).toFixed(1)}k`;
            document.getElementById('fund-leverage').textContent = `${s.leverage_factor}x`;

            // Populate Stress Tests Table
            const stressBody = document.querySelector('#stress-table tbody');
            stressBody.innerHTML = '';
            fundData.stress_tests.forEach(st => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${st.name}</strong></td>
                    <td style="color: #ef4444">${st.equity_shock_pct}%</td>
                    <td style="color: #f59e0b">+${st.volatility_surge_pct}%</td>
                    <td style="color: #ef4444">$${st.portfolio_impact_val.toLocaleString()}</td>
                    <td>${st.max_drawdown_sim}%</td>
                    <td><span class="source-tag" style="background: rgba(16, 185, 129, 0.2); color: #10b981;">${st.status}</span></td>
                `;
                stressBody.appendChild(tr);
            });

            // Load Simulation Performance
            const simRes = await fetch('/api/fund/simulation', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ initial_aum: 20000, months: 36, annual_return: 22.0, volatility: 12.0 })
            });
            const simData = await simRes.json();

            // Render Fund Performance Chart
            const ctxFund = document.getElementById('fundPerformanceChart').getContext('2d');
            if (fundChartInstance) fundChartInstance.destroy();
            fundChartInstance = new Chart(ctxFund, {
                type: 'line',
                data: {
                    labels: simData.fund_perf.months.map(m => `M${m}`),
                    datasets: [
                        {
                            label: 'Quant Alpha Fund AUM ($)',
                            data: simData.fund_perf.fund_aum,
                            borderColor: '#3b82f6',
                            backgroundColor: 'rgba(59, 130, 246, 0.1)',
                            fill: true,
                            tension: 0.3
                        },
                        {
                            label: 'S&P 500 Benchmark ($)',
                            data: simData.fund_perf.benchmark_sp500,
                            borderColor: '#94a3b8',
                            borderDash: [4, 4],
                            fill: false
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { labels: { color: '#94a3b8' } } },
                    scales: {
                        x: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } },
                        y: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } }
                    }
                }
            });

            // Render Monte Carlo Chart
            const ctxMc = document.getElementById('monteCarloChart').getContext('2d');
            if (monteCarloChartInstance) monteCarloChartInstance.destroy();
            monteCarloChartInstance = new Chart(ctxMc, {
                type: 'line',
                data: {
                    labels: simData.monte_carlo.months.map(m => `M${m}`),
                    datasets: [
                        {
                            label: '95th Percentile (Upside Target)',
                            data: simData.monte_carlo.p95_upside,
                            borderColor: '#10b981',
                            fill: false,
                            tension: 0.3
                        },
                        {
                            label: '50th Percentile (Median AUM)',
                            data: simData.monte_carlo.p50_median,
                            borderColor: '#3b82f6',
                            fill: false,
                            tension: 0.3
                        },
                        {
                            label: '5th Percentile (Downside VaR Limit)',
                            data: simData.monte_carlo.p5_downside,
                            borderColor: '#ef4444',
                            fill: false,
                            tension: 0.3
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { labels: { color: '#94a3b8' } } },
                    scales: {
                        x: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } },
                        y: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } }
                    }
                }
            });

        } catch (err) {
            console.error('Error loading fund data:', err);
        }
    }

    // 2. FinScreener Stock Factor Table
    async function loadScreenerData() {
        const sector = document.getElementById('screener-sector').value;
        try {
            const res = await fetch(`/api/screener?sector=${sector}`);
            const data = await res.json();
            const tbody = document.querySelector('#screener-table tbody');
            tbody.innerHTML = '';

            data.stocks.forEach(s => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${s.symbol}</strong></td>
                    <td>${s.name}</td>
                    <td><span class="source-tag">${s.sector}</span></td>
                    <td>$${s.price.toFixed(2)}</td>
                    <td>${s.pe_ratio}</td>
                    <td>${s.beta}</td>
                    <td>${s.rsi}</td>
                    <td><span style="color: ${s.iv_rank > 50 ? '#ef4444' : '#10b981'}">${s.iv_rank}%</span></td>
                    <td><strong style="color: #3b82f6">${s.momentum_factor}</strong></td>
                    <td>$${s.market_cap_b}B</td>
                `;
                tbody.appendChild(tr);
            });
        } catch (err) {
            console.error('Error loading screener data:', err);
        }
    }

    document.getElementById('screener-sector').addEventListener('change', loadScreenerData);

    // 3. Backtest Runner
    async function runBacktest() {
        const strategy_type = document.getElementById('bt-strategy').value;
        const fast_win = document.getElementById('bt-fast').value;
        const slow_win = document.getElementById('bt-slow').value;

        try {
            const res = await fetch('/api/backtest', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ strategy_type, fast_win, slow_win })
            });
            const data = await res.json();

            document.getElementById('bt-ret').textContent = `${data.backtest.total_return_pct >= 0 ? '+' : ''}${data.backtest.total_return_pct}%`;
            document.getElementById('bt-sharpe').textContent = data.backtest.sharpe_ratio;
            document.getElementById('bt-mdd').textContent = `${data.backtest.max_drawdown_pct}%`;
            document.getElementById('bt-ml-sig').textContent = data.ml_signal.signal;

            const ctxBt = document.getElementById('backtestChart').getContext('2d');
            if (backtestChartInstance) backtestChartInstance.destroy();
            backtestChartInstance = new Chart(ctxBt, {
                type: 'line',
                data: {
                    labels: data.backtest.equity_curve.map((_, i) => `Day ${i}`),
                    datasets: [{
                        label: 'Strategy Equity Curve ($)',
                        data: data.backtest.equity_curve,
                        borderColor: '#8b5cf6',
                        backgroundColor: 'rgba(139, 92, 246, 0.1)',
                        fill: true,
                        tension: 0.2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { labels: { color: '#94a3b8' } } },
                    scales: {
                        x: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } },
                        y: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } }
                    }
                }
            });
        } catch (err) {
            console.error('Error running backtest:', err);
        }
    }

    document.getElementById('backtest-form').addEventListener('submit', (e) => {
        e.preventDefault();
        runBacktest();
    });

    // 4. Options & Greeks Solver
    async function calculateOptionsPayoff() {
        const S = parseFloat(document.getElementById('opt-S').value);
        const K = parseFloat(document.getElementById('opt-K').value);
        const days = parseInt(document.getElementById('opt-DTE').value);
        const sigma = parseFloat(document.getElementById('opt-sigma').value) / 100.0;
        const r = parseFloat(document.getElementById('opt-r').value) / 100.0;
        const strategy = document.getElementById('opt-strategy').value;

        try {
            const priceRes = await fetch('/api/options/pricing', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ S, K, days, sigma, r })
            });
            const priceData = await priceRes.json();

            const callBox = document.getElementById('call-greeks-box');
            callBox.innerHTML = `
                <div class="greek-item"><div class="greek-label">Price</div><div class="greek-value">$${priceData.call_price}</div></div>
                <div class="greek-item"><div class="greek-label">Delta (Δ)</div><div class="greek-value">${priceData.call_greeks.delta}</div></div>
                <div class="greek-item"><div class="greek-label">Gamma (Γ)</div><div class="greek-value">${priceData.call_greeks.gamma}</div></div>
                <div class="greek-item"><div class="greek-label">Theta (Θ)</div><div class="greek-value">${priceData.call_greeks.theta}</div></div>
                <div class="greek-item"><div class="greek-label">Vega (ν)</div><div class="greek-value">${priceData.call_greeks.vega}</div></div>
                <div class="greek-item"><div class="greek-label">Rho (ρ)</div><div class="greek-value">${priceData.call_greeks.rho}</div></div>
            `;

            const putBox = document.getElementById('put-greeks-box');
            putBox.innerHTML = `
                <div class="greek-item"><div class="greek-label">Price</div><div class="greek-value">$${priceData.put_price}</div></div>
                <div class="greek-item"><div class="greek-label">Delta (Δ)</div><div class="greek-value">${priceData.put_greeks.delta}</div></div>
                <div class="greek-item"><div class="greek-label">Gamma (Γ)</div><div class="greek-value">${priceData.put_greeks.gamma}</div></div>
                <div class="greek-item"><div class="greek-label">Theta (Θ)</div><div class="greek-value">${priceData.put_greeks.theta}</div></div>
                <div class="greek-item"><div class="greek-label">Vega (ν)</div><div class="greek-value">${priceData.put_greeks.vega}</div></div>
                <div class="greek-item"><div class="greek-label">Rho (ρ)</div><div class="greek-value">${priceData.put_greeks.rho}</div></div>
            `;

            const payoffRes = await fetch('/api/options/payoff', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ strategy, S, K, days })
            });
            const payoffData = await payoffRes.json();

            const ctxPayoff = document.getElementById('optionsPayoffChart').getContext('2d');
            if (optionsPayoffChartInstance) optionsPayoffChartInstance.destroy();
            optionsPayoffChartInstance = new Chart(ctxPayoff, {
                type: 'line',
                data: {
                    labels: payoffData.stock_prices,
                    datasets: [
                        {
                            label: 'Payoff at Expiration (P&L)',
                            data: payoffData.payoff_at_expiry,
                            borderColor: '#10b981',
                            fill: false,
                            tension: 0.1
                        },
                        {
                            label: 'Current Payoff Curve',
                            data: payoffData.payoff_current,
                            borderColor: '#3b82f6',
                            borderDash: [4, 4],
                            fill: false
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { labels: { color: '#94a3b8' } } },
                    scales: {
                        x: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } },
                        y: { ticks: { color: '#94a3b8' }, grid: { color: '#202b42' } }
                    }
                }
            });

        } catch (err) {
            console.error('Error calculating options payoff:', err);
        }
    }

    document.getElementById('options-form').addEventListener('submit', (e) => {
        e.preventDefault();
        calculateOptionsPayoff();
    });

    // 5. Polymarket / Kalshi Macro Cards
    async function loadMacroSignals() {
        try {
            const res = await fetch('/api/macro_signals');
            const data = await res.json();
            const container = document.getElementById('macro-cards');
            container.innerHTML = '';

            data.prediction_markets.forEach(m => {
                const card = document.createElement('div');
                card.className = 'macro-card';
                card.innerHTML = `
                    <div class="macro-card-header">
                        <span class="source-tag">${m.source}</span>
                        <span class="stat-meta positive">${m.change_24h_pct >= 0 ? '+' : ''}${m.change_24h_pct}% (24h)</span>
                    </div>
                    <h4 style="margin-top: 0.5rem;">${m.event}</h4>
                    <div class="prob-val">${m.probability_pct}% Probability</div>
                    <p style="font-size: 0.8rem; color: #94a3b8;">${m.implied_sentiment}</p>
                `;
                container.appendChild(card);
            });
        } catch (err) {
            console.error('Error loading macro signals:', err);
        }
    }

    // 6. Quant Academy Guides
    async function loadEducationGuides() {
        try {
            const res = await fetch('/api/education');
            const data = await res.json();
            const container = document.getElementById('edu-cards');
            container.innerHTML = '';

            data.guides.forEach(g => {
                const card = document.createElement('div');
                card.className = 'edu-card';
                card.innerHTML = `
                    <span class="source-tag">${g.category}</span>
                    <h3 style="margin: 0.5rem 0; font-size: 1.1rem;">${g.title}</h3>
                    <p style="font-size: 0.85rem; color: #94a3b8; margin-bottom: 0.5rem;">${g.summary}</p>
                    <div style="background: #0b0f19; padding: 0.5rem; border-radius: 4px; font-family: monospace; color: #3b82f6; margin-bottom: 0.5rem;">${g.formula}</div>
                    <p style="font-size: 0.8rem; color: #10b981;"><strong>Key Takeaway:</strong> ${g.key_takeaway}</p>
                    <div class="edu-links">
                        <a href="${g.investopedia_url}" target="_blank" class="edu-link"><i class="fa-solid fa-book-open"></i> Investopedia Guide</a>
                        <a href="${g.khan_academy_url}" target="_blank" class="edu-link"><i class="fa-solid fa-graduation-cap"></i> Khan Academy Economics</a>
                    </div>
                `;
                container.appendChild(card);
            });
        } catch (err) {
            console.error('Error loading education guides:', err);
        }
    }
});
