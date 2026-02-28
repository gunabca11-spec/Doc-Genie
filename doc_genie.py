import ast
import gradio as gr
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import tempfile, os

# -------------------------------------------------
# GLOBAL SCORE HISTORY
# -------------------------------------------------
score_history = []

# -------------------------------------------------
# CORE ANALYSIS (unchanged)
# -------------------------------------------------
def analyze_code(code):
    tree = ast.parse(code)
    functions = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            functions.append({
                "name": node.name,
                "params": [a.arg for a in node.args.args],
                "returns": any(isinstance(n, ast.Return) for n in ast.walk(node))
            })
    return functions


def calculate_quality(funcs):
    score = 30
    suggestions = []

    if not funcs:
        return 0, ["Add at least one function."]

    for f in funcs:
        if f["params"]:
            score += 30
        else:
            suggestions.append("Add parameter documentation.")

        if f["returns"]:
            score += 20
        else:
            suggestions.append("Document return values.")

    if len(funcs) > 1:
        score += 20
    else:
        suggestions.append("Add more functions for better documentation coverage.")

    return min(score, 100), list(set(suggestions))


# -------------------------------------------------
# DOCSTRING GENERATION (unchanged)
# -------------------------------------------------
def generate_docstring(code):
    try:
        funcs = analyze_code(code)
    except Exception as e:
        return (
            "Invalid Python code",
            None,
            0,
            f"Syntax error detected: {str(e)}",
            []
        )

    if not funcs:
        return (
            "No functions found",
            None,
            0,
            "Add at least one Python function.",
            []
        )

    doc = ""
    for f in funcs:
        doc += f'def {f["name"]}(...):\n'
        doc += '    """\n'
        doc += f'    {f["name"].replace("_"," ").title()}.\n\n'

        if f["params"]:
            doc += "    Parameters:\n"
            for p in f["params"]:
                doc += f"        {p} (Any): Description.\n"

        if f["returns"]:
            doc += "\n    Returns:\n        Any: Output value.\n"

        doc += '    """\n\n'

    score, tips = calculate_quality(funcs)

    score_history.append(score)
    score_history[:] = score_history[-5:]

    pdf = export_pdf(doc, score)
    return doc, pdf, score, "\n".join(tips), score_history


# -------------------------------------------------
# PDF EXPORT (unchanged)
# -------------------------------------------------
def export_pdf(text, score):
    path = os.path.join(tempfile.gettempdir(), "Doc_Genie_Report.pdf")
    c = canvas.Canvas(path, pagesize=A4)
    w, h = A4

    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, h - 40, f"Documentation Quality Score: {score} / 100")

    t = c.beginText(40, h - 70)
    t.setFont("Helvetica", 10)
    for line in text.split("\n"):
        t.textLine(line)

    c.drawText(t)
    c.save()
    return path


# -------------------------------------------------
# ENHANCED UI CSS (light modern design)
# -------------------------------------------------
custom_css = """
:root {
    --primary: #2563eb;
    --primary-light: #3b82f6;
    --bg: #ffffff;
    --surface: #f8fafc;
    --text: #0f172a;
    --text-light: #334155;
    --border: #e2e8f0;
    --shadow: 0 10px 25px -5px rgba(0,0,0,0.05), 0 8px 10px -6px rgba(0,0,0,0.02);
    --gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

body, .gradio-container {
    background: var(--bg) !important;
    font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
    margin: 0;
    padding: 0;
}

/* HEADER with gradient */
.header {
    background: var(--gradient);
    padding: 2rem 2rem 3rem 2rem;
    color: white;
    text-align: center;
    border-bottom-left-radius: 2rem;
    border-bottom-right-radius: 2rem;
    margin-bottom: 2rem;
    box-shadow: var(--shadow);
}

.logo {
    font-size: 3rem;
    font-weight: 700;
    letter-spacing: -0.5px;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
}

.tagline {
    font-size: 1.1rem;
    opacity: 0.9;
    margin-bottom: 1.5rem;
}

/* Color picker in header */
.color-picker {
    background: rgba(255,255,255,0.2);
    backdrop-filter: blur(10px);
    padding: 0.5rem 1rem;
    border-radius: 40px;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border: 1px solid rgba(255,255,255,0.3);
}

.color-picker label {
    color: white;
    font-size: 0.9rem;
}

input[type="color"] {
    width: 40px;
    height: 40px;
    border: 2px solid white;
    border-radius: 50%;
    cursor: pointer;
    padding: 2px;
    background: transparent;
}

/* Hero description card */
.hero {
    max-width: 800px;
    margin: -2rem auto 2rem auto;
    background: white;
    border-radius: 20px;
    padding: 2rem;
    box-shadow: var(--shadow);
    border: 1px solid var(--border);
    text-align: center;
}

.hero h2 {
    font-size: 1.8rem;
    color: var(--text);
    margin-top: 0;
    margin-bottom: 1rem;
}

.hero p {
    color: var(--text-light);
    line-height: 1.6;
    font-size: 1.1rem;
}

/* Feature grid */
.features {
    display: flex;
    flex-wrap: wrap;
    gap: 1.5rem;
    justify-content: center;
    margin: 2rem auto;
    max-width: 1000px;
    padding: 0 1rem;
}

.feature-card {
    background: var(--surface);
    border-radius: 16px;
    padding: 1.5rem;
    flex: 1 1 200px;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    transition: transform 0.2s;
}

.feature-card:hover {
    transform: translateY(-5px);
}

.feature-icon {
    font-size: 2.5rem;
    margin-bottom: 0.5rem;
}

.feature-title {
    font-weight: 600;
    color: var(--text);
    margin-bottom: 0.5rem;
}

.feature-desc {
    font-size: 0.9rem;
    color: var(--text-light);
}

/* Main container cards */
.container {
    background: white;
    border-radius: 24px;
    padding: 1.5rem;
    border: 1px solid var(--border);
    box-shadow: var(--shadow);
    margin-bottom: 1.5rem;
}

/* Suggestions box with accent */
.ai-suggestions label {
    color: var(--primary) !important;
    font-weight: 600 !important;
}

.ai-suggestions textarea {
    background-color: #f0f9ff !important;
    border-left: 4px solid var(--primary) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
}

/* Error styling */
.error-text textarea {
    color: #b91c1c !important;
    background-color: #fee2e2 !important;
    border-left: 4px solid #b91c1c !important;
}

/* Buttons */
button {
    background: var(--primary) !important;
    color: white !important;
    border-radius: 40px !important;
    font-weight: 600 !important;
    padding: 12px 28px !important;
    border: none !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 6px -1px rgba(37,99,235,0.2) !important;
}

button:hover {
    background: var(--primary-light) !important;
    transform: scale(1.02) !important;
    box-shadow: 0 10px 15px -3px rgba(37,99,235,0.3) !important;
}

/* Slider */
.gr-slider {
    margin: 15px 0 !important;
}

/* Footer */
.footer {
    background: var(--text);
    color: #cbd5e1;
    padding: 2rem;
    text-align: center;
    margin-top: 3rem;
    border-top-left-radius: 2rem;
    border-top-right-radius: 2rem;
}

.footer a {
    color: white;
    text-decoration: none;
    margin: 0 10px;
}

.footer a:hover {
    text-decoration: underline;
}

/* Gradio defaults tweaks */
.gr-code, .gr-json {
    border-radius: 12px !important;
    border: 1px solid var(--border) !important;
}

footer {
    display: none !important;
}
"""

# -------------------------------------------------
# GRADIO APP - ENHANCED UI
# -------------------------------------------------
with gr.Blocks(theme=gr.themes.Soft(), css=custom_css) as app:

    # ---------- HEADER ----------
    gr.HTML("""
    <div class="header">
        <div class="logo">
            <span>✨ Doc-Genie</span>
        </div>
        <div class="tagline">Intelligent Python docstring generator & quality analyzer</div>
        <div class="color-picker">
            <label>Accent color:</label>
            <input type="color" value="#2563eb" id="accent-picker"
                   onchange="document.documentElement.style.setProperty('--primary', this.value);
                            document.documentElement.style.setProperty('--primary-light', this.value + 'dd');">
        </div>
    </div>
    """)

    # ---------- HERO DESCRIPTION (extra content about Doc-Genie) ----------
    gr.HTML("""
    <div class="hero">
        <h2>⚡ Write documentation in seconds</h2>
        <p>Doc‑Genie automatically generates professional docstrings for your Python functions, 
        evaluates their quality, and provides actionable suggestions — all with a single click. 
        Export the documentation as a PDF report and track your progress over time.</p>
    </div>
    """)

    # ---------- FEATURE CARDS ----------
    gr.HTML("""
    <div class="features">
        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <div class="feature-title">AI‑powered</div>
            <div class="feature-desc">Intelligent parsing of function signatures and return statements</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Quality score</div>
            <div class="feature-desc">Real‑time feedback with a score out of 100 and improvement tips</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📥</div>
            <div class="feature-title">PDF export</div>
            <div class="feature-desc">Download a clean report with your docstrings and score</div>
        </div>
        <div class="feature-card">
            <div class="feature-icon">📈</div>
            <div class="feature-title">History tracking</div>
            <div class="feature-desc">Last 5 scores stored to visualize your progress</div>
        </div>
    </div>
    """)

    # ---------- MAIN INTERFACE ----------
    with gr.Row(equal_height=False):
        # Left column: Code input
        with gr.Column(scale=1, elem_classes="container"):
            code_input = gr.Code(
                label="📝 Paste Python Code",
                language="python",
                lines=18,
                value="# Write your Python function here\n\ndef example_function(param1, param2):\n    return param1 + param2"
            )
            generate_btn = gr.Button("🚀 Generate Documentation", variant="primary", size="lg")

        # Right column: Outputs
        with gr.Column(scale=1, elem_classes="container"):
            doc_output = gr.Code(
                label="📄 Generated Docstring",
                language="python",
                lines=8
            )

            with gr.Row():
                pdf_output = gr.File(label="📥 Download PDF")
                quality_score = gr.Slider(
                    minimum=0, maximum=100,
                    label="⭐ Documentation Quality Score",
                    interactive=False
                )

            suggestions = gr.Textbox(
                label="💡 AI Suggestions",
                lines=3,
                elem_classes=["ai-suggestions", "error-text"],
                interactive=False
            )

            history = gr.JSON(
                label="📊 Last 5 Scores",
                value=[]
            )

    # ---------- FOOTER ----------
    gr.HTML("""
    <div class="footer">
        <p>© 2026 Doc‑Genie — Made with ❤️ for the developer community</p>
        <p>
            <a href="#">GitHub</a> • 
            <a href="#">Documentation</a> • 
            <a href="#">Feedback</a>
        </p>
    </div>
    """)

    # ---------- EVENT HANDLER ----------
    generate_btn.click(
        fn=generate_docstring,
        inputs=code_input,
        outputs=[doc_output, pdf_output, quality_score, suggestions, history]
    )

# -------------------------------------------------
# LAUNCH THE APP
# -------------------------------------------------
if __name__ == "__main__":
    print("🚀 Starting Doc-Genie with enhanced UI...")
    ports_to_try = [7861, 7862, 7863, 7864, 7865, 7866, 7867, 7868, 7869, 7870]

    for port in ports_to_try:
        try:
            print(f"📡 Trying port {port}...")
            app.launch(
                server_name="127.0.0.1",
                server_port=port,
                share=False,
                debug=False
            )
            break
        except OSError:
            print(f"❌ Port {port} is busy, trying next...")
            continue
        except Exception as e:
            print(f"❌ Error: {e}")
            break