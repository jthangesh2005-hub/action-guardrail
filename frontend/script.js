
const API_URL = "https://action-guardrail-uq8u.onrender.com";
// --------------------
// Login
// --------------------
async function login() {

    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    try {

        const response = await fetch(`${API_URL}/login`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                username,
                password
            })

        });

        if (!response.ok) {
            alert("Invalid Username or Password");
            return;
        }

        const data = await response.json();

        localStorage.setItem("role", data.role);

        window.location.href = "dashboard.html";

    }
    catch (error) {

        alert("Cannot connect to backend.");

        console.log(error);

    }

}

// --------------------
// Logout
// --------------------
function logout() {

    localStorage.removeItem("role");

    window.location.href = "login.html";

}


// --------------------
// Load Dashboard
// --------------------
async function loadDashboard() {

    const role = localStorage.getItem("role");

    if (!role) {

        window.location.href = "login.html";
        return;

    }

    document.getElementById("roleText").innerHTML =
        "<b>" + role.toUpperCase() + "</b>";

    if (role === "reviewer") {

        document.getElementById("adminPanel").style.display = "none";

    }

    await loadPolicies();
    await loadAuditLogs();
    await loadPendingRequests();

}


// --------------------
// Load Policies
// --------------------
async function loadPolicies() {

    const response = await fetch(`${API_URL}/policies`);

    const data = await response.json();

    document.getElementById("policyCount").innerText =
        data.rules.length;

}


// --------------------
// Run AI Agent
// --------------------
async function runAgent() {

    const goal = document.getElementById("goal").value.trim();
    const dryRun = document.getElementById("dryRun").checked;

    if (!goal) {
        alert("Please enter a goal.");
        return;
    }

    const response = await fetch(`${API_URL}/agent`, {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({

            goal: goal,
            dry_run: dryRun

        })

    });

    const result = await response.json();

    // Show what the agent decided
    document.getElementById("agentDecision").textContent =
        JSON.stringify(result.agent_decision, null, 4);

    // Show guardrail result
    const div = document.getElementById("result");

    div.className = "result";

    if (result.decision === "allow") {

        div.classList.add("allow");

    }
    else if (result.decision === "block") {

        div.classList.add("block");

    }
    else {

        div.classList.add("hitl");

    }

   
    let html =
    "<h3>" + result.decision.toUpperCase() + "</h3><br>" +
    result.message;

    if (result.content) {
        html += "<pre>" + result.content + "</pre>";
    }

div.innerHTML = html;


    loadAuditLogs();
    loadPendingRequests();

}

// --------------------
// Audit Logs
// --------------------
async function loadAuditLogs() {

    const response = await fetch(`${API_URL}/audit_logs`);

    const logs = await response.json();

    document.getElementById("auditCount").innerText =
        logs.length;

    let html = "";

    logs.forEach(log => {

        html += `
        <tr>
            <td>${log.id}</td>
            <td>${log.tool_name}</td>
            <td>${log.action}</td>
            <td>${log.decision}</td>
        </tr>
        `;

    });

    document.getElementById("auditTable").innerHTML = html;

}


// --------------------
// Pending Requests
// --------------------
async function loadPendingRequests() {

    const response = await fetch(`${API_URL}/pending_requests`);

    const requests = await response.json();

    document.getElementById("pendingCount").innerText =
        requests.length;

    let html = "";

    requests.forEach(item => {

        html += `
        <tr>

            <td>${item.id}</td>

            <td>${item.tool_name}</td>

            <td>${item.action}</td>

            <td>${item.status}</td>

            <td>

                <button class="approve"
                onclick="approve(${item.id})">

                Approve

                </button>

                <button class="reject"
                onclick="reject(${item.id})">

                Reject

                </button>

            </td>

        </tr>
        `;

    });

    document.getElementById("pendingTable").innerHTML = html;

}


// --------------------
// Approve
// --------------------
async function approve(id) {

    await fetch(`${API_URL}/approve/${id}`, {

        method: "POST"

    });

    loadPendingRequests();

}


// --------------------
// Reject
// --------------------
async function reject(id) {

    await fetch(`${API_URL}/reject/${id}`, {

        method: "POST"

    });

    loadPendingRequests();

}