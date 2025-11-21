import re

POLICY_RULES = [
    {
        'id': 'no_public_storage',
        'desc': 'No S3/RG/storage accounts with public access',
        'severity': 'high',
        'pattern': r'(public_access|acl\s*=\s*"public-read")',
    },
    {
        'id': 'encryption_enabled',
        'desc': 'Encryption must be enabled',
        'severity': 'high',
        'pattern': r'(encryption|kms_key_id)',
    },
    {
        'id': 'backup_policy',
        'desc': 'Backup or retention policies required',
        'severity': 'medium',
        'pattern': r'(backup|retention)',
    },
    {
        'id': 'no_open_firewall',
        'desc': 'No firewall open to 0.0.0.0/0',
        'severity': 'high',
        'pattern': r'(0\.0\.0\.0/0)',
    },
    {
        'id': 'tagging',
        'desc': 'Tagging requirements: owner, cost center, environment',
        'severity': 'medium',
        'pattern': r'(tags|owner|cost_center|environment)',
    },
    {
        'id': 'vm_sku_limit',
        'desc': 'VM SKU size limits for cost control',
        'severity': 'medium',
        'pattern': r'(sku|size)',
    },
    {
        'id': 'https_enforced',
        'desc': 'HTTPS enforced for all endpoints',
        'severity': 'high',
        'pattern': r'(https)',
    },
    {
        'id': 'logging_enabled',
        'desc': 'Logging enabled',
        'severity': 'medium',
        'pattern': r'(logging|log_analytics)',
    },
    {
        'id': 'no_plaintext_secrets',
        'desc': 'No plaintext secrets in variables',
        'severity': 'high',
        'pattern': r'(secret|password|key)',
    },
    {
        'id': 'orphaned_resources',
        'desc': 'Orphaned resources detection',
        'severity': 'low',
        'pattern': r'(resource)',
    },
]

def evaluate_policies(iac_files):
    issues = []
    for file in iac_files:
        for rule in POLICY_RULES:
            if re.search(rule['pattern'], file['content'], re.IGNORECASE):
                issues.append({
                    'file': file['filename'],
                    'rule_id': rule['id'],
                    'description': rule['desc'],
                    'severity': rule['severity'],
                })
    return issues
