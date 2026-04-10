document.addEventListener('DOMContentLoaded', () => {
    const btnCompute = document.getElementById('btnCompute');
    const ctx = document.getElementById('collapseChart').getContext('2d');
    
    const collapseChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [
                { label: 'Classical Pooled HR', data: [], backgroundColor: '#52525b', barThickness: 12 },
                { label: 'Quantum Collapsed HR', data: [], backgroundColor: '#38bdf8', barThickness: 12 }
            ]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: '#27272a' }, ticks: { color: '#a1a1aa' } },
                x: { grid: { color: '#27272a' }, ticks: { color: '#f8fafc' } }
            },
            plugins: {
                legend: { labels: { color: '#f8fafc' } },
                title: { display: true, text: 'Evidence Wave Collapse (Hazard Ratios)', color: '#a1a1aa' }
            }
        }
    });

    btnCompute.addEventListener('click', async () => {
        btnCompute.disabled = true;
        btnCompute.textContent = 'Observing State...';
        
        try {
            const resp = await fetch('data/collapsar_results.json');
            const result = await resp.json();
            const data = result.data;
            
            // Update Chart
            collapseChart.data.labels = data.map(d => d.review_name);
            collapseChart.data.datasets[0].data = data.map(d => d.classical_hr);
            collapseChart.data.datasets[1].data = data.map(d => d.quantum_collapsed_hr);
            collapseChart.update();
            
            // Update Metrics
            const avgEntropy = data.reduce((s, d) => s + d.von_neumann_entropy, 0) / data.length;
            const avgVal = data.reduce((s, d) => s + d.observer_validity, 0) / data.length;
            
            document.getElementById('avgEntropy').textContent = avgEntropy.toFixed(3);
            document.getElementById('avgValidity').textContent = (avgVal * 100).toFixed(1) + '%';
            
            // Update Details
            const detailsDiv = document.getElementById('reviewDetails');
            detailsDiv.innerHTML = data.map(d => `
                <div class="review-card">
                    <h3>${d.review_name}</h3>
                    <p>Trials: ${d.trials_count}</p>
                    <p>Classical HR: ${d.classical_hr.toFixed(2)}</p>
                    <p>Collapsed HR: <span class="quantum-shift">${d.quantum_collapsed_hr.toFixed(2)}</span></p>
                    <p>Entropy: ${d.von_neumann_entropy.toFixed(3)}</p>
                </div>
            `).join('');
            
        } catch (e) {
            console.error('Failed to load quantum data:', e);
        } finally {
            btnCompute.textContent = 'Collapse Evidence Wave';
            btnCompute.disabled = false;
        }
    });

    // Auto-load if data exists
    btnCompute.click();
});
