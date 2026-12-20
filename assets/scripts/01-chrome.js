/* LessonFork Chrome: accessible language menu, mobile drawer, active nav highlight */
(function () {
  const langToggle = document.querySelector("[data-lang-toggle]");
  const langMenu = document.querySelector("[data-lang-menu]");
  if (langToggle && langMenu) {
    const closeMenu = () => {
      langMenu.hidden = true;
      langToggle.setAttribute("aria-expanded", "false");
    };
    langToggle.addEventListener("click", (event) => {
      event.stopPropagation();
      const willOpen = langMenu.hidden;
      langMenu.hidden = !willOpen;
      langToggle.setAttribute("aria-expanded", String(willOpen));
    });
    document.addEventListener("click", (event) => {
      if (!langMenu.hidden && !langMenu.contains(event.target) && event.target !== langToggle) {
        closeMenu();
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !langMenu.hidden) {
        closeMenu();
        langToggle.focus();
      }
    });
  }

  const menuToggle = document.querySelector("[data-menu-toggle]");
  const drawer = document.querySelector("[data-mobile-drawer]");
  if (menuToggle && drawer) {
    const closeDrawer = () => {
      drawer.hidden = true;
      menuToggle.setAttribute("aria-expanded", "false");
    };
    menuToggle.addEventListener("click", () => {
      const willOpen = drawer.hidden;
      drawer.hidden = !willOpen;
      menuToggle.setAttribute("aria-expanded", String(willOpen));
    });
    drawer.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", closeDrawer);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !drawer.hidden) {
        closeDrawer();
        menuToggle.focus();
      }
    });
  }

  // Scroll-spy for top navigation section links
  const navLinks = Array.from(document.querySelectorAll("[data-nav-section]"));
  if (navLinks.length && "IntersectionObserver" in window) {
    const sections = navLinks
      .map((link) => ({ link, el: document.getElementById(link.getAttribute("data-nav-section")) }))
      .filter((item) => item.el);
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          navLinks.forEach((l) => l.classList.remove("is-active"));
          const match = sections.find((s) => s.el === entry.target);
          if (match) match.link.classList.add("is-active");
        });
      },
      { rootMargin: "-35% 0px -55% 0px", threshold: 0.05 }
    );
    sections.forEach((s) => observer.observe(s.el));
  }

  // Smooth jump pill opens target FAQ item
  document.querySelectorAll("[data-faq-jump]").forEach((anchor) => {
    anchor.addEventListener("click", () => {
      const id = anchor.getAttribute("data-faq-jump");
      const target = document.getElementById(id);
      if (target && target.tagName === "DETAILS") {
        target.open = true;
      }
    });
  });
})();
