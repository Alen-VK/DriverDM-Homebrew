const MAP_BANNER_URL = "/локации/семиградье";

function bindMapBanner() {
  document.querySelectorAll(".page-header").forEach((el) => {
    if (el.getAttribute("data-map-bound") === "1") return;
    el.setAttribute("data-map-bound", "1");
    el.addEventListener("click", (e) => {
      const rect = el.getBoundingClientRect();
      if (e.clientY <= rect.top + 158) {
        if (typeof window.spaNavigate === "function") {
          window.spaNavigate(new URL(MAP_BANNER_URL, window.location.origin));
        } else {
          window.location.href = MAP_BANNER_URL;
        }
      }
    });
  });
}

document.addEventListener("nav", bindMapBanner);
window.addEventListener("DOMContentLoaded", bindMapBanner);
