from flask import render_template

def generate_report_json(run_id, issues, remediation, diffs):
    return {
        'runId': run_id,
        'issues': issues,
        'remediation': remediation,
        'diffs': diffs
    }

def generate_report_html(run_id, issues, remediation, diffs):
    # For demo, just render a simple HTML string
    html = f"<h2>Report for {run_id}</h2>"
    html += "<h3>Issues</h3><ul>"
    for issue in issues:
        html += f"<li>{issue['file']}: {issue['description']} ({issue['severity']})</li>"
    html += "</ul><h3>Remediation</h3><ul>"
    for r in remediation:
        html += f"<li>{r['file']}: {r['suggestion']}</li>"
    html += "</ul><h3>Code Diffs</h3><ul>"
    for d in diffs:
        html += f"<li>{d['file']}: {d['diff']}</li>"
    html += "</ul>"
    return html
