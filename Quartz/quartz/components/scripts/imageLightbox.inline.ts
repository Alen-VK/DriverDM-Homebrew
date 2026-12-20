function ensureLightbox() {
  let overlay = document.getElementById("dnd-lightbox") as HTMLDivElement | null;
  if (!overlay) {
    overlay = document.createElement("div");
    overlay.id = "dnd-lightbox";
    overlay.innerHTML = `
      <button type="button" class="dnd-lightbox-close" aria-label="Закрыть">✕</button>
      <img class="dnd-lightbox-img" alt="" />
      <div class="dnd-lightbox-caption"></div>
    `;
    overlay.addEventListener("click", (e) => {
      if (e.target === overlay || (e.target as HTMLElement).classList.contains("dnd-lightbox-close")) {
        overlay!.classList.remove("is-open");
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") overlay?.classList.remove("is-open");
    });
    document.body.appendChild(overlay);
  }

  document.querySelectorAll("article img").forEach((img) => {
    const el = img as HTMLImageElement;
    if (el.dataset.lightboxBound === "1") return;
    el.dataset.lightboxBound = "1";
    el.style.cursor = "zoom-in";
    el.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      const big = overlay!.querySelector(".dnd-lightbox-img") as HTMLImageElement;
      const cap = overlay!.querySelector(".dnd-lightbox-caption") as HTMLDivElement;
      big.src = el.currentSrc || el.src;
      big.alt = el.alt || "";
      cap.textContent = el.alt || "";
      overlay!.classList.add("is-open");
    });
  });
}

document.addEventListener("nav", ensureLightbox);
window.addEventListener("DOMContentLoaded", ensureLightbox);
