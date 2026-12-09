/* ── Auto-dismiss alerts ─────────────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.alert').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity 0.5s ease';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    }, 4000);
  });

  /* ── Upload zone drag-and-drop ─────────────────────────────────────────── */
  const zone = document.getElementById('upload-zone');
  const fileInput = document.getElementById('id_query_image');
  const preview = document.getElementById('img-preview');

  if (zone && fileInput) {
    zone.addEventListener('click', () => fileInput.click());

    zone.addEventListener('dragover', e => {
      e.preventDefault();
      zone.classList.add('dragover');
    });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
    zone.addEventListener('drop', e => {
      e.preventDefault();
      zone.classList.remove('dragover');
      const file = e.dataTransfer.files[0];
      if (file) setFile(file);
    });

    fileInput.addEventListener('change', () => {
      if (fileInput.files[0]) setFile(fileInput.files[0]);
    });

    function setFile(file) {
      // Transfer to the real input
      const dt = new DataTransfer();
      dt.items.add(file);
      fileInput.files = dt.files;

      // Show preview
      const reader = new FileReader();
      reader.onload = e => {
        if (preview) {
          preview.src = e.target.result;
          preview.style.display = 'block';
        }
        const label = zone.querySelector('p');
        if (label) label.textContent = `Selected: ${file.name}`;
      };
      reader.readAsDataURL(file);
    }
  }

  /* ── Match bar animation ───────────────────────────────────────────────── */
  document.querySelectorAll('.result-match-fill').forEach(bar => {
    const pct = bar.dataset.pct || '0';
    setTimeout(() => { bar.style.width = pct + '%'; }, 200);
  });

  /* ── Confirm delete ────────────────────────────────────────────────────── */
  document.querySelectorAll('[data-confirm]').forEach(btn => {
    btn.addEventListener('click', e => {
      if (!confirm(btn.dataset.confirm)) e.preventDefault();
    });
  });

  /* ── Active nav link ───────────────────────────────────────────────────── */
  const path = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(link => {
    if (link.getAttribute('href') === path) link.classList.add('active');
  });

  /* ── Mobile sidebar toggle ─────────────────────────────────────────────── */
  const toggle = document.getElementById('sidebar-toggle');
  const sidebar = document.getElementById('sidebar');
  if (toggle && sidebar) {
    toggle.addEventListener('click', () => sidebar.classList.toggle('open'));
  }
});
