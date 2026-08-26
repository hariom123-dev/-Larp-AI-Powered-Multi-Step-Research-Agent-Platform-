import os
import re
from fpdf import FPDF

class MasterBlueprintPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 9)
        self.set_text_color(100, 100, 120)
        self.cell(0, 10, 'Larp AI - Master Architecture & Algorand x402 Integration Blueprint v2.5', 0, new_x="LMARGIN", new_y="NEXT", align='L')
        self.set_draw_color(200, 200, 220)
        self.line(10, 17, 200, 17)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(140, 140, 140)
        self.cell(0, 10, f'Confidential & Proprietary - Larp AI Platform - Page {self.page_no()}', 0, 0, 'C')

def clean_text(text):
    replacements = {
        '→': '-->',
        '◄': '<--',
        '▲': '^',
        '▼': 'v',
        '►': '>',
        '┌': '+',
        '┐': '+',
        '└': '+',
        '┘': '+',
        '│': '|',
        '─': '-',
        '═': '=',
        '⚠': '[!]',
        '✓': '[OK]',
        '👉': '->',
        '🔗': 'Link:',
        '🔬': '',
        '💳': '',
        '🤖': '',
        '🔍': '',
        '📋': '',
        '🛠️': '',
        '🎨': '',
        '🤝': '',
        '🚀': 'START:',
        '🛡️': '',
        '📦': '',
        '✅': '[OK]',
        '⚠️': '[WARN]',
        '•': '*',
        '✦': '*',
        '■': '*',
        '’': "'",
        '“': '"',
        '”': '"',
        '–': '-',
        '—': '--',
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text.encode('ascii', errors='ignore').decode('ascii')

def build_pdf_from_markdown(md_content, pdf_output_path):
    md_content = clean_text(md_content)
    pdf = MasterBlueprintPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()
    pdf.set_font("Helvetica", size=9.5)

    lines = md_content.split('\n')
    in_code_block = False
    in_table = False
    table_data = []

    for line in lines:
        stripped = line.strip()

        # Handle Code Blocks
        if stripped.startswith('```'):
            in_code_block = not in_code_block
            pdf.ln(2)
            continue

        if in_code_block:
            if not stripped:
                pdf.ln(3)
                continue
            pdf.set_font("Courier", size=8)
            pdf.set_text_color(40, 40, 50)
            pdf.set_left_margin(18)
            pdf.multi_cell(174, 4, line)
            pdf.set_left_margin(10)
            continue

        # Handle Tables
        if stripped.startswith('|') and stripped.endswith('|'):
            # Table row
            cols = [c.strip() for c in stripped.split('|')[1:-1]]
            if all(set(c).issubset({'-', ':', ' '}) for c in cols if c):
                # Separator line, skip
                continue
            table_data.append(cols)
            in_table = True
            continue
        elif in_table:
            # End of table, render it
            if table_data:
                pdf.ln(2)
                num_cols = max(len(row) for row in table_data)
                col_width = 180 / max(num_cols, 1)
                
                # Header row
                pdf.set_font("Helvetica", "B", 8.5)
                pdf.set_fill_color(230, 235, 245)
                pdf.set_text_color(20, 40, 80)
                
                for idx, row in enumerate(table_data):
                    if idx == 0:
                        pdf.set_font("Helvetica", "B", 8.5)
                        pdf.set_fill_color(220, 230, 245)
                    else:
                        pdf.set_font("Helvetica", "", 8)
                        pdf.set_fill_color(255, 255, 255) if idx % 2 == 0 else pdf.set_fill_color(248, 249, 252)
                    
                    for cell in row:
                        cell_clean = re.sub(r'\*\*(.*?)\*\*', r'\1', cell)
                        pdf.cell(col_width, 6, cell_clean[:45], border=1, fill=True)
                    pdf.ln(6)
                pdf.ln(3)
            table_data = []
            in_table = False

        # Blockquotes
        if stripped.startswith('>'):
            text = stripped.lstrip('> ').strip()
            if not text:
                pdf.ln(2)
                continue
            pdf.set_font("Helvetica", "I", size=9)
            pdf.set_text_color(70, 70, 90)
            pdf.set_left_margin(18)
            pdf.multi_cell(174, 4.5, text)
            pdf.set_left_margin(10)
            continue

        pdf.set_font("Helvetica", size=9.5)
        pdf.set_text_color(30, 30, 30)

        # Headings
        if stripped.startswith('# '):
            pdf.ln(6)
            pdf.set_font("Helvetica", "B", 18)
            pdf.set_text_color(15, 35, 85)
            pdf.multi_cell(180, 8, stripped[2:])
            pdf.set_draw_color(15, 35, 85)
            pdf.line(10, pdf.get_y() + 1, 200, pdf.get_y() + 1)
            pdf.ln(3)
        elif stripped.startswith('## '):
            pdf.ln(5)
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(25, 55, 115)
            pdf.multi_cell(180, 6.5, stripped[3:])
            pdf.ln(2)
        elif stripped.startswith('### '):
            pdf.ln(4)
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.set_text_color(35, 75, 135)
            pdf.multi_cell(180, 5.5, stripped[4:])
            pdf.ln(1)
        elif stripped.startswith('#### '):
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 9.5)
            pdf.set_text_color(50, 50, 60)
            pdf.multi_cell(180, 5, stripped[5:])
            pdf.ln(1)
        elif stripped.startswith('* ') or stripped.startswith('- '):
            bullet_text = stripped[2:].strip()
            if not bullet_text:
                continue
            pdf.set_left_margin(15)
            parts = re.split(r'\*\*(.*?)\*\*', bullet_text)
            pdf.set_font("Helvetica", size=9.5)
            pdf.write(4.5, "- ")
            for i, part in enumerate(parts):
                style = "B" if i % 2 == 1 else ""
                pdf.set_font("Helvetica", style, size=9.5)
                pdf.write(4.5, part)
            pdf.ln(5)
            pdf.set_left_margin(10)
        elif re.match(r'^\d+\.', stripped):
            match = re.match(r'^(\d+\.)\s*(.*)', stripped)
            num = match.group(1)
            rest = match.group(2).strip()
            if not rest:
                continue
            pdf.set_left_margin(15)
            parts = re.split(r'\*\*(.*?)\*\*', rest)
            pdf.set_font("Helvetica", "B", size=9.5)
            pdf.write(4.5, num + " ")
            for i, part in enumerate(parts):
                style = "B" if i % 2 == 1 else ""
                pdf.set_font("Helvetica", style, size=9.5)
                pdf.write(4.5, part)
            pdf.ln(5)
            pdf.set_left_margin(10)
        elif stripped == '---':
            pdf.ln(3)
            pdf.set_draw_color(210, 210, 220)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(3)
        elif stripped:
            parts = re.split(r'\*\*(.*?)\*\*', stripped)
            if len(parts) > 1:
                for i, part in enumerate(parts):
                    style = "B" if i % 2 == 1 else ""
                    pdf.set_font("Helvetica", style, size=9.5)
                    pdf.write(4.5, part)
                pdf.ln(5.5)
            else:
                pdf.multi_cell(180, 4.5, stripped)
                pdf.ln(2)
        else:
            pdf.ln(2)

    os.makedirs(os.path.dirname(pdf_output_path), exist_ok=True)
    pdf.output(pdf_output_path)
    print(f"Master Blueprint PDF successfully generated at: {pdf_output_path}")

if __name__ == '__main__':
    md = r"C:\Users\super\.gemini\antigravity\brain\0b15f8d9-2d86-46c7-9f47-f5dd212f9232\LarpAi_Master_Architecture_Algorand_x402_Blueprint.md"
    pdf = r"C:\Users\super\.gemini\antigravity\brain\0b15f8d9-2d86-46c7-9f47-f5dd212f9232\LarpAi_Master_Architecture_Algorand_x402_Blueprint.pdf"
    with open(md, 'r', encoding='utf-8') as f:
        content = f.read()
    build_pdf_from_markdown(content, pdf)
