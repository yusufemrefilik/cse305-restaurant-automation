/*
Name(s) Surname(s) : Yusuf Emre Filik, Halil Yenisu, Halil Emre Karabıdak
Student No(s)#: 231805069, 231805058, 231805077
General Comments: CSE305 Software Engineering - Cashier POS JS (US-06 & US-07)
*/

let selectedBillId = null;

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text ?? "";
    return div.innerHTML;
}

async function fetchOpenBills() {
    const grid = document.getElementById("pos-bills-grid");
    const countEl = document.getElementById("open-bill-count");

    try {
        const res = await fetch("/api/pos/bills");
        if (!res.ok) return;
        const data = await res.json();
        const bills = data.bills || [];
        countEl.textContent = bills.length;

        if (bills.length === 0) {
            grid.innerHTML = '<div class="card"><p>No open table bills right now.</p></div>';
            return;
        }

        grid.innerHTML = bills
            .map((bill) => {
                const ordersHtml = bill.orders
                    .map((o) => {
                        const itemsHtml = o.items
                            .map(
                                (it) => `
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:8px; font-size:0.9rem; padding:3px 0;">
                  <span>
                    ${it.quantity}x ${escapeHtml(it.name)}
                    ${it.note ? `<span style="color:#6b7280; font-style:italic; font-size:0.84rem;">(${escapeHtml(it.note)})</span>` : ""}
                  </span>
                  <span style="white-space:nowrap;">${it.subtotal.toFixed(2)} TL</span>
                </div>
              `
                            )
                            .join("");

                        return `
              <div style="margin-bottom:10px; padding-bottom:8px; border-bottom:1px dashed #e5e7eb;">
                <div style="font-size:0.8rem; color:#6b7280; margin-bottom:4px;">
                  Order #${o.id} &bull; ${escapeHtml(o.order_time)} &bull; <strong>${escapeHtml(o.status)}</strong>
                </div>
                ${itemsHtml}
              </div>
            `;
                    })
                    .join("");

                return `
          <div class="card" style="margin-bottom:0;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
              <div>
                <strong style="font-size:1.15rem; color:#1b365d;">Table #${bill.table_number}</strong>
                <div style="font-size:0.8rem; color:#6b7280;">Bill #${bill.id} &bull; Opened ${escapeHtml(bill.open_time)}</div>
              </div>
              <span class="badge badge-confirmed">${escapeHtml(bill.status)}</span>
            </div>
            <div style="border-top:1px solid #e5e7eb; padding-top:10px;">
              ${ordersHtml}
            </div>
            <div style="display:flex; justify-content:space-between; font-weight:700; font-size:1.05rem; margin:12px 0;">
              <span>Total:</span>
              <span>${bill.total.toFixed(2)} TL</span>
            </div>
            <button class="btn btn-success" style="width:100%;"
                    onclick="openPaymentModal(${bill.id}, ${bill.table_number}, ${bill.total})">
              Close Bill / Record Payment
            </button>
          </div>
        `;
            })
            .join("");
    } catch (err) {
        console.error("Failed to fetch open bills:", err);
    }
}

function openPaymentModal(billId, tableNumber, total) {
    selectedBillId = billId;
    document.getElementById("modal-bill-info").textContent =
        `Close Bill #${billId} for Table #${tableNumber}? Total amount due: ${Number(total).toFixed(2)} TL. All linked orders will be locked.`;
    document.getElementById("payment-modal").style.display = "flex";
}

function closePaymentModal() {
    selectedBillId = null;
    document.getElementById("payment-modal").style.display = "none";
}

async function confirmCloseBill() {
    if (!selectedBillId) return;
    const feedback = document.getElementById("pos-feedback");
    const btn = document.getElementById("confirm-close-btn");
    btn.disabled = true;

    try {
        const res = await fetch(`/api/bills/${selectedBillId}/close`, {
            method: "POST",
        });
        const data = await res.json();
        closePaymentModal();

        if (res.ok) {
            feedback.innerHTML = `<div class="alert-success"><strong>Bill #${data.bill_id} Closed!</strong> Table #${data.table_number} &bull; Total Paid: ${Number(data.total).toFixed(2)} TL. Orders locked.</div>`;
            fetchOpenBills();
        } else {
            feedback.innerHTML = `<div class="alert-error">${escapeHtml(data.error || "Could not close bill.")}</div>`;
        }
    } catch (err) {
        feedback.innerHTML = `<div class="alert-error">Network error while closing bill.</div>`;
    } finally {
        btn.disabled = false;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    fetchOpenBills();
    setInterval(fetchOpenBills, 5000);
});
