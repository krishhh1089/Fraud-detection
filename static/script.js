let totalScanned = 0;
let totalFrauds = 0;

function updateMetrics() {
    document.getElementById('total-scanned').innerText = totalScanned;
    document.getElementById('total-frauds').innerText = totalFrauds;
}

function createRow(trx) {
    const tr = document.createElement('tr');
    
    // Add fraud styling class if applicable
    if (trx.is_fraud) {
        tr.classList.add('row-fraudulent');
    }

    // Create timestamp
    const now = new Date();
    const timeString = now.toISOString().split('T')[1].split('.')[0]; // HH:MM:SS
    
    // Status Badge
    let statusHTML = '';
    if (trx.is_fraud) {
        statusHTML = `<span class="badge badge-error">BLOCKED (FRAUD)</span>`;
    } else {
        statusHTML = `<span class="badge badge-success">CLEARED</span>`;
    }

    // Risk score color logic
    let riskColor = '#4cd137'; // Green
    if (trx.risk_score > 0.5) riskColor = '#fbc531'; // Yellow
    if (trx.risk_score > 0.8) riskColor = '#e84118'; // Red

    tr.innerHTML = `
        <td class="mono-text">${trx.trx_id}</td>
        <td>${timeString}</td>
        <td class="amount-text">${trx.amount}</td>
        <td class="mono-text params">[${trx.v1.toFixed(2)}, ${trx.v2.toFixed(2)}, ${trx.v3.toFixed(2)}...]</td>
        <td style="color: ${riskColor}; font-weight: 600;">${(trx.risk_score * 100).toFixed(1)}%</td>
        <td>${statusHTML}</td>
    `;

    return tr;
}

async function fetchTransactions() {
    try {
        const response = await fetch('/api/stream');
        const data = await response.json();
        
        const tbody = document.getElementById('transactions-body');
        
        data.transactions.forEach(trx => {
            totalScanned++;
            if (trx.is_fraud) {
                totalFrauds++;
            }

            const newRow = createRow(trx);
            tbody.insertBefore(newRow, tbody.firstChild);

            // Add animation class
            newRow.classList.add('new-row-animation');

            // Limit table rows to prevent memory leak
            if (tbody.children.length > 50) {
                tbody.removeChild(tbody.lastChild);
            }
        });

        updateMetrics();

    } catch (error) {
        console.error("Error fetching transactions:", error);
    }
}

// Start polling every 3.5 seconds
setInterval(fetchTransactions, 3500);

// Initial fetch
fetchTransactions();
