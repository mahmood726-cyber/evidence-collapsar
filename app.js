document.addEventListener('DOMContentLoaded', () => {
    const btnCompute = document.getElementById('btnCompute');
    const avgEntropy = document.getElementById('avgEntropy');
    const avgValidity = document.getElementById('avgValidity');
    const avgCollapse = document.getElementById('avgCollapse');
    const statusBanner = document.getElementById('statusBanner');
    const auditStamp = document.getElementById('auditStamp');
    const reviewCount = document.getElementById('reviewCount');
    const detailsDiv = document.getElementById('reviewDetails');
    const chartRoot = document.getElementById('collapseChart');
    const REQUIRED_FIELDS = [
        'review_name',
        'trials_count',
        'classical_hr',
        'quantum_collapsed_hr',
        'von_neumann_entropy',
        'observer_validity',
        'collapse_factor',
    ];

    function formatPercent(value) {
        return `${(Number(value) * 100).toFixed(1)}%`;
    }

    function formatValue(value) {
        return Number(value).toFixed(3);
    }

    function setStatus(message, tone = 'info') {
        statusBanner.textContent = message;
        statusBanner.dataset.tone = tone;
    }

    function getEmbeddedPayload() {
        if (window.__COLLAPSAR_DATA__ && Array.isArray(window.__COLLAPSAR_DATA__.data)) {
            return window.__COLLAPSAR_DATA__;
        }

        return null;
    }

    function setMetricFallback() {
        avgEntropy.textContent = '--';
        avgValidity.textContent = '--';
        avgCollapse.textContent = '--';
    }

    function renderEmptyState(message, tone = 'info') {
        const empty = document.createElement('div');
        empty.className = `empty-state ${tone}`;
        empty.textContent = message;
        detailsDiv.replaceChildren(empty);
    }

    function validateRecord(record) {
        for (const field of REQUIRED_FIELDS) {
            if (!(field in record)) {
                throw new Error(`Missing required field: ${field}`);
            }
        }

        const numericFields = REQUIRED_FIELDS.filter((field) => field !== 'review_name');
        for (const field of numericFields) {
            if (!Number.isFinite(record[field])) {
                throw new Error(`Field ${field} must be numeric`);
            }
        }
    }

    function classifyReview(review) {
        if (review.collapse_factor < 0.35 || review.von_neumann_entropy > 0.75) {
            return { tone: 'fragile', label: 'High collapse' };
        }
        if (review.collapse_factor < 0.65 || review.von_neumann_entropy > 0.45) {
            return { tone: 'mixed', label: 'Moderate collapse' };
        }
        return { tone: 'stable', label: 'Low collapse' };
    }

    function makeMetric(label, value) {
        const row = document.createElement('div');
        row.className = 'detail-metric';

        const term = document.createElement('dt');
        term.textContent = label;

        const desc = document.createElement('dd');
        desc.textContent = value;

        row.append(term, desc);
        return row;
    }

    function renderDetails(data) {
        const cards = data.map((review) => {
            const article = document.createElement('article');
            const badge = document.createElement('span');
            const title = document.createElement('h3');
            const summary = document.createElement('p');
            const metrics = document.createElement('dl');
            const tone = classifyReview(review);

            article.className = 'review-card';
            article.dataset.tone = tone.tone;

            badge.className = 'review-badge';
            badge.textContent = tone.label;

            title.textContent = review.review_name;

            summary.className = 'review-summary';
            summary.textContent = `${review.trials_count} trials | collapse factor ${formatPercent(review.collapse_factor)}`;

            metrics.className = 'detail-grid';
            metrics.append(
                makeMetric('Classical HR', Number(review.classical_hr).toFixed(2)),
                makeMetric('Collapsed HR', Number(review.quantum_collapsed_hr).toFixed(2)),
                makeMetric('Entropy', formatValue(review.von_neumann_entropy)),
                makeMetric('Validity', formatPercent(review.observer_validity))
            );

            article.append(badge, title, summary, metrics);
            return article;
        });

        detailsDiv.replaceChildren(...cards);
        reviewCount.textContent = `${data.length} simulated review bundles loaded.`;
    }

    function renderMetrics(data) {
        const average = (getter) => data.reduce((sum, record) => sum + getter(record), 0) / data.length;

        avgEntropy.textContent = formatValue(average((record) => record.von_neumann_entropy));
        avgValidity.textContent = formatPercent(average((record) => record.observer_validity));
        avgCollapse.textContent = formatPercent(average((record) => record.collapse_factor));
    }

    function renderChart(data) {
        const maxValue = Math.max(
            1.0,
            ...data.flatMap((record) => [Number(record.classical_hr), Number(record.quantum_collapsed_hr)])
        );

        const chartRows = data.map((record) => {
            const row = document.createElement('div');
            const label = document.createElement('div');
            const bars = document.createElement('div');
            const classical = document.createElement('div');
            const collapsed = document.createElement('div');

            row.className = 'bar-row';

            label.className = 'bar-label';
            label.textContent = record.review_name;

            bars.className = 'bar-track-group';

            classical.className = 'bar-track classical';
            classical.innerHTML = `
                <span class="bar-name">Classical</span>
                <span class="bar-fill" style="width: ${(Number(record.classical_hr) / maxValue) * 100}%"></span>
                <span class="bar-value">${Number(record.classical_hr).toFixed(2)}</span>
            `;

            collapsed.className = 'bar-track collapsed';
            collapsed.innerHTML = `
                <span class="bar-name">Collapsed</span>
                <span class="bar-fill" style="width: ${(Number(record.quantum_collapsed_hr) / maxValue) * 100}%"></span>
                <span class="bar-value">${Number(record.quantum_collapsed_hr).toFixed(2)}</span>
            `;

            bars.append(classical, collapsed);
            row.append(label, bars);
            return row;
        });

        chartRoot.replaceChildren(...chartRows);
    }

    function resetChart() {
        const empty = document.createElement('div');
        empty.className = 'empty-state';
        empty.textContent = 'No chart data available.';
        chartRoot.replaceChildren(empty);
    }

    function renderAudit(audit) {
        if (!audit || !audit.timestamp) {
            auditStamp.textContent = 'Audit stamp unavailable.';
            return;
        }

        const timestamp = new Date(audit.timestamp);
        auditStamp.textContent = `Audit: ${timestamp.toLocaleString()} | ${audit.source_reviews ?? '?'} reviews`;
    }

    async function loadResults() {
        btnCompute.disabled = true;
        btnCompute.textContent = 'Observing State...';
        setStatus('Loading simulated review bundle...', 'loading');

        try {
            let payload = getEmbeddedPayload();
            let sourceLabel = 'embedded JS bundle';

            if (!payload) {
                sourceLabel = 'JSON artifact';
                const response = await fetch('data/collapsar_results.json', { cache: 'no-store' });
                if (!response.ok) {
                    throw new Error(`Data fetch failed with status ${response.status}`);
                }

                payload = await response.json();
            }

            if (!payload || !Array.isArray(payload.data) || payload.data.length === 0) {
                throw new Error('The simulated review bundle is empty.');
            }

            payload.data.forEach(validateRecord);

            renderChart(payload.data);
            renderMetrics(payload.data);
            renderDetails(payload.data);
            renderAudit(payload.audit);
            setStatus(`Loaded ${payload.data.length} review bundles from ${sourceLabel}.`, 'success');
        } catch (error) {
            console.error('Failed to load quantum data:', error);
            resetChart();
            setMetricFallback();
            reviewCount.textContent = '0 simulated review bundles loaded.';
            renderAudit(null);
            renderEmptyState(
                'Could not load the simulated review bundle. Serve the repo over HTTP and rerun the collapse.',
                'error'
            );
            setStatus(error.message, 'error');
        } finally {
            btnCompute.textContent = 'Collapse Evidence Wave';
            btnCompute.disabled = false;
        }
    }

    btnCompute.addEventListener('click', () => {
        void loadResults();
    });

    void loadResults();
});
