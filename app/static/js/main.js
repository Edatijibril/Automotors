document.addEventListener("DOMContentLoaded", function () {
  // Mobile nav toggle
  const navToggle = document.getElementById("navToggle");
  const mainNav = document.getElementById("mainNav");
  if (navToggle && mainNav) {
    navToggle.addEventListener("click", function () {
      mainNav.classList.toggle("open");
    });
  }

  // Live image preview when adding/editing a car
  const imageInput = document.getElementById("imageInput");
  const imagePreview = document.getElementById("imagePreview");
  if (imageInput && imagePreview) {
    imageInput.addEventListener("change", function () {
      const file = imageInput.files[0];
      if (file) {
        imagePreview.src = URL.createObjectURL(file);
        imagePreview.style.display = "block";
      }
    });
  }

  // Admin sidebar collapse (mobile drawer)
  const adminNavToggle = document.getElementById("adminNavToggle");
  const adminSidebar = document.getElementById("adminSidebar");
  const adminSidebarBackdrop = document.getElementById("adminSidebarBackdrop");
  if (adminNavToggle && adminSidebar && adminSidebarBackdrop) {
    const closeSidebar = () => {
      adminSidebar.classList.remove("open");
      adminSidebarBackdrop.classList.remove("open");
    };
    adminNavToggle.addEventListener("click", function () {
      adminSidebar.classList.toggle("open");
      adminSidebarBackdrop.classList.toggle("open");
    });
    adminSidebarBackdrop.addEventListener("click", closeSidebar);
    adminSidebar.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", closeSidebar);
    });
  }
});
