/*
Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
Student No(s)#: 231805069, 231805058, 231805077
General Comments: CSE305 Software Engineering - Admin Menu & Table CRUD JS (US-08 & US-09)
*/

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

function showAdminFeedback(msg, isError = false) {
  const el = document.getElementById("admin-feedback");
  el.innerHTML = `<div class="${isError ? "alert-error" : "alert-success"}" style="margin-bottom:12px;">${escapeHtml(msg)}</div>`;
}

async function fetchMenuItems() {
  const res = await fetch("/api/admin/menu");
  if (!res.ok) return;
  const data = await res.json();
  const tbody = document.getElementById("admin-menu-body");

  tbody.innerHTML = data.items
    .map(
      (item) => `
      <tr style="border-bottom:1px solid #e5e7eb;">
        <td style="padding:8px;">${item.id}</td>
        <td style="padding:8px;"><strong>${escapeHtml(item.name)}</strong></td>
        <td style="padding:8px;">${escapeHtml(item.category)}</td>
        <td style="padding:8px;">${Number(item.price).toFixed(2)} TL</td>
        <td style="padding:8px; text-align:right; white-space:nowrap;">
          <button class="btn btn-outline" style="padding:4px 10px; font-size:0.82rem;"
                  data-id="${item.id}"
                  data-name="${escapeHtml(item.name)}"
                  data-category="${escapeHtml(item.category)}"
                  data-price="${item.price}"
                  onclick="editMenuItemFromBtn(this)">Edit</button>
          <button class="btn btn-danger" style="padding:4px 10px; font-size:0.82rem; margin-left:4px;"
                  onclick="deleteMenuItem(${item.id})">Delete</button>
        </td>
      </tr>
    `
    )
    .join("");
}

function editMenuItemFromBtn(btn) {
  document.getElementById("menu-item-id").value = btn.dataset.id;
  document.getElementById("menu-name").value = btn.dataset.name;
  document.getElementById("menu-category").value = btn.dataset.category;
  document.getElementById("menu-price").value = btn.dataset.price;
  document.getElementById("menu-form-title").textContent = `Edit Menu Item #${btn.dataset.id}`;
  document.getElementById("menu-save-btn").textContent = "Update Item";
  document.getElementById("menu-cancel-btn").style.display = "inline-block";
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function resetMenuForm() {
  document.getElementById("menu-form").reset();
  document.getElementById("menu-item-id").value = "";
  document.getElementById("menu-form-title").textContent = "Add New Menu Item";
  document.getElementById("menu-save-btn").textContent = "Add Item";
  document.getElementById("menu-cancel-btn").style.display = "none";
}

async function deleteMenuItem(id) {
  if (!confirm(`Delete menu item #${id}?`)) return;
  const res = await fetch(`/api/admin/menu/${id}`, { method: "DELETE" });
  const data = await res.json();
  if (res.ok) {
    showAdminFeedback(data.message || "Menu item deleted.");
    fetchMenuItems();
  } else {
    showAdminFeedback(data.error || "Delete failed.", true);
  }
}

async function fetchTables() {
  const res = await fetch("/api/admin/tables");
  if (!res.ok) return;
  const data = await res.json();
  const grid = document.getElementById("admin-tables-grid");

  grid.innerHTML = data.tables
    .map(
      (t) => `
      <div class="card" style="margin-bottom:0; padding:12px; text-align:center;">
        <strong style="display:block; margin-bottom:8px;">Table #${t.table_number}</strong>
        <a class="btn btn-outline" style="padding:4px 8px; font-size:0.8rem; width:100%; margin-bottom:6px;"
           href="/menu/${t.table_number}" target="_blank">Open Menu</a>
        <button class="btn btn-danger" style="padding:4px 8px; font-size:0.8rem; width:100%;"
                onclick="deleteTable(${t.id}, ${t.table_number})">Delete</button>
      </div>
    `
    )
    .join("");
}

async function deleteTable(id, tableNumber) {
  if (!confirm(`Delete Table #${tableNumber}?`)) return;
  const res = await fetch(`/api/admin/tables/${id}`, { method: "DELETE" });
  const data = await res.json();
  if (res.ok) {
    showAdminFeedback(`Table #${tableNumber} deleted.`);
    fetchTables();
  } else {
    showAdminFeedback(data.error || "Could not delete table.", true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  fetchMenuItems();
  fetchTables();

  document.getElementById("menu-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("menu-item-id").value;
    const payload = {
      name: document.getElementById("menu-name").value.trim(),
      category: document.getElementById("menu-category").value.trim(),
      price: Number(document.getElementById("menu-price").value),
    };

    const url = id ? `/api/admin/menu/${id}` : "/api/admin/menu";
    const method = id ? "PUT" : "POST";
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (res.ok) {
      showAdminFeedback(data.message || "Saved.");
      resetMenuForm();
      fetchMenuItems();
    } else {
      showAdminFeedback(data.error || "Save failed.", true);
    }
  });

  document.getElementById("table-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const tableNumber = Number(document.getElementById("new-table-number").value);
    const res = await fetch("/api/admin/tables", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ table_number: tableNumber }),
    });
    const data = await res.json();
    if (res.ok) {
      showAdminFeedback(`Table #${tableNumber} created.`);
      document.getElementById("table-form").reset();
      fetchTables();
    } else {
      showAdminFeedback(data.error || "Could not create table.", true);
    }
  });
});
