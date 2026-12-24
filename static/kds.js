/*
Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
Student No(s)#: 231805069, 231805058, 231805077
General Comments: CSE305 Software Engineering - KDS JS (Sprint 2: XSS-safe HTML escaping)
*/

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

async function fetchKdsOrders() {
  const grid = document.getElementById("kds-orders-grid");
  const countEl = document.getElementById("active-count");

  try {
    const res = await fetch("/api/kds/orders");
    if (!res.ok) return;
    const data = await res.json();
    const orders = data.orders || [];
    countEl.textContent = orders.length;

    if (orders.length === 0) {
      grid.innerHTML = '<div class="card"><p>No active orders in the kitchen queue.</p></div>';
      return;
    }

    grid.innerHTML = orders
      .map((order) => {
        const isConfirmed = order.status === "Confirmed";
        const badgeClass = isConfirmed ? "badge-confirmed" : "badge-preparing";
        const cardClass = isConfirmed ? "" : "preparing";
        const nextStatus = isConfirmed ? "Preparing" : "Ready";
        const btnLabel = isConfirmed ? "Start Preparing" : "Mark Ready";
        const btnClass = isConfirmed ? "btn-warning" : "btn-success";

        const itemsHtml = order.items
          .map(
            (it) => `
            <li style="margin-bottom:8px; list-style:none;">
              <strong>${it.quantity}x</strong> ${escapeHtml(it.name)}
              ${it.note ? `<div class="note-box">Note: ${escapeHtml(it.note)}</div>` : ""}
            </li>
          `
          )
          .join("");

        return `
          <div class="kds-card ${cardClass}">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
              <div>
                <strong style="font-size:1.1rem;">Table #${order.table_number}</strong>
                <div style="font-size:0.82rem; color:#6b7280;">Order #${order.id} &bull; ${escapeHtml(order.order_time)}</div>
              </div>
              <span class="badge ${badgeClass}">${escapeHtml(order.status)}</span>
            </div>
            <ul style="border-top:1px solid #e5e7eb; border-bottom:1px solid #e5e7eb; padding:10px 0; margin-bottom:12px;">
              ${itemsHtml}
            </ul>
            <button class="btn ${btnClass}" style="width:100%;"
                    onclick="advanceOrderStatus(${order.id}, '${nextStatus}')">
              ${btnLabel}
            </button>
          </div>
        `;
      })
      .join("");
  } catch (err) {
    console.error("Failed to refresh KDS orders:", err);
  }
}

async function advanceOrderStatus(orderId, nextStatus) {
  const res = await fetch(`/api/orders/${orderId}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: nextStatus }),
  });

  if (res.ok) {
    fetchKdsOrders();
  } else {
    const err = await res.json();
    alert(err.error || "Could not update order status.");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  fetchKdsOrders();
  setInterval(fetchKdsOrders, 4000);
});
