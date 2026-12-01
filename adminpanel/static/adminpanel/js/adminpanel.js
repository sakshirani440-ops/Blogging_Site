document.addEventListener('DOMContentLoaded', function () {
  var sidebar = document.getElementById('sidebar');
  var sidebarToggle = document.getElementById('sidebarToggle');
  var mobileSidebarToggle = document.getElementById('mobileSidebarToggle');
  var sidebarOverlay = document.getElementById('sidebarOverlay');

  function setSidebarToggleIcon(isOpen) {
    if (!sidebarToggle) return;
    var icon = sidebarToggle.querySelector('i');
    if (!icon) return;
    icon.classList.toggle('bi-list', !isOpen);
    icon.classList.toggle('bi-x', isOpen);
  }

  function closeSidebar() {
    sidebar.classList.remove('open');
    sidebarOverlay.classList.remove('show');
    setSidebarToggleIcon(false);
  }

  function openSidebar() {
    sidebar.classList.add('open');
    sidebarOverlay.classList.add('show');
    setSidebarToggleIcon(true);
  }

  if (sidebarToggle) {
    sidebarToggle.addEventListener('click', function () {
      var isOpen = sidebar.classList.toggle('open');
      sidebarOverlay.classList.toggle('show');
      setSidebarToggleIcon(isOpen);
    });
  }

  if (mobileSidebarToggle) {
    mobileSidebarToggle.addEventListener('click', function () {
      openSidebar();
    });
  }

  if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', function () {
      closeSidebar();
    });
  }
});
