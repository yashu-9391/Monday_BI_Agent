import os
import sys
from flask import Flask, request, jsonify, render_template_string
from dotenv import load_dotenv

# Ensure parent directory is in sys.path for importing monday_api, data_cleaner, bi_engine, agent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bi_engine import MondayBIEngine
from agent import FounderBIAgent

app = Flask(__name__)

# Initialize AI Agent lazily
_agent_instance = None

def get_agent():
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = FounderBIAgent()
        _agent_instance.ensure_loaded()
    return _agent_instance

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Skylark Drones - Monday BI Agent</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f8fafc; color: #1e293b; }
        .navbar-brand { font-weight: 700; color: #0f172a !important; }
        .hero-banner { background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); color: white; padding: 2rem 1.5rem; border-radius: 12px; margin-bottom: 2rem; }
        .metric-card { background: white; border: 1px solid #e2e8f0; border-radius: 10px; padding: 1.25rem; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
        .metric-title { font-size: 0.8rem; font-weight: 600; text-transform: uppercase; color: #64748b; margin-bottom: 0.4rem; }
        .metric-val { font-size: 1.6rem; font-weight: 700; color: #0f172a; }
        .chat-box { background: white; border: 1px solid #e2e8f0; border-radius: 12px; height: 420px; overflow-y: auto; padding: 1rem; margin-bottom: 1rem; }
        .chat-message { margin-bottom: 1rem; padding: 0.75rem 1rem; border-radius: 8px; max-width: 85%; }
        .chat-user { background: #e0f2fe; color: #0369a1; margin-left: auto; text-align: right; }
        .chat-agent { background: #f1f5f9; color: #1e293b; border-left: 4px solid #3b82f6; }
        .nav-tabs .nav-link { font-weight: 600; color: #64748b; border: none; padding: 0.75rem 1.25rem; }
        .nav-tabs .nav-link.active { color: #2563eb; border-bottom: 3px solid #2563eb; background: transparent; }
        pre { background: #f1f5f9; padding: 1rem; border-radius: 8px; font-size: 0.9rem; white-space: pre-wrap; }
    </style>
</head>
<body>
    <div class="container py-4">
        <!-- Hero Banner -->
        <div class="hero-banner d-flex justify-content-between align-items-center">
            <div>
                <h2 class="mb-1">🛸 Skylark Drones BI Agent</h2>
                <p class="mb-0 text-light opacity-75">Executive Business Intelligence & Live Monday.com Integration</p>
            </div>
            <span class="badge bg-success px-3 py-2">Vercel Live Deployment</span>
        </div>

        <!-- Top Metrics Row -->
        <div class="row g-3 mb-4">
            <div class="col-md-3">
                <div class="metric-card">
                    <div class="metric-title">Pipeline Value</div>
                    <div class="metric-val" id="metric-pipeline">Loading...</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="metric-card">
                    <div class="metric-title">Active Work Orders</div>
                    <div class="metric-val" id="metric-wo">Loading...</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="metric-card">
                    <div class="metric-title">Billed Revenue</div>
                    <div class="metric-val" id="metric-billed">Loading...</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="metric-card">
                    <div class="metric-title">Completion Rate</div>
                    <div class="metric-val" id="metric-completion">Loading...</div>
                </div>
            </div>
        </div>

        <!-- Tabs Navigation -->
        <ul class="nav nav-tabs mb-4" id="biTabs" role="tablist">
            <li class="nav-item">
                <button class="nav-link active" id="chat-tab" data-bs-toggle="tab" data-bs-target="#chat-pane">💬 Conversational AI Agent</button>
            </li>
            <li class="nav-item">
                <button class="nav-link" id="dash-tab" data-bs-toggle="tab" data-bs-target="#dash-pane">📊 Executive BI Dashboard</button>
            </li>
            <li class="nav-item">
                <button class="nav-link" id="lead-tab" data-bs-toggle="tab" data-bs-target="#lead-pane">📝 Leadership Update</button>
            </li>
            <li class="nav-item">
                <button class="nav-link" id="quality-tab" data-bs-toggle="tab" data-bs-target="#quality-pane">🛡️ Data Resilience</button>
            </li>
        </ul>

        <!-- Tab Contents -->
        <div class="tab-content" id="biTabsContent">
            <!-- 1. AI Chat Pane -->
            <div class="tab-pane fade show active" id="chat-pane">
                <div class="card p-3">
                    <div class="mb-2">
                        <span class="text-muted small me-2">Quick Prompt Chips:</span>
                        <button class="btn btn-sm btn-outline-secondary me-1" onclick="sendPrompt('How is our sales pipeline looking?')">📈 Pipeline Summary</button>
                        <button class="btn btn-sm btn-outline-secondary me-1" onclick="sendPrompt('Show me Mining and Renewables sector analysis')">⛏️ Mining & Renewables</button>
                        <button class="btn btn-sm btn-outline-secondary me-1" onclick="sendPrompt('What is our total unbilled revenue and receivables?')">💰 Financial Overview</button>
                    </div>
                    <div class="chat-box" id="chatHistory">
                        <div class="chat-message chat-agent">
                            Hello! I am your Monday.com BI Agent. Ask me any founder-level question about pipeline health, work orders execution, or financials.
                        </div>
                    </div>
                    <div class="input-group">
                        <input type="text" id="userInput" class="form-control" placeholder="Ask a business question (e.g. 'How is pipeline looking for energy sector?')..." onkeypress="if(event.key==='Enter') sendChat()">
                        <button class="btn btn-primary px-4" onclick="sendChat()">Send Query</button>
                    </div>
                </div>
            </div>

            <!-- 2. BI Dashboard Pane -->
            <div class="tab-pane fade" id="dash-pane">
                <div class="row g-4">
                    <div class="col-md-6">
                        <div class="card p-3">
                            <h5 class="card-title">Deals Pipeline by Sector</h5>
                            <canvas id="chartSector"></canvas>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="card p-3">
                            <h5 class="card-title">Work Orders Status Distribution</h5>
                            <canvas id="chartStatus"></canvas>
                        </div>
                    </div>
                </div>
            </div>

            <!-- 3. Leadership Updates Pane -->
            <div class="tab-pane fade" id="lead-pane">
                <div class="card p-4">
                    <h5 class="card-title mb-3">Executive Leadership Update Briefing</h5>
                    <pre id="leadershipText">Loading leadership update from Monday.com data...</pre>
                </div>
            </div>

            <!-- 4. Data Resilience Pane -->
            <div class="tab-pane fade" id="quality-pane">
                <div class="card p-4">
                    <h5 class="card-title mb-3">Data Resilience & Quality Caveats Report</h5>
                    <div id="qualityContent">Loading data quality report...</div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Fetch Metrics & Initialize Charts
        async function loadMetrics() {
            try {
                const res = await fetch('/api/metrics');
                const data = await res.json();

                document.getElementById('metric-pipeline').innerText = 'Rs. ' + (data.pipeline.total_pipeline_value_inr / 1e7).toFixed(2) + ' Cr';
                document.getElementById('metric-wo').innerText = data.operations.total_orders;
                document.getElementById('metric-billed').innerText = 'Rs. ' + (data.operations.total_billed_val_inr / 1e7).toFixed(2) + ' Cr';
                document.getElementById('metric-completion').innerText = data.operations.completion_rate_percent + '%';

                // Sector Chart
                const sectorLabels = data.pipeline.sector_summary.map(s => s['Sector/service'] || 'Unassigned');
                const sectorValues = data.pipeline.sector_summary.map(s => s.total_val);

                new Chart(document.getElementById('chartSector'), {
                    type: 'bar',
                    data: {
                        labels: sectorLabels,
                        datasets: [{ label: 'Pipeline Value (INR)', data: sectorValues, backgroundColor: '#3b82f6' }]
                    }
                });

                // Status Chart
                const statusLabels = Object.keys(data.operations.status_breakdown);
                const statusValues = Object.values(data.operations.status_breakdown);

                new Chart(document.getElementById('chartStatus'), {
                    type: 'doughnut',
                    data: {
                        labels: statusLabels,
                        datasets: [{ data: statusValues, backgroundColor: ['#10b981', '#f59e0b', '#ef4444', '#6366f1'] }]
                    }
                });

                // Leadership Update Text
                const leadRes = await fetch('/api/leadership');
                const leadData = await leadRes.json();
                document.getElementById('leadershipText').innerText = leadData.report;

                // Quality Report Content
                let qHtml = '<h6>Deals Board Score: ' + data.deals_quality.quality_score + '%</h6><ul>';
                data.deals_quality.caveats.forEach(c => qHtml += '<li>⚠️ ' + c + '</li>');
                qHtml += '</ul><h6 class="mt-3">Work Orders Board Score: ' + data.wo_quality.quality_score + '%</h6><ul>';
                data.wo_quality.caveats.forEach(c => qHtml += '<li>⚠️ ' + c + '</li>');
                qHtml += '</ul>';
                document.getElementById('qualityContent').innerHTML = qHtml;

            } catch (err) {
                console.error("Error loading metrics:", err);
            }
        }

        async function sendChat() {
            const input = document.getElementById('userInput');
            const query = input.value.trim();
            if (!query) return;
            sendPrompt(query);
            input.value = '';
        }

        async function sendPrompt(query) {
            const history = document.getElementById('chatHistory');

            // Append User Message
            const userDiv = document.createElement('div');
            userDiv.className = 'chat-message chat-user';
            userDiv.innerText = query;
            history.appendChild(userDiv);
            history.scrollTop = history.scrollHeight;

            // Append Loading Agent Message
            const agentDiv = document.createElement('div');
            agentDiv.className = 'chat-message chat-agent';
            agentDiv.innerText = 'Analyzing Monday.com API...';
            history.appendChild(agentDiv);
            history.scrollTop = history.scrollHeight;

            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query })
                });
                const data = await res.json();
                agentDiv.innerHTML = data.response.replace(/\\n/g, '<br>').replace(/\\*\\*(.*?)\\*\\*/g, '<strong>$1</strong>');
            } catch (err) {
                agentDiv.innerText = 'Error connecting to Monday BI Agent API.';
            }
            history.scrollTop = history.scrollHeight;
        }

        window.onload = loadMetrics;
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json() or {}
    query = data.get("query", "Summarize Monday.com business intelligence")
    agent = get_agent()
    response_text = agent.answer_query(query)
    return jsonify({"query": query, "response": response_text})

@app.route('/api/metrics', methods=['GET'])
def metrics():
    agent = get_agent()
    engine = agent.engine
    return jsonify({
        "pipeline": engine.get_pipeline_summary(),
        "operations": engine.get_operations_summary(),
        "cross_board": engine.get_cross_board_insights(),
        "deals_quality": engine.deals_report,
        "wo_quality": engine.work_orders_report
    })

@app.route('/api/leadership', methods=['GET'])
def leadership():
    agent = get_agent()
    report = agent.engine.generate_leadership_update()
    return jsonify({"report": report})

# Serverless entrypoint
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
