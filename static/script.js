
const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

menuToggle.addEventListener("click", function () {
    navLinks.classList.toggle("active");

    const expanded = navLinks.classList.contains("active");
    menuToggle.setAttribute("aria-expanded", expanded);
});

document.querySelectorAll(".nav-links a").forEach(link => {
    link.addEventListener("click", function () {
        navLinks.classList.remove("active");
        menuToggle.setAttribute("aria-expanded", "false");
    });
});

document.getElementById("year").textContent =
    new Date().getFullYear();

// BOOKSWAP MOBILE SIDEBAR

document.addEventListener("DOMContentLoaded", function () {

    const toggle = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("sidebar");

    if (toggle && sidebar) {

        toggle.addEventListener("click", function () {
            sidebar.classList.toggle("sidebar-open");
        });

        document.addEventListener("click", function (event) {

            if (
                window.innerWidth <= 700 &&
                !sidebar.contains(event.target) &&
                !toggle.contains(event.target)
            ) {
                sidebar.classList.remove("sidebar-open");
            }

        });

    }

});
