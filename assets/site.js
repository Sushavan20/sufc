(() => {
  const jerseyLightbox = document.querySelector("[data-jersey-lightbox]");

  if (jerseyLightbox) {
    const lightboxImage = jerseyLightbox.querySelector("[data-jersey-lightbox-image]");

    document.addEventListener("click", (event) => {
      const preview = event.target.closest("[data-jersey-preview]");
      if (preview) {
        lightboxImage.src = preview.dataset.image;
        lightboxImage.alt = preview.dataset.alt;
        jerseyLightbox.showModal();
      } else if (
        event.target === jerseyLightbox
        || event.target.closest("[data-jersey-close]")
      ) {
        jerseyLightbox.close();
      }
    });
  }

  const revealItems = document.querySelectorAll("[data-reveal]");

  if (!revealItems.length) return;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reducedMotion || !("IntersectionObserver" in window)) {
    revealItems.forEach((item) => item.classList.add("is-visible"));
    return;
  }

  document.documentElement.classList.add("motion-ready");

  const observer = new IntersectionObserver((entries, currentObserver) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("is-visible");
      currentObserver.unobserve(entry.target);
    });
  }, {
    rootMargin: "0px 0px -48px 0px",
    threshold: 0.12
  });

  revealItems.forEach((item) => observer.observe(item));
})();
