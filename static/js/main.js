const menuToggle = document.querySelector(".menu-toggle");
const navigation = document.querySelector(".navigation");

if (menuToggle && navigation) {
  menuToggle.addEventListener("click", () => {
    const isExpanded = menuToggle.getAttribute("aria-expanded") === "true";
    menuToggle.setAttribute("aria-expanded", String(!isExpanded));
    menuToggle.setAttribute(
      "aria-label",
      isExpanded
        ? menuToggle.dataset.openLabel
        : menuToggle.dataset.closeLabel,
    );
    navigation.classList.toggle("is-open", !isExpanded);
  });

  navigation.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      menuToggle.setAttribute("aria-expanded", "false");
      menuToggle.setAttribute("aria-label", menuToggle.dataset.openLabel);
      navigation.classList.remove("is-open");
    });
  });
}

const year = document.querySelector("#current-year");
if (year) {
  year.textContent = new Date().getFullYear();
}

const fixtureFilters = document.querySelector("[data-fixture-filters]");
if (fixtureFilters) {
  const fixtureCards = [...document.querySelectorAll("[data-fixture-card]")];
  const search = fixtureFilters.querySelector("[data-fixture-search]");
  const opponent = fixtureFilters.querySelector("[data-fixture-opponent]");
  const location = fixtureFilters.querySelector("[data-fixture-location]");
  const outcome = fixtureFilters.querySelector("[data-fixture-outcome]");
  const scorer = fixtureFilters.querySelector("[data-fixture-scorer]");
  const count = document.querySelector("[data-fixture-count]");

  const filterFixtures = () => {
    let visibleCount = 0;
    fixtureCards.forEach((card) => {
      const visible =
        card.dataset.search.includes(search.value.trim().toLowerCase()) &&
        (!opponent.value || card.dataset.opponent === opponent.value) &&
        (!location.value || card.dataset.location === location.value) &&
        (!outcome.value || card.dataset.outcome === outcome.value) &&
        (!scorer.value || card.dataset.scorers.includes(scorer.value));
      card.hidden = !visible;
      if (visible) {
        visibleCount += 1;
      }
    });
    count.textContent = `Showing ${visibleCount} of ${fixtureCards.length} fixtures`;
  };

  search.addEventListener("input", filterFixtures);
  [opponent, location, outcome, scorer].forEach((select) => {
    select.addEventListener("change", filterFixtures);
  });
  filterFixtures();
}

const playerFilters = document.querySelector("[data-player-filters]");
if (playerFilters) {
  const playerCards = [...document.querySelectorAll("[data-player-card]")];
  const search = playerFilters.querySelector("[data-player-search]");
  const count = document.querySelector("[data-player-count]");
  const positionButtons = [
    ...playerFilters.querySelectorAll("[data-position-filter]"),
  ];
  let selectedPosition = "";

  const filterPlayers = () => {
    let visibleCount = 0;
    playerCards.forEach((card) => {
      const visible =
        (!selectedPosition || card.dataset.position === selectedPosition) &&
        card.dataset.search.includes(search.value.trim().toLowerCase());
      card.hidden = !visible;
      if (visible) {
        visibleCount += 1;
      }
    });
    count.textContent = `Showing ${visibleCount} of ${playerCards.length} players`;
  };

  positionButtons.forEach((button) => {
    button.addEventListener("click", () => {
      selectedPosition = button.dataset.positionFilter;
      positionButtons.forEach((filter) => {
        const selected = filter === button;
        filter.classList.toggle("is-selected", selected);
        filter.setAttribute("aria-pressed", String(selected));
      });
      filterPlayers();
    });
  });
  search.addEventListener("input", filterPlayers);
  filterPlayers();
}

const productCards = document.querySelectorAll(".product-card");
const cartToggle = document.querySelector("#cart-toggle");
const cartDialog = document.querySelector("#cart-dialog");
const shopSection = document.querySelector("#shop-products");

if (productCards.length && cartToggle && cartDialog && shopSection) {
  const cart = new Map();
  const cartCount = document.querySelector("#cart-count");
  const cartItems = document.querySelector("#cart-items");
  const cartEmpty = document.querySelector("#cart-empty");
  const cartTotal = document.querySelector("#cart-total");
  const shopStatus = document.querySelector("#shop-status");
  const formatPrice = (amount) =>
    new Intl.NumberFormat(shopSection.dataset.locale, {
      style: "currency",
      currency: shopSection.dataset.currency,
      maximumFractionDigits: 0,
    }).format(amount);

  const renderCart = () => {
    let quantity = 0;
    let total = 0;
    cartItems.replaceChildren();

    cart.forEach((item, key) => {
      quantity += item.quantity;
      total += item.price * item.quantity;

      const row = document.createElement("li");
      row.className = "cart-item";
      const details = document.createElement("div");
      const name = document.createElement("h3");
      name.textContent = item.name;
      const size = document.createElement("p");
      size.textContent = item.size
        ? `${shopSection.dataset.sizePrefix}: ${item.size}`
        : shopSection.dataset.oneSizeLabel;
      details.append(name, size);

      const controls = document.createElement("div");
      controls.className = "cart-item-controls";
      const removeButton = document.createElement("button");
      removeButton.type = "button";
      removeButton.dataset.cartAction = "remove";
      removeButton.dataset.cartKey = key;
      removeButton.setAttribute(
        "aria-label",
        `${shopSection.dataset.removeLabel} ${item.name}`,
      );
      removeButton.textContent = "−";
      const count = document.createElement("span");
      count.textContent = String(item.quantity);
      const addButton = document.createElement("button");
      addButton.type = "button";
      addButton.dataset.cartAction = "add";
      addButton.dataset.cartKey = key;
      addButton.setAttribute(
        "aria-label",
        `${shopSection.dataset.addLabel} ${item.name}`,
      );
      addButton.textContent = "+";
      controls.append(removeButton, count, addButton);
      row.append(details, controls);
      cartItems.append(row);
    });

    cartCount.textContent = String(quantity);
    cartTotal.textContent = formatPrice(total);
    cartEmpty.hidden = cart.size > 0;
    cartItems.hidden = cart.size === 0;
  };

  productCards.forEach((card) => {
    const addButton = card.querySelector("[data-add-to-cart]");
    addButton.addEventListener("click", () => {
      const sizeSelect = card.querySelector(".size-select");
      const size = sizeSelect ? sizeSelect.value : "";
      if (sizeSelect && !size) {
        shopStatus.textContent = shopSection.dataset.sizeRequiredMessage;
        sizeSelect.focus();
        return;
      }

      const id = card.dataset.productId;
      const key = `${id}:${size}`;
      const item = cart.get(key) || {
        name: card.dataset.productName,
        price: Number(card.dataset.productPrice),
        size,
        quantity: 0,
      };
      item.quantity += 1;
      cart.set(key, item);
      shopStatus.textContent = `${item.name} ${shopSection.dataset.addedMessage}`;
      renderCart();
    });
  });

  document.querySelectorAll("[data-category-filter]").forEach((button) => {
    button.addEventListener("click", () => {
      const category = button.dataset.categoryFilter;
      document.querySelectorAll("[data-category-filter]").forEach((filter) => {
        const selected = filter === button;
        filter.classList.toggle("is-selected", selected);
        filter.setAttribute("aria-pressed", String(selected));
      });

      productCards.forEach((card) => {
        card.hidden =
          category !== "all" && card.dataset.productCategory !== category;
      });
    });
  });

  cartToggle.addEventListener("click", () => cartDialog.showModal());
  cartDialog.querySelector("[data-close-cart]").addEventListener("click", () => {
    cartDialog.close();
  });
  cartDialog.addEventListener("click", (event) => {
    if (event.target === cartDialog) {
      cartDialog.close();
    }
  });
  cartItems.addEventListener("click", (event) => {
    const button = event.target.closest("[data-cart-action]");
    if (!button) {
      return;
    }

    const item = cart.get(button.dataset.cartKey);
    if (!item) {
      return;
    }
    if (button.dataset.cartAction === "add") {
      item.quantity += 1;
    } else {
      item.quantity -= 1;
      if (item.quantity <= 0) {
        cart.delete(button.dataset.cartKey);
      }
    }
    renderCart();
  });
}
