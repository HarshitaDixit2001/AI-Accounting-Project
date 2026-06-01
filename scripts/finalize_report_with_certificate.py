from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
from pypdf import PdfReader
import re

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "NLP_Accounting_Automation_Project_Report_Expanded.docx"
OUT = ROOT / "docs" / "NLP_Accounting_Automation_Project_Report_Final.docx"
ASSETS = ROOT / "docs" / "report_assets"
CERT_PDF = Path(r"D:\PROJECT CERTIFICATE.pdf")
CERT_RAW = ASSETS / "certificate_page_extracted.jpg"
CERT_CROPPED = ASSETS / "certificate_page_for_report.jpg"

RUNNING_HEAD = "AI ACCOUNTING AUTOMATION SYSTEM"

REPLACEMENTS = {
    "[Your Name]": "Harshita Dixit",
    "[Your Full Name]": "Harshita Dixit",
    "[Your Enrollment Number]": "A9929724001884(el)",
    "[Course/Program Name]": "MCA in AI / ML",
    "[Your Course and Semester]": "MCA in AI / ML, Semester 4",
    "[Guide Name]": "Mr. Manoj Kumar",
    "[Guide’s Full Name]": "Mr. Manoj Kumar",
    "[Guide Designation]": "Senior Associate - Software Engineer B2 at Cognizant",
    "[Name of Student]": "Harshita Dixit",
    "[Name of the Degree along with the Field of Specialization]": "MCA in AI / ML",
    "Academic Year: 2025-2026": "Academic Year: July 2024 - July 2026",
}


def extract_certificate_image():
    reader = PdfReader(str(CERT_PDF))
    page = reader.pages[0]
    image_obj = page["/Resources"]["/XObject"]["/Img1"].get_object()
    CERT_RAW.write_bytes(image_obj.get_data())

    image = Image.open(CERT_RAW)
    width, height = image.size
    # Remove only the scanned running head/page number area. The certificate
    # title, body, signature, and stamp remain untouched.
    cropped = image.crop((0, 155, width, height - 35))
    cropped.save(CERT_CROPPED, quality=92)


def delete_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)


def replace_placeholders(doc):
    def replace_paragraph(paragraph):
        text = "".join(run.text for run in paragraph.runs)
        new_text = text
        for old, new in REPLACEMENTS.items():
            new_text = new_text.replace(old, new)
        if new_text != text:
            for run in paragraph.runs:
                run.text = ""
            if paragraph.runs:
                paragraph.runs[0].text = new_text
            else:
                paragraph.add_run(new_text)

    for paragraph in doc.paragraphs:
        replace_paragraph(paragraph)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    replace_paragraph(paragraph)


def insert_certificate(doc):
    paragraphs = doc.paragraphs
    cert_index = next(i for i, p in enumerate(paragraphs) if p.text.strip() == "CERTIFICATE")
    toc_index = next(i for i, p in enumerate(paragraphs) if p.text.strip() == "TABLE OF CONTENTS")

    cert_para = paragraphs[cert_index]
    # Insert the certificate image into the existing CERTIFICATE paragraph.
    cert_para.text = ""
    cert_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cert_para.add_run()
    run.add_picture(str(CERT_CROPPED), width=Inches(6.45))
    run.add_break(WD_BREAK.PAGE)

    # Remove the old typed certificate content between CERTIFICATE and TOC.
    # Recalculate each time because the paragraph list changes after deletion.
    for paragraph in list(doc.paragraphs[cert_index + 1:toc_index]):
        delete_paragraph(paragraph)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def format_document(doc):
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

        # Keep the same header on every page: running head left, page number right.
        section.different_first_page_header_footer = False
        header = section.header
        for paragraph in header.paragraphs:
            paragraph.clear()
        hp = header.paragraphs[0]
        hp.paragraph_format.tab_stops.clear_all()
        hp.paragraph_format.tab_stops.add_tab_stop(Inches(6.5))
        hp.add_run(RUNNING_HEAD + "\t")
        add_page_field(hp)
        for run in hp.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)

        # Remove footer page numbering because page number is required in header.
        for footer in [section.footer, section.first_page_footer, section.even_page_footer]:
            for paragraph in footer.paragraphs:
                paragraph.clear()

    # Global font and spacing.
    for paragraph in doc.paragraphs:
        paragraph.paragraph_format.line_spacing = 2
        for run in paragraph.runs:
            run.font.name = "Times New Roman"
            if run.font.size is None:
                run.font.size = Pt(12)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.line_spacing = 2
                    for run in paragraph.runs:
                        run.font.name = "Times New Roman"
                        if run.font.size is None:
                            run.font.size = Pt(12)

    # Title page font size should be 14 pt.
    for paragraph in doc.paragraphs:
        if paragraph.text.strip() == "ABSTRACT":
            break
        for run in paragraph.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(14)


def enforce_american_spellings(doc):
    spelling_map = {
        "programme": "program",
        "Programme": "Program",
        "centre": "center",
        "Centre": "Center",
        "analyse": "analyze",
        "Analyse": "Analyze",
        "analysed": "analyzed",
        "Analysed": "Analyzed",
        "organise": "organize",
        "Organise": "Organize",
        "organised": "organized",
        "Organised": "Organized",
        "summarise": "summarize",
        "Summarise": "Summarize",
        "summarised": "summarized",
        "Summarised": "Summarized",
        "behaviour": "behavior",
        "Behaviour": "Behavior",
    }

    def fix_paragraph(paragraph):
        text = "".join(run.text for run in paragraph.runs)
        new_text = text
        for old, new in spelling_map.items():
            new_text = re.sub(rf"\b{old}\b", new, new_text)
        if new_text != text:
            for run in paragraph.runs:
                run.text = ""
            if paragraph.runs:
                paragraph.runs[0].text = new_text
            else:
                paragraph.add_run(new_text)

    for paragraph in doc.paragraphs:
        fix_paragraph(paragraph)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    fix_paragraph(paragraph)


def word_count(doc):
    texts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                texts.append(cell.text)
    return len(re.findall(r"\b[\w’'-]+\b", "\n".join(texts)))


extract_certificate_image()
doc = Document(SRC)
replace_placeholders(doc)
insert_certificate(doc)
enforce_american_spellings(doc)
format_document(doc)
doc.save(OUT)

print(OUT)
print("words", word_count(Document(OUT)))
print("certificate_image", CERT_CROPPED)
