const expenseBody = document.getElementById("expenseBody");
const emptyState = document.getElementById("emptyState");
const totalAmountEl = document.getElementById("totalAmount");
const totalCountEl = document.getElementById("totalCount");
const monthAmountEl = document.getElementById("monthAmount");
const form = document.getElementById("expenseForm");

document.getElementById("expense_date").valueAsDate = new Date();

function currency(n) {
    return "KES " + n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

async function loadExpenses() {
    const res = await fetch("/api/expenses");
    const data = await res.json();
    renderExpenses(data);
}

function renderExpenses(expenses) {
    expenseBody.innerHTML = "";

    if (expenses.length === 0) {
        emptyState.style.display = "block";
    } else {
        emptyState.style.display = "none";
    }

    let total = 0;
    let monthTotal = 0;
    const now = new Date();
    const currentMonth = now.getMonth();
    const currentYear = now.getFullYear();

    expenses.forEach((exp) => {
        total += exp.amount;

        const expDate = new Date(exp.expense_date);
        if (expDate.getMonth() === currentMonth && expDate.getFullYear() === currentYear) {
            monthTotal += exp.amount;
        }

        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${escapeHtml(exp.title)}</td>
            <td><span class="category-pill">${escapeHtml(exp.category)}</span></td>
            <td>${exp.expense_date}</td>
            <td>${currency(exp.amount)}</td>
            <td><button class="delete-btn" data-id="${exp.id}">Delete</button></td>
        `;
        expenseBody.appendChild(row);
    });

    totalAmountEl.textContent = currency(total);
    totalCountEl.textContent = expenses.length;
    monthAmountEl.textContent = currency(monthTotal);
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const payload = {
        title: document.getElementById("title").value,
        category: document.getElementById("category").value,
        amount: parseFloat(document.getElementById("amount").value),
        expense_date: document.getElementById("expense_date").value
    };

    const res = await fetch("/api/expenses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });

    if (res.ok) {
        form.reset();
        document.getElementById("expense_date").valueAsDate = new Date();
        loadExpenses();
    } else {
        alert("Could not add expense. Please check the fields.");
    }
});

expenseBody.addEventListener("click", async (e) => {
    if (e.target.classList.contains("delete-btn")) {
        const id = e.target.dataset.id;
        if (!confirm("Delete this expense?")) return;

        const res = await fetch(`/api/expenses/${id}`, { method: "DELETE" });
        if (res.ok) {
            loadExpenses();
        }
    }
});

loadExpenses();
