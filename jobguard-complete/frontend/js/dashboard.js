// ============================================
//  dashboard.js — Dashboard chart & interactions
//  JobGuard AI
// ============================================

const DAYS  = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const SCANS = [28, 42, 35, 58, 67, 45, 52];
const TYPES = ['', 'amber', '', '', '', 'amber', ''];   // '' = red (default)

/**
 * Build the mini weekly bar chart
 */
function buildChart() {
  const chart = document.getElementById('mini-chart');
  if (!chart) return;
  if (chart.children.length > 0) return; // already built

  const max = Math.max(...SCANS);

  DAYS.forEach((day, i) => {
    const pct = (SCANS[i] / max) * 100;

    const wrap = document.createElement('div');
    wrap.className = 'mini-bar-wrap';

    const bar = document.createElement('div');
    bar.className = `mini-bar ${TYPES[i]}`;
    bar.style.height = '0px';
    bar.style.transition = `height 0.8s ease ${i * 0.08}s`;

    const label = document.createElement('div');
    label.className = 'mini-bar-label';
    label.textContent = day;

    wrap.appendChild(bar);
    wrap.appendChild(label);
    chart.appendChild(wrap);

    // Animate after a tiny delay so transition fires
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        bar.style.height = pct + 'px';
      });
    });
  });
}

// Run on page load
document.addEventListener('DOMContentLoaded', buildChart);
