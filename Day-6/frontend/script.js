const $ = id => document.getElementById(id);

async function api(path, options = {}) {
    const response = await fetch(path, options);

    if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
}

function openPage(name) {
    document.querySelectorAll(".page").forEach(page => {
        page.classList.toggle("active", page.id === name);
    });

    document.querySelectorAll(".nav-btn").forEach(button => {
        button.classList.toggle("active", button.dataset.page === name);

        if (button.dataset.page === name) {
            $("page-title").textContent = button.textContent;
        }
    });

    if (name === "products") loadProducts();
    if (name === "orders") loadOrders();
    if (name === "testing") loadTests();
}

document.querySelectorAll("[data-page]").forEach(button => {
    button.addEventListener("click", () => openPage(button.dataset.page));
});

document.querySelectorAll("[data-open]").forEach(button => {
    button.addEventListener("click", () => openPage(button.dataset.open));
});

async function checkHealth() {
    try {
        const health = await api("/api/health");
        $("system-status").textContent =
            health.status === "online" ? "System online" : "System unavailable";
    } catch {
        $("system-status").textContent = "Backend offline";
        document.querySelector(".status-dot").style.background = "#f87171";
    }
}

function addMessage(text, type) {
    const message = document.createElement("div");
    message.className = `message ${type}`;
    message.textContent = text;
    $("messages").appendChild(message);
    $("messages").scrollTop = $("messages").scrollHeight;
    return message;
}

let busy = false;

async function sendMessage(text) {
    text = text.trim();

    if (!text || busy) return;

    busy = true;
    $("send-btn").disabled = true;
    $("message-input").value = "";

    addMessage(text, "user");

    const loading = addMessage("AI agents are processing your request...", "bot");

    $("intent-label").textContent = "Processing";
    $("trace").textContent = "Executing LangGraph workflow...";

    try {
        const result = await api("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: text })
        });

        loading.textContent = result.reply || "No response received.";

        $("intent-label").textContent = `Intent: ${result.intent}`;

        $("trace").replaceChildren();

        result.trace.forEach(step => {
            const node = document.createElement("div");
            node.className = "trace-node";

            const title = document.createElement("strong");
            title.textContent = step.node.toUpperCase();

            const output = document.createElement("pre");
            output.textContent = JSON.stringify(step.output, null, 2);

            node.append(title, output);
            $("trace").appendChild(node);
        });

    } catch (error) {
        loading.textContent = "Unable to process your request. Check the backend server and API configuration.";
        $("intent-label").textContent = "Execution failed";
        $("trace").textContent = error.message;

    } finally {
        busy = false;
        $("send-btn").disabled = false;
        $("message-input").focus();
        $("messages").scrollTop = $("messages").scrollHeight;
    }
}

$("chat-form").addEventListener("submit", event => {
    event.preventDefault();
    sendMessage($("message-input").value);
});

document.querySelectorAll("[data-message]").forEach(button => {
    button.addEventListener("click", () => sendMessage(button.dataset.message));
});

const icons = {
    camera: "\u{1F4F7}",
    ps5: "\u{1F3AE}",
    iphone: "\u{1F4F1}",
    laptop: "\u{1F4BB}",
    drone: "\u{1F6F8}",
    projector: "\u{1F4FD}"
};

const money = amount => new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0
}).format(amount);

async function loadProducts() {
    const container = $("product-grid");

    try {
        const products = await api("/api/products");

        $("product-count").textContent = products.length;
        container.replaceChildren();

        products.forEach(product => {
            const card = document.createElement("article");
            card.className = "product-card";

            const icon = document.createElement("div");
            icon.className = "product-icon";
            icon.textContent = icons[product.name] || "TG";

            const title = document.createElement("h2");
            title.textContent = product.name;

            const price = document.createElement("strong");
            price.textContent = money(product.price_per_day);

            const period = document.createElement("small");
            period.textContent = " / day";

            const stock = document.createElement("p");
            stock.className = product.available ? "available" : "unavailable";
            stock.textContent = product.available
                ? `${product.stock} units available`
                : "Currently unavailable";

            const button = document.createElement("button");
            button.className = "primary";
            button.textContent = "Request Rental";
            button.disabled = !product.available;

            button.addEventListener("click", () => {
                openPage("assistant");
                sendMessage(`I want to book a ${product.name}`);
            });

            card.append(icon, title, price, period, stock, button);
            container.appendChild(card);
        });

    } catch {
        container.textContent = "Unable to load products.";
    }
}

async function loadOrders() {
    const body = $("orders-body");

    try {
        const orders = await api("/api/orders");
        body.replaceChildren();

        if (!orders.length) {
            const row = body.insertRow();
            const cell = row.insertCell();
            cell.colSpan = 7;
            cell.textContent = "No rental requests yet.";
            return;
        }

        orders.forEach(order => {
            const row = body.insertRow();

            [
                order.Name,
                order.Item,
                order.Quantity,
                order.Days,
                order["Pickup Date"],
                money(Number(order.Total)),
                order.Status
            ].forEach(value => {
                row.insertCell().textContent = value ?? "";
            });
        });

    } catch {
        body.replaceChildren();
        const cell = body.insertRow().insertCell();
        cell.colSpan = 7;
        cell.textContent = "Unable to load rental requests.";
    }
}

$("refresh-orders").addEventListener("click", loadOrders);

async function loadTests() {
    try {
        const result = await api("/api/test-results");
        $("test-output").textContent =
            result.results || "No saved test results.";
    } catch {
        $("test-output").textContent = "Unable to load test results.";
    }
}

checkHealth();
loadProducts();
