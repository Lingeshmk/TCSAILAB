import os
from flask import Flask, request, render_template, jsonify, send_from_directory, send_file, make_response
from services.parser_service import parse_iac_zip
from services.policy_engine import evaluate_policies
from services.rag_engine import get_remediation_suggestions
from services.report_service import generate_report_json, generate_report_html
from services.diff_generator import generate_code_diff
from werkzeug.utils import secure_filename
import io

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'
app.config['ALLOWED_EXTENSIONS'] = {'zip'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Utility to check allowed file types
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/ui', methods=['GET'])
def dashboard():
    return render_template('dashboard.html')

@app.route('/upload', methods=['POST'])
def upload_zip():
    if 'file' not in request.files:
        return 'No file part', 400
    file = request.files['file']
    if file.filename == '':
        return 'No selected file', 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        iac_data = parse_iac_zip(filepath)
        issues = evaluate_policies(iac_data)
        remediation = get_remediation_suggestions(iac_data, issues)
        diffs = generate_code_diff(iac_data, remediation)
        run_id = filename.split('.')[0]
        # Pass iac_data to frontend for agent UI
        return jsonify({'runId': run_id, 'issues': issues, 'remediation': remediation, 'diffs': diffs, 'iac_files': iac_data})
    return 'Invalid file type', 400

@app.route('/agent-remediate', methods=['POST'])
def agent_remediate():
    data = request.get_json()
    iac_files = data.get('iac_files', [])
    issues = data.get('issues', [])
    user_prompt = data.get('user_prompt', '')
    # Get agent suggestions
    from services.rag_engine import get_agent_remediation
    suggestions = get_agent_remediation(iac_files, issues, user_prompt)
    # Optionally, generate remediation and diffs for agent suggestions
    agent_remediation = []
    agent_diffs = []
    if suggestions:
        # Each suggestion should relate to a file and a fix
        for s in suggestions:
            file = s.get('file', '')
            suggestion_text = s.get('suggestion', '')
            agent_remediation.append({'file': file, 'suggestion': suggestion_text})
            # Generate code diff if possible
            from services.diff_generator import generate_code_diff
            diffs = generate_code_diff(iac_files, [ {'file': file, 'suggestion': suggestion_text} ])
            agent_diffs.extend(diffs)
    return jsonify({
        'suggestions': suggestions,
        'remediation': agent_remediation,
        'diffs': agent_diffs
    })

@app.route('/report/<run_id>', methods=['GET'])
def get_report(run_id):
    # For demo, just return a sample report
    # In production, load from storage
    report_json = generate_report_json(run_id, [], [], [])
    report_html = generate_report_html(run_id, [], [], [])
    fmt = request.args.get('format', 'json')
    if fmt == 'html':
        return report_html
    return jsonify(report_json)

@app.route('/download-report', methods=['POST'])
def download_report():
    data = request.get_json()
    issues = data.get('issues', [])
    remediation = data.get('remediation', [])
    diffs = data.get('diffs', [])
    iac_files = data.get('iac_files', [])
    run_id = data.get('runId', '')

    report_lines = [f"# IaC Validation Report\n\nRun ID: {run_id}\n\n"]
    report_lines.append("## Uploaded Files\n")
    for f in iac_files:
        report_lines.append(f"- {f}")
    report_lines.append("\n## Issues\n")
    for issue in issues:
        report_lines.append(f"- **File:** {issue.get('file', '')}\n  - **Description:** {issue.get('description', '')}\n  - **Severity:** {issue.get('severity', '')}\n")
    report_lines.append("\n## Suggested Remediation\n")
    for r in remediation:
        report_lines.append(f"- **File:** {r.get('file', '')}\n\n    {r.get('suggestion', '')}\n")
    report_lines.append("\n## Code Diffs\n")
    for d in diffs:
        report_lines.append(f"- **File:** {d.get('file', '')} Diff\n\n```\n{d.get('diff', '')}\n```\n")
    report_content = '\n'.join(report_lines)
    buf = io.BytesIO(report_content.encode('utf-8'))
    response = make_response(send_file(buf, mimetype='text/markdown', as_attachment=True, download_name='iac_report.md'))
    response.headers['Content-Disposition'] = 'attachment; filename=iac_report.md'
    return response

if __name__ == '__main__':
    app.run(debug=True)
