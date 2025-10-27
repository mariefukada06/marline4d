// === admin.js ===
document.addEventListener("DOMContentLoaded", () => {
  const API_BASE = "http://127.0.0.1:8080";

  // --- Cek apakah user punya hak admin ---
  const currentUser = localStorage.getItem("demo_user");
  const currentRole = localStorage.getItem("user_role");
  if (!currentUser || currentRole !== "admin") {
    alert("Akses ditolak. Anda bukan admin!");
    window.location.href = "login.html";
    return;
  }

  // --- Logout ---
  document.getElementById("logoutBtn").onclick = () => {
    localStorage.clear();
    window.location.href = "login.html";
  };

  // --- Ambil daftar user ---
  async function loadUsers() {
    const res = await fetch(`${API_BASE}/admin/users`);
    const data = await res.json();
    const tbody = document.querySelector("#userTable tbody");
    tbody.innerHTML = "";
    data.forEach((u) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${u.username}</td>
        <td>${u.role}</td>
        <td>${u.username !== "admin" ? `<button class="delBtn" data-user="${u.username}">Hapus</button>` : "-"}</td>`;
      tbody.appendChild(tr);
    });

    document.querySelectorAll(".delBtn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!confirm("Hapus user ini?")) return;
        const res = await fetch(`${API_BASE}/admin/delete_user`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username: btn.dataset.user }),
        });
        const json = await res.json();
        alert(json.msg);
        loadUsers();
      });
    });
  }

  // --- Tambah admin baru ---
  document.getElementById("addAdminBtn").onclick = async () => {
    const user = document.getElementById("newAdminUser").value.trim();
    const pass = document.getElementById("newAdminPass").value.trim();
    if (!user || !pass) {
      alert("Isi username dan password!");
      return;
    }

    const res = await fetch(`${API_BASE}/admin/add`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: user, password: pass }),
    });
    const json = await res.json();
    document.getElementById("addAdminMsg").textContent = json.msg;
    loadUsers();
  };

  // --- Daftar deposit ---
  async function loadDeposits() {
    const res = await fetch(`${API_BASE}/deposit/list`);
    const data = await res.json();
    const tbody = document.querySelector("#depositTable tbody");
    tbody.innerHTML = "";

    data.forEach((d) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${d.username}</td>
        <td>Rp ${d.nominal.toLocaleString("id-ID")}</td>
        <td>${d.status}</td>
        <td>${d.status === "pending" ? `<button class="confirmBtn" data-user="${d.username}" data-nominal="${d.nominal}">Konfirmasi</button>` : "-"}</td>`;
      tbody.appendChild(tr);
    });

    document.querySelectorAll(".confirmBtn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const res = await fetch(`${API_BASE}/deposit/confirm`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            username: btn.dataset.user,
            nominal: btn.dataset.nominal,
          }),
        });
        const json = await res.json();
        alert(json.msg);
        loadDeposits();
      });
    });
  }

  // --- Jalankan load ---
  loadUsers();
  loadDeposits();
});
