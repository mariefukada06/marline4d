// === ui.js ===
// 🔮 Utility untuk loading, notifikasi, dan transisi halus antar halaman

document.addEventListener("DOMContentLoaded", () => {
  // Tambahkan elemen loading overlay & progress bar
  const overlay = document.createElement("div");
  overlay.id = "loadingOverlay";
  overlay.innerHTML = `
    <div class="spinner"></div>
    <p>Memuat halaman...</p>
  `;
  document.body.appendChild(overlay);

  const progress = document.createElement("div");
  progress.id = "pageProgress";
  document.body.appendChild(progress);

  // Tambahkan animasi transisi halaman (fade + slide)
  document.body.classList.add("page-enter");
  setTimeout(() => document.body.classList.add("page-enter-active"), 50);
});

// === 🔮 TOAST NOTIFICATION ===
function showToast(message, type = "info") {
  // Hapus toast lama kalau masih ada
  const existingToast = document.querySelector(".toast");
  if (existingToast) existingToast.remove();

  // Ikon sesuai tipe notifikasi
  const icons = {
    success: "✅",
    error: "❌",
    info: "ℹ️",
  };

  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span style="margin-right:8px">${icons[type] || "ℹ️"}</span>${message}`;
  document.body.appendChild(toast);

  // Efek muncul lembut
  setTimeout(() => toast.classList.add("show"), 80);

  // Hilang otomatis setelah 3 detik
  setTimeout(() => {
    toast.classList.remove("show");
    setTimeout(() => toast.remove(), 400);
  }, 3000);
}

// === 🔮 LOADING OVERLAY ===
function showLoading(duration = 650) {
  const overlay = document.getElementById("loadingOverlay");
  const progress = document.getElementById("pageProgress");
  if (!overlay || !progress) return;

  overlay.classList.add("active");
  progress.style.width = "25%";

  setTimeout(() => (progress.style.width = "80%"), duration * 0.6);

  setTimeout(() => {
    progress.style.width = "100%";
    overlay.classList.remove("active");
    setTimeout(() => (progress.style.width = "0%"), 300);
  }, duration);
}

// === 🔮 NAVIGASI DENGAN LOADING DAN SLIDE EFFECT ===
function navigateWithLoading(url) {
  const body = document.body;
  body.classList.add("page-exit");
  showLoading();

  setTimeout(() => {
    window.location.href = url;
  }, 650);
}
