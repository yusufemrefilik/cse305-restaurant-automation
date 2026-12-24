/*
Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
Student No(s)#: 231805069, 231805058, 231805077
General Comments: CSE305 Software Engineering - Customer QR Menu Cart, Split Lines & Live Status Polling JS
*/

let cart = [];
let nextLineId = 1;

const CATEGORY_NOTE_HINTS = {
  "Starters & Soups": "Optional note (e.g. extra lemon, no croutons)",
  "Salads & Mezes": "Optional note (e.g. no onion, less olive oil)",
  "Kebabs & Grills": "Optional note (e.g. well done, no onion/spicy)",
  "Main Courses & Oven": "Optional note (e.g. extra hot, less salt)",
  "Desserts": "Optional note (e.g. no hazelnuts, extra cinnamon)",
  "Drinks": "Optional note (e.g. no ice, cold)",
};

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

function filterCategoryFromBtn(btn) {
  filterCategory(btn.dataset.category, btn);
}

function filterCategory(category, btn) {
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
  btn.classList.add("active");

  document.querySelectorAll(".category-section").forEach((sec) => {
    if (category === "ALL" || sec.dataset.category === category) {
      sec.style.display = "block";
    } else {
      sec.style.display = "none";
    }
  });
}

function addToCartFromBtn(btn) {
  addToCart(
    Number(btn.dataset.id),
    btn.dataset.name,
    Number(btn.dataset.price),
    btn.dataset.category || ""
  );
}

function addToCart(id, name, price, category = "") {
  // Only merge into an existing row if it has the same item AND an empty note
  const existing = cart.find(
    (item) => item.menu_item_id === id && item.note.trim() === ""
  );
  if (existing) {
    existing.quantity += 1;
  } else {
    cart.push({
      lineId: nextLineId++,
      menu_item_id: id,
      name,
      price,
      category,
      quantity: 1,
      note: "",
    });
  }
  renderCart();
}

function changeQty(lineId, delta) {
  const idx = cart.findIndex((item) => item.lineId === lineId);
  if (idx === -1) return;
  cart[idx].quantity += delta;
  if (cart[idx].quantity <= 0) {
    cart.splice(idx, 1);
  }
  renderCart();
}

function splitLine(lineId) {
  const idx = cart.findIndex((item) => item.lineId === lineId);
  if (idx === -1 || cart[idx].quantity <= 1) return;
  const orig = cart[idx];
  orig.quantity -= 1;
  cart.splice(idx + 1, 0, {
    lineId: nextLineId++,
    menu_item_id: orig.menu_item_id,
    name: orig.name,
    price: orig.price,
    category: orig.category,
    quantity: 1,
    note: "",
  });
  renderCart();
}

function updateNote(lineId, value) {
  const item = cart.find((i) => i.lineId === lineId);
  if (item) {
    item.note = value;
  }
}

function renderCart() {
  const container = document.getElementById("cart-items");
  const totalEl = document.getElementById("cart-total");
  const submitBtn = document.getElementById("submit-order-btn");

  if (cart.length === 0) {
    container.innerHTML = '<p style="color:#6b7280;">Your cart is empty.</p>';
    totalEl.textContent = "0.00 TL";
    submitBtn.disabled = true;
    return;
  }

  let total = 0;
  container.innerHTML = cart
    .map((item) => {
      const sub = item.price * item.quantity;
      total += sub;
      const placeholder = CATEGORY_NOTE_HINTS[item.category] || "Optional note";
      const splitBtn =
        item.quantity > 1
          ? `<button type="button" class="qty-btn" style="width:auto; padding:0 8px; font-size:0.75rem;"
                     title="Split 1 item into a separate row for a different note"
                     onclick="splitLine(${item.lineId})">Split</button>`
          : "";
      return `
        <div class="cart-item">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <strong>${escapeHtml(item.name)}</strong>
            <span>${sub.toFixed(2)} TL</span>
          </div>
          <div class="cart-controls">
            <button type="button" class="qty-btn" onclick="changeQty(${item.lineId}, -1)">-</button>
            <span>${item.quantity}</span>
            <button type="button" class="qty-btn" onclick="changeQty(${item.lineId}, 1)">+</button>
            ${splitBtn}
            <input type="text" placeholder="${escapeHtml(placeholder)}"
                   value="${escapeHtml(item.note)}"
                   oninput="updateNote(${item.lineId}, this.value)">
          </div>
        </div>
      `;
    })
    .join("");

  totalEl.textContent = `${total.toFixed(2)} TL`;
  submitBtn.disabled = false;
}

function submitOrderFromBtn(btn) {
  submitOrder(Number(btn.dataset.table));
}

async function submitOrder(tableNumber) {
  const items = cart.map((i) => ({
    menu_item_id: i.menu_item_id,
    quantity: i.quantity,
    note: i.note.trim(),
  }));

  if (items.length === 0) return;
      const hasKopernikPizza = cart.some(
    (item) => item.name.trim().toLowerCase() === "kopernik pizza"
  );
  if (hasKopernikPizza) {
    window.open("https://www.youtube.com/shorts/jSdkGI1WY4g", "_blank", "noopener,noreferrer");
  }

  const feedback = document.getElementById("order-feedback");
  const submitBtn = document.getElementById("submit-order-btn");
  submitBtn.disabled = true;

  try {
    const res = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ table_number: tableNumber, items }),
    });
    const data = await res.json();

    if (!res.ok) {
      feedback.innerHTML = `<div class="alert-error">${escapeHtml(data.error || "Order failed.")}</div>`;
      submitBtn.disabled = false;
      return;
    }

    cart = [];
    renderCart();
    feedback.innerHTML = `
      <div class="alert-success">
        <strong>Order #${data.order_id} Confirmed!</strong><br>
        Table #${data.table_number} &bull; Status: <strong>${escapeHtml(data.status)}</strong><br>
        Your request has been sent directly to the kitchen.
      </div>
    `;
    fetchLiveTableOrders(tableNumber);
  } catch (err) {
    feedback.innerHTML = `<div class="alert-error">Network error while sending order.</div>`;
    submitBtn.disabled = false;
  }
}

async function fetchLiveTableOrders(tableNumber) {
  const container = document.getElementById("live-orders-container");
  if (!container) return;

  try {
    const res = await fetch(`/api/tables/${tableNumber}/orders`);
    if (!res.ok) return;
    const data = await res.json();
    const orders = data.orders || [];

    if (orders.length === 0) {
      container.innerHTML = '<p style="color:#6b7280;">No active orders for this table yet.</p>';
      return;
    }

    container.innerHTML = orders
      .map((o) => {
        const badgeStyle =
          o.status === "Ready"
            ? "background:#dcfce7; color:#166534;"
            : o.status === "Preparing"
            ? "background:#dbeafe; color:#1e40af;"
            : "background:#fef3c7; color:#92400e;";
        const itemsText = o.items
          .map(
            (it) =>
              `${it.quantity}x ${escapeHtml(it.name)}${it.note ? ` <em>(${escapeHtml(it.note)})</em>` : ""}`
          )
          .join(", ");
        return `
          <div style="border-bottom:1px solid #e5e7eb; padding:8px 0;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <strong>Order #${o.id}</strong>
              <span class="badge" style="${badgeStyle}">${escapeHtml(o.status)}</span>
            </div>
            <div style="font-size:0.84rem; color:#4b5563; margin-top:2px;">${itemsText}</div>
            <div style="font-size:0.78rem; color:#6b7280;">${escapeHtml(o.order_time)} &bull; ${Number(o.total).toFixed(2)} TL</div>
          </div>
        `;
      })
      .join("");
  } catch (err) {
    console.error("Failed to refresh live orders:", err);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const tableNumber = Number(document.body.dataset.tableNumber);
  if (tableNumber) {
    fetchLiveTableOrders(tableNumber);
    setInterval(() => fetchLiveTableOrders(tableNumber), 4000);
  }
});
