// static/dashboard.js
document.addEventListener('DOMContentLoaded', () => {
  /* ---------------------------
     Chart (users over time)
     --------------------------- */
  const canvas = document.getElementById('trendChart');
  if (canvas && window.Chart) {
    // If the template already initializes a specialized chart, skip creating the generic one.
    if (canvas.getAttribute('data-skip-init') === 'true') return;
    try {
      const ctx = canvas.getContext('2d');
      const labels = Array.from({ length: 30 }, (_, i) => `Day ${i + 1}`);
      const data = {
        labels,
        datasets: [{
          label: 'Active users',
          data: labels.map((_, i) => Math.round(700 + Math.sin(i / 4) * 80 + Math.random() * 60)),
          fill: true,
          backgroundColor: 'rgba(91,134,229,0.14)',
          borderColor: 'rgba(91,134,229,1)',
          tension: 0.3
        }]
      };
      // eslint-disable-next-line no-unused-vars
      const trendChart = new Chart(ctx, {
        type: 'line',
        data,
        options: {
          maintainAspectRatio: true,
          aspectRatio: 2,
          scales: {
            x: { display: false },
            y: { ticks: { color: 'rgba(255,255,255,0.7)' } }
          },
          plugins: { legend: { display: false } }
        }
      });
    } catch (e) {
      // guard: if Chart fails, don't break the rest of the script
      console.warn('Chart init failed:', e);
    }
  }

  /* ---------------------------
     Sidebar toggle (class toggle so CSS handles layout)
     CSS suggestion: .sidebar.collapsed { transform: translateX(-100%); } etc.
     --------------------------- */
  const btnToggle = document.getElementById('btnToggle');
  if (btnToggle) {
    btnToggle.addEventListener('click', () => {
      const sb = document.getElementById('sidebar');
      if (!sb) return;
      sb.classList.toggle('collapsed');
      btnToggle.classList.toggle('is-collapsed');
    });
  }

  /* ---------------------------
     Export CSV (cleaner cleanup)
     --------------------------- */
  const exportBtn = document.getElementById('exportCsv');
  if (exportBtn) {
    exportBtn.addEventListener('click', () => {
      const csv = "id,user,amount,status,date\n1123,Mugdha,49.00,Paid,2025-11-03\n1122,John,29.00,Pending,2025-11-02\n1121,Sara,199.00,Failed,2025-11-01\n";
      const blob = new Blob([csv], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'transactions.csv';
      document.body.appendChild(a);
      a.click();
      a.remove();
      // revoke after a short delay to ensure download started
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
  }

  /* ---------------------------
     Profile popup (avatar top-right)
     - toggles aria-hidden / aria-expanded
     - closes on outside click or Escape
     - simple focus trap to keep tab inside popup while open
     --------------------------- */
  const profileBtn = document.getElementById('profileBtn');
  const profilePopup = document.getElementById('profilePopup');

  if (profileBtn && profilePopup) {
    const focusableSelector = 'a[href], button:not([disabled]), input, [tabindex]:not([tabindex="-1"])';

    function openProfilePopup() {
      profilePopup.setAttribute('aria-hidden', 'false');
      profileBtn.setAttribute('aria-expanded', 'true');
      // remember first focusable element
      const focusables = Array.from(profilePopup.querySelectorAll(focusableSelector));
      if (focusables.length) focusables[0].focus();
      document.addEventListener('click', outsideClickHandler);
      document.addEventListener('keydown', escapeHandler);
      document.addEventListener('keydown', trapTabHandler);
    }

    function closeProfilePopup() {
      profilePopup.setAttribute('aria-hidden', 'true');
      profileBtn.setAttribute('aria-expanded', 'false');
      profileBtn.focus();
      document.removeEventListener('click', outsideClickHandler);
      document.removeEventListener('keydown', escapeHandler);
      document.removeEventListener('keydown', trapTabHandler);
    }

    function toggleProfilePopup(e) {
      e.stopPropagation();
      const hidden = profilePopup.getAttribute('aria-hidden') === 'true' || profilePopup.getAttribute('aria-hidden') === null;
      if (hidden) openProfilePopup(); else closeProfilePopup();
    }

    function outsideClickHandler(e) {
      if (!profilePopup.contains(e.target) && !profileBtn.contains(e.target)) {
        closeProfilePopup();
      }
    }

    function escapeHandler(e) {
      if (e.key === 'Escape') closeProfilePopup();
    }

    // Basic tab trap: keep focus within popup
    function trapTabHandler(e) {
      if (e.key !== 'Tab') return;
      const focusables = Array.from(profilePopup.querySelectorAll(focusableSelector)).filter(el => el.offsetParent !== null);
      if (!focusables.length) return;

      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (e.shiftKey) { // shift + tab
        if (document.activeElement === first) {
          e.preventDefault();
          last.focus();
        }
      } else { // tab
        if (document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    }

    profileBtn.addEventListener('click', toggleProfilePopup);

    // Close popup on navigation inside the popup (e.g., View profile link)
    profilePopup.addEventListener('click', (e) => {
      const t = e.target;
      if (t.tagName === 'A' && t.getAttribute('href')) {
        // let browser handle navigation but close popup
        closeProfilePopup();
      }
    });
  }

  /* ---------------------------
     Additional small UI helpers you can add later
     --------------------------- */

  // Example: simple search filter for users table (if you add an input#searchInput)
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      const q = e.target.value.trim().toLowerCase();
      const rows = document.querySelectorAll('table.user-table tbody tr');
      rows.forEach(row => {
        const text = row.innerText.toLowerCase();
        row.style.display = text.includes(q) ? '' : 'none';
      });
    });
  }

});
