// === app.js ===
// ✅ Versi lengkap: login user/admin, deposit, withdraw, auto redirect & session aman
// 🔮 Semua alert diganti showToast() dengan ikon, efek loading halus

document.addEventListener("DOMContentLoaded", () => {
  const API_BASE = "http://127.0.0.1:8080";

  // -------------------------
  // LOGIN HANDLER
  // -------------------------
  const loginForm = document.getElementById("demoLoginForm");
  if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const username = loginForm.username.value.trim();
      const password = loginForm.password.value.trim();

      if (!username || !password) return showToast("Isi semua data dulu ya 🔒", "error");

      try {
        showLoading(700);
        const res = await fetch(`${API_BASE}/api/login`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password }),
        });

        const data = await res.json();
        if (!data.success) return showToast(data.msg || "Login gagal!", "error");

        // Bersihkan cache lama
        localStorage.clear();
        sessionStorage.clear();

        // Simpan sesi
        localStorage.setItem("username", data.username);
        localStorage.setItem("role", data.role);

        // Redirect sesuai role
        if (data.role === "admin") {
          showToast("Login admin berhasil 👑", "success");
          navigateWithLoading("admin.html");
        } else {
          showToast("Login berhasil bos 🔥", "success");
          navigateWithLoading("home.html");
        }
      } catch (err) {
        console.error(err);
        showToast("Server tidak merespons 😭", "error");
      }
    });
  }

  // -------------------------
  // REGISTER HANDLER
  // -------------------------
  const registerForm = document.getElementById("demoRegisterForm");
  if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const username = registerForm.username.value.trim();
      const password = registerForm.password.value.trim();

      if (!username || !password) return showToast("Isi semua data!", "error");

      try {
        showLoading(700);
        const res = await fetch(`${API_BASE}/api/register`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password }),
        });

        const data = await res.json();
        if (!data.success) return showToast(data.msg || "Gagal daftar!", "error");

        showToast("✅ " + data.msg + " Silakan login sekarang.", "success");
        navigateWithLoading("login.html");
      } catch {
        showToast("Server tidak merespons.", "error");
      }
    });
  }

  // -------------------------
  // DEPOSIT HANDLER (User)
  // -------------------------
  const depositForm = document.getElementById("depositForm");
  if (depositForm) {
    depositForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const nominal = parseInt(depositForm.nominal.value.trim());
      const username = localStorage.getItem("username");

      if (!nominal || nominal <= 0) return showToast("Nominal tidak valid!", "error");

      try {
        showLoading(700);
        const res = await fetch(`${API_BASE}/api/deposit`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, nominal }),
        });

        const data = await res.json();
        if (!data.success) return showToast(data.msg || "Gagal deposit!", "error");

        showToast("✅ Deposit berhasil diajukan, tunggu ACC admin!", "success");
        depositForm.reset();
      } catch (err) {
        showToast("Gagal mengajukan deposit!", "error");
      }
    });
  }

  // -------------------------
  // WITHDRAW HANDLER (User)
  // -------------------------
  const withdrawForm = document.getElementById("withdrawForm");
  if (withdrawForm) {
    withdrawForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const nominal = parseInt(withdrawForm.nominal.value.trim());
      const username = localStorage.getItem("username");

      if (!nominal || nominal <= 0) return showToast("Nominal tidak valid!", "error");

      try {
        showLoading(700);
        const res = await fetch(`${API_BASE}/api/withdraw`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, nominal }),
        });

        const data = await res.json();
        if (!data.success) return showToast(data.msg || "Gagal withdraw!", "error");

        showToast("✅ Withdraw berhasil diajukan, tunggu konfirmasi admin!", "success");
        withdrawForm.reset();
      } catch (err) {
        showToast("Gagal mengajukan withdraw!", "error");
      }
    });
  }

  // -------------------------
  // LOGOUT BUTTON (global)
  // -------------------------
  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      showLoading(500);
      localStorage.clear();
      sessionStorage.clear();
      showToast("Berhasil logout 👋", "info");
      setTimeout(() => navigateWithLoading("login.html"), 600);
    });
  }

  console.log("✅ app.js aktif — login, register, deposit, withdraw sinkron user/admin");
});
