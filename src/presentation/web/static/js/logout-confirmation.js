const logoutTrigger = document.getElementById("logout-trigger");
const logoutModal = document.getElementById("logout-modal");
const logoutCancel = document.getElementById("logout-cancel");

if (logoutTrigger && logoutModal && logoutCancel) {
  const openModal = () => {
    logoutModal.classList.add("is-open");
    logoutModal.setAttribute("aria-hidden", "false");
  };

  const closeModal = () => {
    logoutModal.classList.remove("is-open");
    logoutModal.setAttribute("aria-hidden", "true");
  };

  logoutTrigger.addEventListener("click", openModal);
  logoutCancel.addEventListener("click", closeModal);

  logoutModal.addEventListener("click", (event) => {
    if (event.target === logoutModal) {
      closeModal();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && logoutModal.classList.contains("is-open")) {
      closeModal();
    }
  });
}
