// === register.js ===
// Fitur daftar akun baru

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("registerForm");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const username = form.username.value.trim();
    const password = form.password.value.trim();
    const confirm = form.confirm.value.trim();

    if (!username || !password) {
      alert("Isi semua kolom dulu, bos zhinn!");
      return;
    }
    if (password !== confirm) {
      alert("Kata sandi tidak sama, bos zhinn!");
      return;
    }

    try {
      const res = await fetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });

      const data = await res.json();
      if (data.success) {
        alert("Akun berhasil dibuat! Silakan login bos zhinn 🔥");
        window.location.href = "login.html";
      } else {
        alert(data.msg || "Gagal mendaftar!");
      }
    } catch (err) {
      console.error(err);
      alert("Gagal terhubung ke server. Pastikan server Flask sedang aktif!");
    }
  });
});
