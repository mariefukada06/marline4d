document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("demoLoginForm");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const username = form.username.value.trim();
    const password = form.password.value.trim();

    if (!username || !password) {
      alert("Isi dulu bos 😎");
      return;
    }

    try {
      const res = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });

      const data = await res.json();
      console.log("LOGIN RESP:", data);

      if (data.success) {
        // bersihkan sisa login
        localStorage.clear();
        sessionStorage.clear();

        // simpan key yang dipakai di semua halaman
        localStorage.setItem("username", data.username);
        localStorage.setItem("role", data.role);

        if (data.role === "admin") {
          alert("Login admin berhasil 👑");
          window.location.href = "admin.html";
        } else {
          alert("Login berhasil 🔥");
          window.location.href = "home.html";
        }
      } else {
        alert(data.msg || "Login gagal!");
      }
    } catch (err) {
      console.error(err);
      alert("Server tidak merespons 😭");
    }
  });
});
