// Sidebar show/hide logic for mobile and desktop
const sidebar = document.getElementById('dashboardSidebar');
const sidebarOverlay = document.getElementById('sidebarOverlay');
const sidebarToggle = document.getElementById('sidebarToggle');
const sidebarToggleMobileBtn = document.getElementById('sidebarToggleMobile');

function toggleSidebar() {
  if (!sidebar) return;
  sidebar.classList.toggle('show');
  sidebarOverlay.classList.toggle('show');
}

if (sidebarToggle) {
  sidebarToggle.addEventListener('click', function () {
    toggleSidebar();
  });
}

if (sidebarToggleMobileBtn) {
  sidebarToggleMobileBtn.addEventListener('click', function () {
    toggleSidebar();
  });
}

if (sidebarOverlay) {
  sidebarOverlay.addEventListener('click', function () {
    sidebar.classList.remove('show');
    sidebarOverlay.classList.remove('show');
  });
}
