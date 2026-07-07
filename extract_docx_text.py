import zipfile
import os
import xml.etree.ElementTree as ET

files = ['HƯỚNG DẪN THỰC HIỆN BÀI TẬP LỚN.docx', 'Đề tài 5.docx']
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

for fn in files:
    print(f'\n===== FILE: {fn} =====')
    with zipfile.ZipFile(fn) as z:
        data = z.read('word/document.xml')
        root = ET.fromstring(data)
        paras = []
        for p in root.findall('.//w:p', ns):
            parts = []
            for t in p.findall('.//w:t', ns):
                if t.text:
                    parts.append(t.text)
            if parts:
                paras.append(''.join(parts))
        for i, line in enumerate(paras, 1):
            print(f'{i:03}: {line}')
