function initListingFilters() {
  const searchInput = document.querySelector("#listing-search");
  const categorySelect = document.querySelector("#listing-category");
  const sortSelect = document.querySelector("#listing-sort");
  const cards = Array.from(document.querySelectorAll("[data-listing-card]"));
  const list = document.querySelector("#listing-grid");
  const emptyState = document.querySelector("#listing-empty");

  if (!searchInput || !categorySelect || !sortSelect || cards.length === 0 || !list) {
    return;
  }

  function parseNumber(value) {
    const n = Number(value);
    return Number.isFinite(n) ? n : 0;
  }

  function apply() {
    const term = searchInput.value.trim().toLowerCase();
    const category = categorySelect.value;
    const sort = sortSelect.value;

    const visible = cards.filter((card) => {
      const title = (card.dataset.title || "").toLowerCase();
      const categorySlug = card.dataset.category || "";
      const searchable = (card.dataset.search || "").toLowerCase();
      const matchesTerm = term.length === 0 || title.includes(term) || searchable.includes(term);
      const matchesCategory = category === "all" || categorySlug === category;
      const show = matchesTerm && matchesCategory;
      card.hidden = !show;
      return show;
    });

    visible.sort((a, b) => {
      const dateA = Date.parse(a.dataset.date || "") || 0;
      const dateB = Date.parse(b.dataset.date || "") || 0;
      const priceA = parseNumber(a.dataset.price);
      const priceB = parseNumber(b.dataset.price);
      const hoursA = parseNumber(a.dataset.hours);
      const hoursB = parseNumber(b.dataset.hours);

      if (sort === "newest") {
        return dateB - dateA;
      }
      if (sort === "price-asc") {
        return priceA - priceB;
      }
      if (sort === "price-desc") {
        return priceB - priceA;
      }
      if (sort === "hours-asc") {
        return hoursA - hoursB;
      }
      if (sort === "hours-desc") {
        return hoursB - hoursA;
      }
      return 0;
    });

    for (const card of visible) {
      list.appendChild(card);
    }

    if (emptyState) {
      emptyState.hidden = visible.length !== 0;
    }
  }

  searchInput.addEventListener("input", apply);
  categorySelect.addEventListener("change", apply);
  sortSelect.addEventListener("change", apply);
  apply();
}

function initGalleries() {
  const galleries = document.querySelectorAll("[data-gallery]");
  for (const gallery of galleries) {
    const main = gallery.querySelector("[data-gallery-main]");
    const thumbs = Array.from(gallery.querySelectorAll("[data-gallery-thumb]"));
    const prev = gallery.querySelector("[data-gallery-prev]");
    const next = gallery.querySelector("[data-gallery-next]");
    if (!main || thumbs.length === 0) {
      continue;
    }

    let current = Math.max(
      0,
      thumbs.findIndex((thumb) => thumb.classList.contains("active")),
    );

    const setImage = (index) => {
      const clamped = (index + thumbs.length) % thumbs.length;
      const selected = thumbs[clamped];
      if (!selected) {
        return;
      }
      current = clamped;
      const src = selected.dataset.src;
      const alt = selected.dataset.alt;
      if (src) {
        main.src = src;
      }
      if (alt) {
        main.alt = alt;
      }
      for (const thumb of thumbs) {
        thumb.classList.toggle("active", thumb === selected);
      }
    };

    for (const thumb of thumbs) {
      thumb.addEventListener("click", () => {
        const index = Number(thumb.dataset.index || "0");
        setImage(index);
      });
    }

    if (prev) {
      prev.addEventListener("click", () => setImage(current - 1));
    }
    if (next) {
      next.addEventListener("click", () => setImage(current + 1));
    }

    setImage(current);
  }
}

function initMailtoForms() {
  const forms = document.querySelectorAll(".js-mailto-form");
  for (const form of forms) {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const email = form.dataset.mailto;
      if (!email) {
        return;
      }

      const data = new FormData(form);
      const pairs = [];
      for (const [key, value] of data.entries()) {
        if (!value || String(value).trim().length === 0) {
          continue;
        }
        const label = key.replace(/_/g, " ").replace(/\b\w/g, (char) => char.toUpperCase());
        pairs.push(`${label}: ${String(value).trim()}`);
      }

      const prefix = form.dataset.subjectPrefix || "Website Enquiry";
      const subjectSuffix = data.get("listing") || data.get("subject") || "";
      const subject = subjectSuffix ? `${prefix} - ${subjectSuffix}` : prefix;
      const body = pairs.join("\n");

      const href = `mailto:${encodeURIComponent(email)}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      window.location.href = href;
    });
  }
}

document.addEventListener("DOMContentLoaded", () => {
  initListingFilters();
  initGalleries();
  initMailtoForms();
});
