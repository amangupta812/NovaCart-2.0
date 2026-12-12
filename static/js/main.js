document.addEventListener('DOMContentLoaded', () => {
  // Show loading spinner on forms with data-loading="true"
  document.querySelectorAll('form[data-loading="true"]').forEach((form) => {
    form.addEventListener('submit', () => {
      const btn = form.querySelector('button[type="submit"]');
      if (btn && !btn.disabled) {
        btn.disabled = true;
        btn.innerHTML =
          '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Loading...';
      }
    });
  });

  // Auto-dismiss alerts after 4 seconds
  document.querySelectorAll('.alert.auto-dismiss').forEach((alertEl) => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
      bsAlert.close();
    }, 4000);
  });
});
