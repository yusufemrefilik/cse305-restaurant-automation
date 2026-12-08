/*
Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
Student No(s)#: 231805069, 231805058, 231805077
General Comments: CSE305 Software Engineering - Customer QR Menu Cart & Order Submission JS
*/

const cart = {};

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
  addToCart(Number(btn.dataset.id), btn.dataset.name, Number(btn.dataset.price));
}

function addToCart(id, name, price) {
  if (!cart[id]) {
    cart[id] = { menu_item_id: id, name, price, quantity: 0, note: "" };
  }
  cart[id].quantity += 1;
  renderCart();
}

function changeQty(id, delta) {
  if (!cart[id]) return;
  cart[id].quantity += delta;
  if (cart[id].quantity <= 0) {
    delete cart[id];
  }
  renderCart();
}

function updateNote(id, value) {
  if (cart[id]) {
    cart[id].note = value;
  }
}

function renderCart() {
  const container = document.getElementById("cart-items");
  const totalEl = document.getElementById("cart-total");
  const submitBtn = document.getElementById("submit-order-btn");
  const entries = Object.values(cart);

  if (entries.length === 0) {
    container.innerHTML = '<p style="color:#6b7280;">Your cart is empty.</p>';
    totalEl.textContent = "0.00 TL";
    submitBtn.disabled = true;
    return;
  }

  let total = 0;
  container.innerHTML = entries
    .map((item) => {
      const sub = item.price * item.quantity;
      total += sub;
      return `
        <div class="cart-item">
          <div style="display:flex; justify-content:space-between;">
            <strong>${item.name}</strong>
            <span>${sub.toFixed(2)} TL</span>
          </div>
          <div class="cart-controls">
            <button class="qty-btn" onclick="changeQty(${item.menu_item_id}, -1)">-</button>
            <span>${item.quantity}</span>
            <button class="qty-btn" onclick="changeQty(${item.menu_item_id}, 1)">+</button>
            <input type="text" placeholder="Optional note (e.g. no onion)"
                   value="${item.note.replace(/"/g, "&quot;")}"
                   oninput="updateNote(${item.menu_item_id}, this.value)">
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
  const items = Object.values(cart).map((i) => ({
    menu_item_id: i.menu_item_id,
    quantity: i.quantity,
    note: i.note,
  }));

  if (items.length === 0) return;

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
      feedback.innerHTML = `<div class="alert-error">${data.error || "Order failed."}</div>`;
      submitBtn.disabled = false;
      return;
    }

    Object.keys(cart).forEach((k) => delete cart[k]);
    renderCart();
    feedback.innerHTML = `
      <div class="alert-success">
        <strong>Order #${data.order_id} Confirmed!</strong><br>
        Table #${data.table_number} &bull; Status: <strong>${data.status}</strong><br>
        Your request has been sent directly to the kitchen.
      </div>
    `;
  } catch (err) {
    feedback.innerHTML = `<div class="alert-error">Network error while sending order.</div>`;
    submitBtn.disabled = false;
  }
}
