import pdfplumber
import os
def extract_text_from_pdf(pdf_path,output_path):
    with pdfplumber.open(pdf_path) as pdf:
        full_text = ''
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text += text + '\n'

    with open(output_path,'w',encoding='utf-8') as f:
        f.write(full_text)
    print(f"Text successfully extracted to {output_path}")

pdf_path = 'data\\Constitution of India.pdf'
output_path = 'data\\constitution_text.txt'

if __name__ == "__main__":
    if not os.path.exists("data"):
        os.makedirs("data")
    extract_text_from_pdf(pdf_path, output_path)
