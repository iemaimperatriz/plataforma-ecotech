const sidebar = document.getElementById("app-sidebar");
const toggleButton = document.getElementById("sidebar-toggle");
const toggleIcon = document.getElementById("sidebar-toggle-icon");
const backdrop = document.getElementById("sidebar-backdrop");

if (sidebar && toggleButton && toggleIcon && backdrop) {
  const setClosedState = () => {
    toggleIcon.classList.remove("fa-xmark");
    toggleIcon.classList.add("fa-bars");
    toggleButton.classList.remove("is-open");
    toggleButton.setAttribute("aria-label", "Abrir menu");
    toggleButton.setAttribute("aria-expanded", "false");
  };

  const setOpenState = () => {
    toggleIcon.classList.remove("fa-bars");
    toggleIcon.classList.add("fa-xmark");
    toggleButton.classList.add("is-open");
    toggleButton.setAttribute("aria-label", "Fechar menu");
    toggleButton.setAttribute("aria-expanded", "true");
  };

  const closeSidebar = () => {
    sidebar.classList.remove("is-open");
    backdrop.classList.remove("is-open");
    setClosedState();
  };

  const openSidebar = () => {
    sidebar.classList.add("is-open");
    backdrop.classList.add("is-open");
    setOpenState();
  };

  toggleButton.addEventListener("click", () => {
    if (sidebar.classList.contains("is-open")) {
      closeSidebar();
    } else {
      openSidebar();
    }
  });

  backdrop.addEventListener("click", closeSidebar);

  sidebar.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", closeSidebar);
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 860) {
      closeSidebar();
    }
  });

  setClosedState();
}
