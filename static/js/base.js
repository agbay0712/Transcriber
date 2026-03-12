/* ─────────────────────────────────────────
   base.js  —  shared utilities
   ───────────────────────────────────────── */

/**
 * Count words in the text content of a DOM element.
 * @param {string} elementId
 * @returns {number}
 */
function countWords(elementId) {
  const el = document.getElementById(elementId);
  if (!el) return 0;
  const text = el.textContent.trim();
  return text ? text.split(/\s+/).length : 0;
}

/**
 * Copy the text content of a DOM element to the clipboard.
 * Briefly updates the button label to confirm the action.
 * @param {string} targetId
 * @param {HTMLElement} btn
 */
function copyText(targetId, btn) {
  const text = document.getElementById(targetId)?.textContent?.trim() ?? '';

  navigator.clipboard.writeText(text).then(() => {
    if (!btn) return;
    const original = btn.innerHTML;
    btn.textContent = 'Copied!';
    setTimeout(() => { btn.innerHTML = original; }, 1800);
  });
}