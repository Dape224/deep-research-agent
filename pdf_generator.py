import os
import re
from fpdf import FPDF

class ProfessionalReportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, "Autonomous AI Research & Synthesis Engine", border=0, ln=1, align="R")
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", border=0, align="C")

def generate_pdf_report(markdown_text: str, filename: str = "final_research_report.pdf") -> str:
    print(f"\n=== [PDF Engine] Compiling document layout: {filename} ===")
    
    pdf = ProfessionalReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_margins(15, 20, 15)
    
    total_printable_width = 180.0 
    lines = markdown_text.split("\n")
    
    in_table_of_contents = False
    
    for line in lines:
        raw_line = line.strip()
        
        if not raw_line or raw_line in [".", "-", "•", "--", "• --", ".-", "*", "* -"]:
            pdf.ln(4)
            continue
            
        is_h1 = raw_line.startswith("#") and not raw_line.startswith("##")
        is_h2 = raw_line.startswith("##") or raw_line.startswith("###")
        is_bullet = raw_line.startswith("*") or raw_line.startswith("-") or raw_line.startswith("•")
        

        clean_text = raw_line.replace("#", "").replace("**", "").replace("__", "").strip()
        clean_text = clean_text.replace("–", "-").replace("—", "-").replace("“", '"').replace("”", '"')
        clean_text = clean_text.replace("‘", "'").replace("’", "'").replace("⁻", "-").replace("⁺", "+")
        
        clean_text = re.sub(r'[^\x00-\x7F\x80-\xFF]', '', clean_text)
        clean_text = clean_text.replace("  ", " ").strip()
        
        if not clean_text:
            continue
            
        if pdf.get_y() > 250:
            pdf.add_page()
            
        if "TABLE OF CONTENTS" in clean_text.upper():
            in_table_of_contents = True
        elif is_h1 or is_h2:
            in_table_of_contents = False
            
        # 2. Render Headings
        if is_h1:
            pdf.set_font("Helvetica", "B", 16)
            pdf.set_text_color(20, 50, 90)
            pdf.ln(6)
            pdf.multi_cell(total_printable_width, 8, clean_text)
            pdf.ln(4)
            
        elif is_h2:
            pdf.set_font("Helvetica", "B", 12)
            pdf.set_text_color(40, 80, 120) 
            pdf.ln(4)
            pdf.multi_cell(total_printable_width, 6, clean_text)
            pdf.ln(2)
            
        elif is_bullet:
            clean_item = clean_text.lstrip("*-•").strip()
            
            if in_table_of_contents:
                pdf.set_font("Helvetica", "I", 10)
                pdf.set_text_color(50, 50, 50)
                pdf.cell(10, 6, "", border=0, ln=0) 
                pdf.multi_cell(total_printable_width - 10, 6, clean_item)
            else:
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(30, 30, 30)
                pdf.cell(8, 6, chr(149), border=0, ln=0, align="R")
                pdf.multi_cell(total_printable_width - 8, 6, clean_item)
            pdf.ln(1)
            
        else:
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(30, 30, 30)
            pdf.multi_cell(total_printable_width, 6, clean_text)

    output_path = os.path.abspath(filename)
    pdf.output(output_path)
    print(f"[PDF Engine] Document layout successfully compiled at: {output_path}")
    return output_path


