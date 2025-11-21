import difflib

def generate_code_diff(iac_files, remediation):
    diffs = []
    for r in remediation:
        orig = next((f['content'] for f in iac_files if f['filename'] == r['file']), '')
        suggestion = r['suggestion']
        diff = '\n'.join(difflib.unified_diff(orig.splitlines(), suggestion.splitlines(), lineterm='', fromfile='original', tofile='suggested'))
        diffs.append({'file': r['file'], 'diff': diff or 'No diff available'})
    return diffs
