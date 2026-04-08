import pypdf
import glob

files = glob.glob('*.pdf')
for f in files:
    print("Reading", f)
    reader = pypdf.PdfReader(f)
    text = []
    for page in reader.pages:
        text.append(page.extract_text())
    with open('pdf_output.txt', 'w', encoding='utf-8') as out:
        out.write('\n'.join(text))
    print("Done")
