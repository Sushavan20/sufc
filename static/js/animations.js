(() => {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const $$ = (s) => document.querySelectorAll(s);
  const root = document.documentElement;

  // Split hero headlines at <br> so each line can rise on its own
  $$(".hero-feature h1, .shop-hero h1, .inner-page-hero h1").forEach((h1) => {
    const lines = [[]];
    [...h1.childNodes].forEach((n) => (n.nodeName === "BR" ? lines.push([]) : lines.at(-1).push(n)));
    h1.replaceChildren(...lines.map((nodes, i) => {
      const line = document.createElement("span");
      line.className = "line";
      line.style.setProperty("--i", i);
      line.append(...nodes);
      return line;
    }));
  });

  // Reveal on scroll, staggered among siblings
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.filter((e) => e.isIntersecting).forEach(({ target }, i) => {
        target.style.setProperty("--delay", `${i * 0.1}s`);
        target.classList.add("anim-in");
        observer.unobserve(target);
      });
    }, { threshold: 0.12 });

    $$(".match-item, .all-fixtures, .section-heading, .news-card, .club-band-mark, .club-band-copy, .shop-promo-copy, .shop-promo-art, .fixture-panel, .page-info-card, .page-empty-state, .shop-title-row, .shop-notice, .shop-toolbar, .product-card, .shop-promise-inner > *, .footer-main > *").forEach((el) => {
      el.classList.add("anim-wait");
      // Clean up afterwards so hover and float effects work
      const done = (e) => {
        if (e.target !== el || e.animationName !== "reveal") return;
        el.classList.remove("anim-wait", "anim-in");
        el.removeEventListener("animationend", done);
      };
      el.addEventListener("animationend", done);
      observer.observe(el);
    });
  }

  // Scroll progress and parallax
  const bar = document.createElement("div");
  bar.className = "scroll-progress";
  bar.setAttribute("aria-hidden", "true");
  document.body.append(bar);
  const band = document.querySelector(".club-band");
  const onScroll = () => {
    const max = root.scrollHeight - innerHeight;
    bar.style.transform = `scaleX(${max > 0 ? scrollY / max : 0})`;
    root.style.setProperty("--scroll", Math.min(scrollY, 700));
    if (band) {
      const p = 1 - band.getBoundingClientRect().top / innerHeight;
      band.style.setProperty("--band", Math.max(0, Math.min(p, 1.5)));
    }
  };
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Mouse effects (not on touch screens)
  if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    const track = (el, move, leave) => {
      el.addEventListener("pointermove", (e) => {
        const r = el.getBoundingClientRect();
        move((e.clientX - r.left) / r.width - 0.5, (e.clientY - r.top) / r.height - 0.5);
      });
      el.addEventListener("pointerleave", leave);
    };
    $$(".hero-feature").forEach((hero) => track(hero,
      (x, y) => { hero.style.setProperty("--mx", x); hero.style.setProperty("--my", y); },
      () => { hero.style.setProperty("--mx", 0); hero.style.setProperty("--my", 0); }));
    $$(".news-art, .product-card, .fixture-panel, .page-info-card").forEach((card) => track(card,
      (x, y) => { card.style.setProperty("--rx", `${-y * 7}deg`); card.style.setProperty("--ry", `${x * 7}deg`); },
      () => { card.style.setProperty("--rx", "0deg"); card.style.setProperty("--ry", "0deg"); }));
    $$(".button:not(:disabled)").forEach((btn) => track(btn,
      (x, y) => { btn.style.translate = `${x * 10}px ${y * 8}px`; },
      () => { btn.style.translate = ""; }));
  }

  // Shop: bag counter bump and filter transition
  const count = document.querySelector("#cart-count");
  if (count) {
    new MutationObserver(() => {
      count.classList.remove("bump");
      void count.offsetWidth;
      count.classList.add("bump");
    }).observe(count, { childList: true });
  }
  $$("[data-category-filter]").forEach((button) => button.addEventListener("click", () => {
    $$(".product-card:not([hidden])").forEach((card, i) => {
      card.classList.remove("anim-pop", "anim-wait", "anim-in");
      void card.offsetWidth;
      card.style.setProperty("--delay", `${i * 0.07}s`);
      card.classList.add("anim-pop");
      card.addEventListener("animationend", () => card.classList.remove("anim-pop"), { once: true });
    });
  }));
})();
