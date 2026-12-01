document.addEventListener('DOMContentLoaded', function () {
  const yearElement = document.getElementById('footerYear');
  if (yearElement) {
    yearElement.textContent = new Date().getFullYear();
  }

  const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
  const navbarCollapse = document.getElementById('mainNavbar');
  if (navbarCollapse && navLinks.length) {
    const collapse = new bootstrap.Collapse(navbarCollapse, { toggle: false });
    navLinks.forEach((link) => {
      link.addEventListener('click', () => {
        if (window.getComputedStyle(document.querySelector('.navbar-toggler')).display !== 'none') {
          collapse.hide();
        }
      });
    });
  }

  const forgotPasswordForm = document.getElementById('forgotPasswordForm');
  if (forgotPasswordForm) {
    forgotPasswordForm.addEventListener('submit', function (event) {
      event.preventDefault();
      const forgotModalEl = document.getElementById('forgotPasswordModal');
      const emailSentModalEl = document.getElementById('emailSentModal');
      if (forgotModalEl && emailSentModalEl) {
        const forgotModal = bootstrap.Modal.getInstance(forgotModalEl) || new bootstrap.Modal(forgotModalEl);
        forgotModal.hide();
        const emailSentModal = new bootstrap.Modal(emailSentModalEl);
        emailSentModal.show();
      }
    });
  }
});
