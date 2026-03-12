/* ─────────────────────────────────────────
   result.js  —  result page interactions
   ───────────────────────────────────────── */

(function () {
  /* ── Word counts ── */
  const phoneticWc = document.getElementById('phonetic-wc');
  const standardWc = document.getElementById('standard-wc');

  if (phoneticWc) {
    phoneticWc.textContent = countWords('phonetic-content').toLocaleString();
  }
  if (standardWc) {
    standardWc.textContent = countWords('standard-content').toLocaleString();
  }

  /* ── Copy buttons ── */
  document.querySelectorAll('.copy-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const targetId = btn.dataset.target;
      if (targetId) copyText(targetId, btn);
    });
  });
})();