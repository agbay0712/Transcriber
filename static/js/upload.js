/* ─────────────────────────────────────────
   upload.js  —  upload page interactions
   ───────────────────────────────────────── */

(function () {
  const input        = document.getElementById('file-input');
  const dropZone     = document.getElementById('drop-zone');
  const fileInfo     = document.getElementById('file-info');
  const fileName     = document.getElementById('file-name');
  const submitBtn    = document.getElementById('submit-btn');
  const progressWrap = document.getElementById('progress-wrap');
  const progressBar  = document.getElementById('progress-bar');
  const progressPct  = document.getElementById('progress-pct');
  const loadingLabel = document.getElementById('loading-label');
  const form         = document.getElementById('upload-form');

  if (!input || !dropZone || !form) return;

  // ── Show selected file & enable button ────────────────────────────────────
  function showFile(file) {
    if (!file) return;
    fileName.textContent = file.name;
    fileInfo.style.display = 'flex';
    submitBtn.disabled = false;
  }

  // ── Update progress bar ───────────────────────────────────────────────────
  function setProgress(pct, label) {
    progressBar.style.width = pct + '%';
    progressPct.textContent = pct + '%';
    if (label) loadingLabel.textContent = label;
  }

  // ── File input change ─────────────────────────────────────────────────────
  input.addEventListener('change', function () {
    if (this.files && this.files.length > 0) showFile(this.files[0]);
  });

  dropZone.addEventListener('click', function () {
    setTimeout(function () {
      if (input.files && input.files.length > 0) showFile(input.files[0]);
    }, 300);
  });

  // ── Drag events ───────────────────────────────────────────────────────────
  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
  });

  dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('dragover');
  });

  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const dt = new DataTransfer();
    dt.items.add(file);
    input.files = dt.files;
    showFile(file);
  });

  // ── Form submit ───────────────────────────────────────────────────────────
  // Strategy: show loading UI immediately, then let the form submit normally.
  // Django handles the redirect — the browser navigates naturally to /result/.
  // Progress is simulated since we can't track server-side Whisper time.
  form.addEventListener('submit', (e) => {
    if (!input.files || !input.files[0]) {
      e.preventDefault();
      return;
    }

    // Show loading state immediately
    submitBtn.disabled = true;
    submitBtn.classList.add('is-loading');
    progressWrap.classList.add('visible');
    setProgress(0, 'Uploading…');

    // Simulate progress while the form is submitting + server is transcribing.
    // The browser will navigate away once Django responds, ending the animation.
    let current = 0;
    const interval = setInterval(() => {
      if (current >= 95) { clearInterval(interval); return; }

      if (current < 30) {
        // Fast at first (uploading phase feel)
        current = Math.min(current + 3, 30);
        setProgress(current, 'Uploading… ' + current + '%');
      } else if (current < 60) {
        // Slow down (upload finishing)
        current = Math.min(current + 2, 60);
        setProgress(current, 'Uploading… ' + current + '%');
      } else {
        // Very slow crawl (Whisper is transcribing on the server)
        current = Math.min(current + 1, 95);
        setProgress(current, 'Transcribing… ' + current + '%');
      }
    }, 500);

    // Allow the form to submit normally — do NOT call e.preventDefault() here
    // Django will redirect to /result/ when done, navigating the browser away
  });

})();