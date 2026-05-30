/**
 * StreamHub 影视风格前端
 */
const VideoBlog = (function () {
  let infiniteObserver = null;
  let lazyObserver = null;
  let loadingMore = false;
  let heroSwiper = null;

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function highlightKeyword(text, keyword) {
    if (!keyword || !text) return escapeHtml(text);
    const escaped = escapeHtml(text);
    const pattern = new RegExp(`(${keyword.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "gi");
    return escaped.replace(pattern, '<mark class="highlight">$1</mark>');
  }

  function buildVideoCardHTML(video, keyword) {
    const title = keyword ? highlightKeyword(video.title, keyword) : escapeHtml(video.title);
    const coverBlock = video.cover_url
      ? `<img data-src="${escapeHtml(video.cover_url)}" alt="${escapeHtml(video.title)}" class="lazy-image nf-card-img">
         <div class="lazy-placeholder skeleton-shimmer absolute inset-0"></div>`
      : `<div class="nf-card-placeholder"></div>`;

    return `
      <article class="nf-card group animate-fade-in">
        <a href="/video/${video.id}" class="nf-card-link">
          <div class="nf-card-media">
            ${coverBlock}
            <div class="nf-card-overlay">
              <span class="nf-play-btn">
                <svg class="w-8 h-8" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>
              </span>
            </div>
          </div>
          <div class="nf-card-info">
            <h3 class="nf-card-title">${title}</h3>
            <div class="nf-card-meta">
              <span class="nf-tag">${escapeHtml(video.category)}</span>
              <span class="nf-views">${video.views} 次观看</span>
            </div>
          </div>
        </a>
      </article>`;
  }

  function initLazyLoad(root) {
    const scope = root || document;
    const images = scope.querySelectorAll("img.lazy-image:not(.loaded)");

    if (!lazyObserver) {
      lazyObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            const img = entry.target;
            const src = img.getAttribute("data-src");
            if (!src) return;
            img.src = src;
            img.onload = () => {
              img.classList.add("loaded");
              img.style.opacity = "1";
              const placeholder = img.parentElement.querySelector(".lazy-placeholder");
              if (placeholder) placeholder.style.opacity = "0";
            };
            lazyObserver.unobserve(img);
          });
        },
        { rootMargin: "120px" }
      );
    }
    images.forEach((img) => lazyObserver.observe(img));
  }

  function initPageLoader() {
    const skeleton = document.getElementById("skeleton-grid");
    const grid = document.getElementById("video-grid");
    const empty = document.getElementById("empty-state");

    setTimeout(() => {
      if (skeleton) skeleton.classList.add("hidden");
      if (grid) {
        grid.classList.remove("hidden");
        initLazyLoad(grid);
      }
      if (empty && grid && grid.children.length === 0) {
        empty.classList.remove("hidden");
      }
    }, 500);
  }

  function showLoadingMore(show) {
    const el = document.getElementById("loading-more");
    if (el) el.classList.toggle("hidden", !show);
  }

  async function loadNextPage(grid) {
    if (loadingMore || !grid) return;
    if (grid.dataset.hasNext !== "true") return;

    const currentPage = parseInt(grid.dataset.page, 10) || 1;
    const nextPage = currentPage + 1;
    const apiUrl = grid.dataset.apiUrl;
    const keyword = grid.dataset.keyword || "";

    loadingMore = true;
    showLoadingMore(true);

    try {
      let url = `${apiUrl}?page=${nextPage}`;
      if (keyword) url += `&q=${encodeURIComponent(keyword)}`;

      const res = await fetch(url);
      const data = await res.json();

      data.videos.forEach((video) => {
        grid.insertAdjacentHTML("beforeend", buildVideoCardHTML(video, keyword));
      });

      grid.dataset.page = String(nextPage);
      grid.dataset.hasNext = data.pagination.has_next ? "true" : "false";
      initLazyLoad(grid);
    } catch (err) {
      console.error("Load more failed:", err);
    } finally {
      loadingMore = false;
      showLoadingMore(false);
    }
  }

  function bindInfiniteScroll(grid) {
    const sentinel = document.getElementById("scroll-sentinel");
    if (!grid || !sentinel) return;

    if (infiniteObserver) infiniteObserver.disconnect();

    infiniteObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) loadNextPage(grid);
        });
      },
      { rootMargin: "240px" }
    );
    infiniteObserver.observe(sentinel);
  }

  function initInfiniteScroll() {
    const grid = document.querySelector("[data-infinite-scroll]");
    bindInfiniteScroll(grid);
  }

  function setInfiniteScrollGrid(grid) {
    bindInfiniteScroll(grid);
  }

  function initHeroSwiper() {
    const el = document.querySelector(".hero-swiper");
    if (!el || typeof Swiper === "undefined") return;

    if (heroSwiper) heroSwiper.destroy(true, true);

    heroSwiper = new Swiper(".hero-swiper", {
      loop: true,
      autoplay: { delay: 5000, disableOnInteraction: false },
      pagination: { el: ".hero-pagination", clickable: true },
      navigation: {
        nextEl: ".hero-nav-next",
        prevEl: ".hero-nav-prev",
      },
      effect: "fade",
      fadeEffect: { crossFade: true },
    });
  }

  function initBackToTop() {
    const btn = document.getElementById("back-to-top");
    if (!btn) return;

    window.addEventListener("scroll", () => {
      btn.classList.toggle("visible", window.scrollY > window.innerHeight);
    });

    btn.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  function initPlyr() {
    const player = document.getElementById("plyr-player");
    if (!player || typeof Plyr === "undefined") return;

    new Plyr(player, {
      controls: [
        "play-large", "play", "progress", "current-time", "mute",
        "volume", "settings", "pip", "fullscreen",
      ],
      speed: { selected: 1, options: [0.5, 0.75, 1, 1.25, 1.5, 2] },
    });
  }

  async function incrementView(videoId) {
    try {
      const res = await fetch(`/api/video/${videoId}/view`, { method: "POST" });
      if (!res.ok) return;
      const data = await res.json();
      const el = document.getElementById("view-count");
      if (el) el.textContent = data.views;
    } catch (err) {
      console.error("View update failed:", err);
    }
  }

  async function trackAdClick(adId, event) {
    try {
      await fetch(`/api/ads/${adId}/click`, { method: "POST" });
    } catch (err) {
      console.error("Ad click track failed:", err);
    }
  }

  function initAlerts() {
    document.querySelectorAll("[data-auto-dismiss]").forEach((alert) => {
      setTimeout(() => alert.remove(), 5000);
    });
  }

  return {
    buildVideoCardHTML,
    initLazyLoad,
    initPageLoader,
    initInfiniteScroll,
    setInfiniteScrollGrid,
    initHeroSwiper,
    initBackToTop,
    initPlyr,
    incrementView,
    trackAdClick,
    initAlerts,
  };
})();

function appShell() {
  return {
    darkMode: document.documentElement.classList.contains("dark"),
    mobileOpen: false,
    init() {
      VideoBlog.initBackToTop();
      VideoBlog.initAlerts();
      VideoBlog.initLazyLoad();
    },
    toggleDark() {
      this.darkMode = !this.darkMode;
      document.documentElement.classList.toggle("dark", this.darkMode);
      document.documentElement.classList.toggle("light", !this.darkMode);
      localStorage.setItem("theme", this.darkMode ? "dark" : "light");
    },
  };
}

function liveSearch() {
  return {
    query: "",
    total: 0,
    loading: false,

    init(initialKeyword, initialTotal) {
      this.query = initialKeyword || "";
      this.total = initialTotal || 0;
      if (this.query) {
        const container = document.getElementById("search-results");
        if (container && container.dataset.infiniteScroll !== undefined) {
          VideoBlog.initLazyLoad(container);
          VideoBlog.setInfiniteScrollGrid(container);
        }
      }
    },

    async search() {
      if (!this.query.trim()) {
        this.total = 0;
        const container = document.getElementById("search-results");
        if (container) container.innerHTML = "";
        return;
      }

      this.loading = true;
      try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(this.query)}&page=1`);
        const data = await res.json();
        this.total = data.pagination.total;

        const container = document.getElementById("search-results");
        container.innerHTML = data.videos
          .map((v) => VideoBlog.buildVideoCardHTML(v, this.query))
          .join("");

        container.dataset.infiniteScroll = "";
        container.dataset.apiUrl = "/api/search";
        container.dataset.page = "1";
        container.dataset.hasNext = data.pagination.has_next ? "true" : "false";
        container.dataset.keyword = this.query;

        VideoBlog.initLazyLoad(container);
        VideoBlog.setInfiniteScrollGrid(container);
      } catch (err) {
        console.error("Search failed:", err);
      } finally {
        this.loading = false;
      }
    },
  };
}

document.addEventListener("DOMContentLoaded", () => {
  if (!document.documentElement.classList.contains("dark")) {
    document.documentElement.classList.add("light");
  }
});
