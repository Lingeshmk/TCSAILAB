import zipfile
import os

def parse_iac_zip(zip_path):
    extract_dir = zip_path + '_extracted'
    os.makedirs(extract_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
    iac_files = []
    for root, dirs, files in os.walk(extract_dir):
        for file in files:
            if file.endswith(('.tf', '.bicep', '.json', '.yaml', '.yml')):
                with open(os.path.join(root, file), 'r', encoding='utf-8') as f:
                    iac_files.append({'filename': file, 'content': f.read()})
    return iac_files
