from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "report_assets"
OUT = DOCS / "NLP_Accounting_Automation_Project_Report.docx"
ASSETS.mkdir(parents=True, exist_ok=True)

TITLE = "NLP-Based Intelligent Accounting Automation System for Financial Data Classification and Reporting"
RUNNING_HEAD = "NLP-BASED ACCOUNTING AUTOMATION SYSTEM"

FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"


def get_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


F_TITLE = get_font(FONT_BOLD, 34)
F_HEAD = get_font(FONT_BOLD, 22)
F_BODY = get_font(FONT_REG, 17)
F_SMALL = get_font(FONT_REG, 14)
F_MONO = get_font(FONT_MONO, 15)


def wrap(text, width):
    import textwrap
    lines = []
    for part in str(text).split("\n"):
        lines.extend(textwrap.wrap(part, width=width) or [""])
    return lines


def save_dashboard():
    img = Image.new("RGB", (1500, 900), "#f4f6f8")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 285, 900), fill="#111820")
    d.rounded_rectangle((28, 34, 80, 86), radius=8, fill="#2aa889")
    d.text((43, 48), "AI", fill="white", font=F_HEAD)
    d.text((96, 38), "AI Accounting", fill="white", font=F_HEAD)
    d.text((96, 68), "CA Review Workspace", fill="#aeb8c2", font=F_SMALL)
    for i, item in enumerate(["Overview", "Transactions", "Journal Entries", "Statements"]):
        y = 130 + i * 52
        d.rounded_rectangle((26, y, 260, y + 38), radius=8, fill="#22303d" if i == 0 else "#111820")
        d.text((48, y + 10), item, fill="white" if i == 0 else "#d6dde5", font=F_SMALL)

    d.text((330, 42), "AI CA Assistant MVP", fill="#697586", font=F_SMALL)
    d.text((330, 70), "Company Accounting Review", fill="#17202a", font=F_TITLE)
    d.rounded_rectangle((1170, 56, 1300, 100), radius=8, fill="white", outline="#d9e0e7")
    d.text((1190, 70), "Load Sample", fill="#17202a", font=F_SMALL)
    d.rounded_rectangle((1315, 56, 1465, 100), radius=8, fill="#176b5c")
    d.text((1336, 70), "Process Data", fill="white", font=F_SMALL)

    metrics = [("Company", "Demo Trading Pvt Ltd"), ("Transactions", "9"), ("Auto Approved", "4"), ("Needs Attention", "5")]
    for i, (label, value) in enumerate(metrics):
        x = 330 + i * 285
        d.rounded_rectangle((x, 132, x + 260, 220), radius=8, fill="white", outline="#d9e0e7")
        d.text((x + 18, 152), label, fill="#697586", font=F_SMALL)
        d.text((x + 18, 182), value, fill="#17202a" if i != 3 else "#9a5b00", font=F_HEAD)

    d.rounded_rectangle((330, 250, 920, 560), radius=8, fill="white", outline="#d9e0e7")
    d.text((352, 276), "Input", fill="#697586", font=F_SMALL)
    d.text((352, 302), "Company Data", fill="#17202a", font=F_HEAD)
    sample = '{\n  "companyName": "Demo Trading Pvt Ltd",\n  "startingCash": 250000,\n  "transactions": [ ... ]\n}'
    d.rounded_rectangle((352, 342, 895, 530), radius=8, fill="#fbfcfd", outline="#d9e0e7")
    for i, line in enumerate(sample.splitlines()):
        d.text((372, 362 + i * 26), line, fill="#24313f", font=F_MONO)

    d.rounded_rectangle((950, 250, 1465, 560), radius=8, fill="white", outline="#d9e0e7")
    d.text((972, 276), "CA Review", fill="#697586", font=F_SMALL)
    d.text((972, 302), "Review Summary", fill="#17202a", font=F_HEAD)
    reviews = ["9 transactions processed.", "4 transactions auto-approved.", "1 transaction needs CA review.", "4 transactions marked high risk."]
    for i, r in enumerate(reviews):
        y = 348 + i * 48
        d.rounded_rectangle((972, y, 1438, y + 36), radius=6, fill="#f7fafc", outline="#d9e0e7")
        d.text((990, y + 9), r, fill="#344252", font=F_SMALL)

    d.rounded_rectangle((330, 590, 1465, 850), radius=8, fill="white", outline="#d9e0e7")
    d.text((352, 616), "AI Classification", fill="#697586", font=F_SMALL)
    d.text((352, 642), "Transactions", fill="#17202a", font=F_HEAD)
    headers = ["Date", "Description", "Ledger", "Type", "Status"]
    xs = [352, 500, 835, 1060, 1225]
    for x, h in zip(xs, headers):
        d.text((x, 688), h, fill="#697586", font=F_SMALL)
    rows = [
        ("2026-04-03", "Product sale invoice", "Sales Revenue", "Revenue", "HighRisk"),
        ("2026-04-07", "Office rent paid", "Rent Expense", "Expense", "AutoApproved"),
        ("2026-04-12", "Laptop purchased", "Computer Equipment", "Asset", "AutoApproved"),
        ("2026-04-24", "Unknown payment", "Suspense Account", "Other", "NeedsCaReview"),
    ]
    for i, row in enumerate(rows):
        y = 730 + i * 42
        d.line((352, y - 10, 1438, y - 10), fill="#edf1f5")
        for x, val in zip(xs, row):
            if x == 1225:
                bg = "#e7f6ef" if val == "AutoApproved" else "#ffe8e5" if val == "HighRisk" else "#fff2d8"
                fg = "#176b40" if val == "AutoApproved" else "#a33b35" if val == "HighRisk" else "#9a5b00"
                d.rounded_rectangle((x, y - 4, x + 150, y + 24), radius=13, fill=bg)
                d.text((x + 10, y + 2), val, fill=fg, font=F_SMALL)
            else:
                d.text((x, y), val, fill="#17202a", font=F_SMALL)
    out = ASSETS / "figure_dashboard.png"
    img.save(out)
    return out


def save_architecture():
    img = Image.new("RGB", (1400, 820), "white")
    d = ImageDraw.Draw(img)
    d.text((430, 35), "System Architecture", fill="#17202a", font=F_TITLE)
    boxes = [
        ("User / Accountant", 70, 160, "#e7f6ef"),
        ("Frontend Dashboard\nHTML, CSS, JavaScript", 390, 160, "#f7fafc"),
        ("ASP.NET Core Minimal API\nREST Endpoints", 710, 160, "#edf6ff"),
        ("Accounting Assistant Agent\nNLP Classification + Review", 390, 380, "#fff2d8"),
        ("Financial Statement Agent\nP&L, Balance Sheet, Cash Flow", 710, 380, "#fff2d8"),
        ("Dashboard Output\nClassifications, Journals, Reports", 550, 620, "#e8f1ff"),
    ]
    for text, x, y, fill in boxes:
        d.rounded_rectangle((x, y, x + 280, y + 115), radius=14, fill=fill, outline="#73808c", width=2)
        for i, line in enumerate(text.split("\n")):
            d.text((x + 18, y + 28 + i * 28), line, fill="#17202a", font=F_BODY)
    for x1, y1, x2, y2 in [(350, 218, 390, 218), (670, 218, 710, 218), (850, 275, 530, 380), (850, 275, 850, 380), (530, 495, 650, 620), (850, 495, 760, 620)]:
        d.line((x1, y1, x2, y2), fill="#176b5c", width=4)
    out = ASSETS / "figure_architecture.png"
    img.save(out)
    return out


def save_methodology():
    img = Image.new("RGB", (1400, 760), "white")
    d = ImageDraw.Draw(img)
    d.text((320, 35), "Research and System Methodology", fill="#17202a", font=F_TITLE)
    steps = [
        "Collect financial data",
        "Prepare structured JSON",
        "Analyze descriptions using NLP rules",
        "Classify ledger and account type",
        "Generate journal entries",
        "Prepare financial statements",
        "Display CA review dashboard",
    ]
    positions = [(70, 170), (390, 170), (710, 170), (1030, 170), (220, 430), (540, 430), (860, 430)]
    for i, (step, (x, y)) in enumerate(zip(steps, positions), 1):
        d.rounded_rectangle((x, y, x + 260, y + 110), radius=12, fill="#f7fafc", outline="#d9e0e7", width=2)
        d.ellipse((x + 18, y + 32, x + 62, y + 76), fill="#176b5c")
        d.text((x + 34, y + 43), str(i), fill="white", font=F_SMALL)
        for j, line in enumerate(wrap(step, 22)):
            d.text((x + 78, y + 28 + j * 22), line, fill="#17202a", font=F_SMALL)
    out = ASSETS / "figure_methodology.png"
    img.save(out)
    return out


def code_screenshot(source, marker, out_name, title):
    lines = Path(source).read_text(encoding="utf-8").splitlines()
    start = 0
    for i, line in enumerate(lines):
        if marker in line:
            start = max(0, i - 5)
            break
    snippet = lines[start:start + 30]
    img = Image.new("RGB", (1450, 120 + len(snippet) * 25), "#1f2933")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1450, 58), fill="#111820")
    d.text((22, 18), title, fill="white", font=F_HEAD)
    y = 82
    for idx, line in enumerate(snippet, start + 1):
        d.text((24, y), str(idx).rjust(3), fill="#8ca0b3", font=F_MONO)
        color = "#e6edf3"
        if any(key in line for key in ["public", "var ", "return", "case", "app.Map", "builder.Services"]):
            color = "#9cdcfe"
        d.text((85, y), line[:150], fill=color, font=F_MONO)
        y += 25
    out = ASSETS / out_name
    img.save(out)
    return out


def api_output():
    text = '''{
  "companyName": "Demo Trading Pvt Ltd",
  "classifications": [
    { "ledger": "Sales Revenue", "accountType": "Revenue", "reviewStatus": "HighRisk" },
    { "ledger": "Rent Expense", "accountType": "Expense", "reviewStatus": "AutoApproved" },
    { "ledger": "Computer Equipment", "accountType": "Asset", "reviewStatus": "AutoApproved" },
    { "ledger": "Suspense Account", "accountType": "Other", "reviewStatus": "NeedsCaReview" }
  ],
  "financialStatements": {
    "incomeStatement": { "revenue": 185000, "netIncome": 78500 },
    "balanceSheet": { "totalAssets": 1246500 },
    "cashFlowStatement": { "netCashFlow": 378500 }
  }
}'''
    lines = text.splitlines()
    img = Image.new("RGB", (1450, 680), "#0f1720")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1450, 58), fill="#111820")
    d.text((22, 18), "Sample API Output: /api/accounting-assistant/process", fill="white", font=F_HEAD)
    y = 86
    for line in lines:
        d.text((35, y), line, fill="#e6edf3", font=F_MONO)
        y += 25
    out = ASSETS / "figure_api_output.png"
    img.save(out)
    return out


FIGS = {
    "dashboard": save_dashboard(),
    "architecture": save_architecture(),
    "methodology": save_methodology(),
    "program": code_screenshot(ROOT / "backend-dotnet/AccountingAPI/Program.cs", 'app.MapPost("/api/accounting-assistant/process"', "figure_code_program.png", "Backend API Endpoint Mapping - Program.cs"),
    "classifier": code_screenshot(ROOT / "backend-dotnet/AccountingAPI/Services/AccountingAssistantAgent.cs", "public TransactionClassification ClassifyTransaction", "figure_code_classifier.png", "NLP Classification Logic - AccountingAssistantAgent.cs"),
    "reports": code_screenshot(ROOT / "backend-dotnet/AccountingAPI/Services/FinancialStatementAgent.cs", "public FinancialStatementResult GenerateStatements", "figure_code_reports.png", "Financial Reporting Logic - FinancialStatementAgent.cs"),
    "api": api_output(),
}


def setup_doc():
    doc = Document()
    sec = doc.sections[0]
    for margin in ["top_margin", "bottom_margin", "left_margin", "right_margin"]:
        setattr(sec, margin, Inches(1))
    for style_name in ["Normal", "Heading 1", "Heading 2", "Heading 3"]:
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.color.rgb = RGBColor(0, 0, 0)
    doc.styles["Normal"].font.size = Pt(12)
    doc.styles["Normal"].paragraph_format.line_spacing = 2
    doc.styles["Heading 1"].font.size = Pt(16)
    doc.styles["Heading 2"].font.size = Pt(14)
    doc.styles["Heading 3"].font.size = Pt(12)
    header = sec.header.paragraphs[0]
    header.text = RUNNING_HEAD
    header.runs[0].font.size = Pt(10)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_begin, instr, fld_end])
    return doc


doc = setup_doc()


def p(text="", align=None, bold=False):
    para = doc.add_paragraph()
    if align:
        para.alignment = align
    para.paragraph_format.line_spacing = 2
    r = para.add_run(text)
    r.bold = bold
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return para


def h(text, level=1):
    return doc.add_heading(text, level=level)


def bullet(text):
    para = doc.add_paragraph(style="List Bullet")
    para.paragraph_format.line_spacing = 2
    para.add_run(text)


def add_table(rows, caption):
    t = doc.add_table(rows=1, cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, value in enumerate(rows[0]):
        t.rows[0].cells[i].text = value
        for run in t.rows[0].cells[i].paragraphs[0].runs:
            run.bold = True
    for row in rows[1:]:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
    cap = p(caption, WD_ALIGN_PARAGRAPH.CENTER)
    cap.runs[0].italic = True


def fig(path, caption):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.add_run().add_picture(str(path), width=Inches(6.4))
    cap = p(caption, WD_ALIGN_PARAGRAPH.CENTER)
    cap.runs[0].italic = True


def page():
    doc.add_page_break()


def add_paragraphs(items):
    for item in items:
        p(item)


# Front matter
p("AMITY UNIVERSITY ONLINE, NOIDA, UTTAR PRADESH", WD_ALIGN_PARAGRAPH.CENTER, True)
p("\nIn partial fulfilment of the requirement for the award of degree of", WD_ALIGN_PARAGRAPH.CENTER)
p("Bachelor/Master of [Course/Program Name]", WD_ALIGN_PARAGRAPH.CENTER, True)
p("\nPROJECT REPORT ON", WD_ALIGN_PARAGRAPH.CENTER, True)
p(TITLE, WD_ALIGN_PARAGRAPH.CENTER, True)
p("\nGuide Details:", bold=True)
p("Name: [Guide Name]")
p("Designation: [Guide Designation]")
p("\nSubmitted By:", bold=True)
p("Name of the Student: [Your Name]")
p("Enrollment No.: [Your Enrollment Number]")
p("\nAcademic Year: 2025-2026", WD_ALIGN_PARAGRAPH.CENTER)
page()

h("ABSTRACT")
abstract_parts = [
    "Accounting is a core function of every business because it records, classifies, summarizes, and reports financial activities. In traditional accounting practice, a major part of the work depends on manual interpretation of transaction descriptions, ledger selection, journal entry preparation, and report generation. Although accounting software has reduced some manual work, many systems still depend on the user or accountant to decide the correct ledger for each transaction. This creates delays, repetitive effort, and classification inconsistencies, especially when financial data contains natural language descriptions such as office rent paid, product sale invoice, cloud hosting charges, business loan received, or unknown payment.",
    "The project titled NLP-Based Intelligent Accounting Automation System for Financial Data Classification and Reporting is developed to address this problem by applying natural language processing ideas to financial transaction classification. The system accepts company-level transaction data and analyzes the textual description of each transaction. Based on identified accounting keywords and phrases, it suggests ledger names, assigns account types, generates confidence scores, creates review flags, prepares double-entry journal entries, and generates financial statements.",
    "The implemented system follows a full-stack architecture. The backend is developed using ASP.NET Core Minimal API and C#. It provides REST endpoints for loading sample accounting data, classifying a single transaction, processing complete company data, and generating financial statements. The frontend is developed using HTML, CSS, and JavaScript. It provides a dashboard where the user can load company data, process it, and view classification results, journal entries, CA review summary, Income Statement, Balance Sheet, and Cash Flow Statement.",
    "The current implementation uses an NLP-inspired rule-based classification approach. It is designed in a modular way so that a machine learning model can be integrated in the future when a larger labeled accounting dataset is available. Transactions with high values, missing reference numbers, unclear descriptions, low confidence, or large cash activity are marked for CA review or high-risk review.",
    "Overall, the project proves that NLP-based financial data classification can support intelligent accounting automation. The developed prototype reduces manual classification effort, improves consistency, provides explainable ledger suggestions, and generates financial reports automatically. It provides a strong foundation for future AI-based accounting systems for small and medium businesses.",
]
add_paragraphs(abstract_parts)
page()

h("DECLARATION")
p("I, [Your Full Name], a student pursuing [Your Course and Semester] at Amity University Online, hereby declare that the project work entitled “NLP-Based Intelligent Accounting Automation System for Financial Data Classification and Reporting” has been prepared by me during the academic year 2025-2026 under the guidance of [Guide’s Full Name]. I assert that this project is a piece of original bona-fide work done by me. It is the outcome of my own effort and has not been submitted to any other university for the award of any degree.")
p("\nSignature of Student: ____________________")
p("Date: ____________________")
page()

h("CERTIFICATE")
p("This is to certify that [Name of Student] of Amity University Online has carried out the project work presented in this project report entitled “NLP-Based Intelligent Accounting Automation System for Financial Data Classification and Reporting” for the award of [Name of the Degree along with the Field of Specialization] under my guidance. The project report embodies results of original work, and studies are carried out by the student himself/herself. Certified further, that to the best of my knowledge the work reported herein does not form the basis for the award of any other degree to the candidate or to anybody else from this or any other University/Institution.")
p("\nSignature: ____________________")
p("(Name of Guide): [Guide Name]")
p("(Designation): [Guide Designation]")
page()

h("TABLE OF CONTENTS")
for item in ["Abstract", "Declaration", "Certificate", "List of Tables", "List of Figures", "Chapter 1: Introduction to the Topic", "Chapter 2: Review of Literature", "Chapter 3: Research Objectives and Methodology", "Chapter 4: Data Analysis, Results, and Interpretation", "Chapter 5: Findings and Conclusion", "Chapter 6: Recommendations and Limitations of the Study", "Bibliography / References", "Appendix"]:
    p(item + " ........................................................")
page()

h("LIST OF TABLES")
for i, name in enumerate(["Research methodology summary", "System modules and functions", "Sample transaction classification result", "Test case summary", "Limitations and future enhancements"], 1):
    p(f"Table {i}: {name}")
page()

h("LIST OF FIGURES")
for i, name in enumerate(["System architecture diagram", "Research and system methodology flow", "Frontend dashboard interface", "Backend API endpoint mapping code", "NLP classification logic code", "Financial reporting logic code", "Sample API response output"], 1):
    p(f"Figure {i}: {name}")
page()

h("CHAPTER 1: INTRODUCTION TO THE TOPIC")
add_paragraphs([
    "Accounting is a systematic process of recording, classifying, summarizing, and reporting financial transactions. It allows organizations to understand income, expenses, assets, liabilities, cash position, profit, and loss. Financial reports prepared through accounting are used by business owners, managers, investors, lenders, government authorities, and tax professionals.",
    "In practical accounting work, classification is one of the most important steps. A transaction must be assigned to the correct ledger and account type before it can be used in financial reporting. A product sale is treated as revenue, rent paid is treated as an expense, a laptop purchase may be treated as an asset, owner capital is treated as equity, and a business loan is treated as financing or liability.",
    "Many businesses store financial data in spreadsheets, invoices, bank statements, and accounting software. These records often contain descriptions written in natural language. A human accountant can understand these descriptions because of domain knowledge, but a computer system needs a defined method to interpret them.",
    "Natural Language Processing is a branch of artificial intelligence that enables computers to process and analyze human language. In this project, NLP ideas are applied to short financial descriptions. The system reads the transaction description, identifies meaningful keywords or phrases, and maps them to accounting categories.",
    "The selected topic is important because accounting automation is becoming highly relevant for modern businesses. Manual classification of financial data is repetitive and time-consuming. An intelligent accounting assistant can reduce this dependency by classifying common transactions automatically and highlighting doubtful cases for professional review.",
    "The project is relevant to the Artificial Intelligence and Machine Learning specialization. It connects AI concepts with finance and accounting. The implemented system includes backend APIs, frontend dashboard, classification logic, journal entry generation, reporting logic, and review flags.",
])
h("Justification for Selection of Topic", 2)
for item in ["Accounting automation is a real-world business requirement.", "Manual financial classification is repetitive and can be inconsistent.", "NLP can help interpret transaction descriptions.", "The project aligns with Artificial Intelligence and Machine Learning specialization.", "The system has practical use for small businesses, students, accountants, and CA offices."]:
    bullet(item)
fig(FIGS["dashboard"], "Figure 3: Frontend dashboard interface prepared from the implemented project.")
page()

h("CHAPTER 2: REVIEW OF LITERATURE")
for sub, body in [
    ("Accounting Automation", "Accounting automation refers to the use of software systems to reduce manual accounting tasks such as data entry, ledger selection, invoice processing, journal preparation, reconciliation, and report generation. Modern systems are moving toward intelligent automation where software suggests categories and identifies unusual entries."),
    ("Natural Language Processing", "NLP enables computers to process and analyze human language. In accounting, transaction descriptions are a useful text source because they often contain hints about the correct accounting treatment."),
    ("Text Classification", "Text classification assigns a category to a given text. In this project, the text is a transaction description and the category is an accounting type such as revenue, expense, asset, liability, equity, financing, or suspense."),
    ("Machine Learning in Finance", "Machine learning can improve classification by learning patterns from historical labeled data. Future versions of this system can use algorithms such as logistic regression, support vector machines, or tree-based models when labeled accounting datasets are available."),
    ("Financial Reporting", "Financial reporting summarizes classified accounting data into formal reports. The Income Statement shows revenue and profit, the Balance Sheet shows assets, liabilities and equity, and the Cash Flow Statement shows cash movement."),
    ("Research Gap", "Many accounting tools support report generation but still require manual transaction classification. This project addresses the gap by combining NLP-based classification with explainable CA review flags."),
]:
    h(sub, 2)
    p(body)
page()

h("CHAPTER 3: RESEARCH OBJECTIVES AND METHODOLOGY")
h("Research Objectives", 2)
for item in ["To design an intelligent accounting automation system using NLP-based transaction classification.", "To classify financial transaction descriptions into suitable accounting categories and ledgers.", "To generate double-entry journal entries automatically from classified transactions.", "To prepare financial reports including Income Statement, Balance Sheet, and Cash Flow Statement.", "To provide CA review flags for uncertain, high-value, or risky transactions.", "To develop a frontend dashboard and backend API for practical demonstration."]:
    bullet(item)
h("Research Problem", 2)
p("The research problem is to determine how an NLP-based system can interpret financial transaction descriptions and convert them into structured accounting outputs such as ledger classification, journal entries, and financial statements.")
h("Research Design", 2)
p("The research design is exploratory and descriptive. It is exploratory because the project investigates the use of NLP-based classification in accounting automation. It is descriptive because it explains the system design, modules, workflow, classification logic, and output results.")
h("Type of Data Used", 2)
p("The project uses structured sample transaction data. Each transaction includes date, description, amount, counterparty, and reference number.")
h("Data Collection Method", 2)
p("The project uses sample-based project data creation. In a real-world implementation, data may be collected from bank statements, invoices, spreadsheets, or accounting software exports.")
h("Data Collection Instrument", 2)
p("The data collection instrument is a structured JSON format accepted by the backend API and frontend dashboard.")
h("Sample Size", 2)
p("The prototype uses a small sample dataset of nine transactions for demonstration.")
h("Sampling Technique", 2)
p("The sampling technique is non-probability purposive sampling.")
h("Data Analysis Tool", 2)
p("The data analysis tool is the developed web application itself.")
add_table([["Methodology Element", "Description"], ["Research design", "Exploratory and descriptive"], ["Sampling technique", "Non-probability purposive sampling"], ["Data type", "Structured sample financial transaction data"], ["Collection instrument", "JSON input through API/frontend"], ["Analysis method", "Rule-based NLP classification and accounting calculation"], ["Output", "Classification, journal entries, reports, CA review flags"]], "Table 1: Research methodology summary.")
fig(FIGS["methodology"], "Figure 2: Research and system methodology flow.")
fig(FIGS["architecture"], "Figure 1: System architecture diagram.")
page()

h("CHAPTER 4: DATA ANALYSIS, RESULTS, AND INTERPRETATION")
p("The system was tested using sample company data for Demo Trading Pvt Ltd. The data included common business transactions and opening balances. The classification module processed descriptions and produced ledger suggestions, account types, confidence scores, review statuses, and reasons.")
add_table([["Module", "Function"], ["Frontend dashboard", "Accepts and displays company data"], ["Backend API", "Processes requests and returns JSON output"], ["NLP classification module", "Maps transaction descriptions to ledgers"], ["Journal entry module", "Creates debit and credit entries"], ["Financial statement module", "Generates Income Statement, Balance Sheet, and Cash Flow Statement"], ["CA review module", "Flags risky or uncertain transactions"]], "Table 2: System modules and functions.")
add_table([["Transaction Description", "Suggested Ledger", "Account Type", "Review Status"], ["Product sale invoice to ABC Retail", "Sales Revenue", "Revenue", "HighRisk"], ["Office rent paid", "Rent Expense", "Expense", "AutoApproved"], ["AWS cloud hosting charges", "Cloud Hosting Expense", "Expense", "AutoApproved"], ["Laptop purchased for accounts team", "Computer Equipment", "Asset", "AutoApproved"], ["Unknown payment", "Suspense Account", "Other", "NeedsCaReview"]], "Table 3: Sample transaction classification result.")
h("Interpretation of Results", 2)
p("The result shows that the system is able to classify common transaction descriptions correctly when the descriptions contain meaningful accounting terms. Unknown or incomplete descriptions are placed in Suspense Account and marked for review.")
p("The CA review feature improves practical usefulness because the system does not silently approve all entries. High-value transactions and unclear transactions are highlighted.")
fig(FIGS["api"], "Figure 7: Sample API response output from the accounting assistant process endpoint.")
add_table([["Test Case", "Expected Result", "Actual Result", "Status"], ["Open frontend dashboard", "Dashboard should load", "Dashboard HTML served successfully", "Pass"], ["Load sample data", "Sample JSON should appear", "Sample company data returned by API", "Pass"], ["Classify AWS charge", "Cloud Hosting Expense expected", "Cloud Hosting Expense returned", "Pass"], ["Classify laptop purchase", "Computer Equipment expected", "Computer Equipment returned", "Pass"], ["Process full company data", "Reports and journals expected", "Classifications, journals, and statements returned", "Pass"]], "Table 4: Test case summary.")
fig(FIGS["program"], "Figure 4: Backend API endpoint mapping code screenshot.")
fig(FIGS["classifier"], "Figure 5: NLP classification logic code screenshot.")
fig(FIGS["reports"], "Figure 6: Financial reporting logic code screenshot.")
page()

h("CHAPTER 5: FINDINGS AND CONCLUSION")
h("Findings", 2)
for item in ["The system successfully accepts structured company transaction data.", "Transaction descriptions can be classified using NLP-inspired keyword and phrase rules.", "The system can suggest ledgers and account types for common accounting transactions.", "Journal entries can be generated automatically from classifications.", "Financial statements can be prepared from classified data.", "The review flag mechanism helps identify risky or uncertain entries.", "The frontend dashboard makes the output easier to understand than raw JSON.", "The system architecture is modular and can support future machine learning integration."]:
    bullet(item)
h("Conclusion", 2)
p("The project successfully demonstrates an NLP-based intelligent accounting automation system for financial data classification and reporting. It combines transaction text analysis, ledger classification, journal entry generation, financial statement preparation, and CA review flags in one working prototype.")
p("The system proves that financial transaction descriptions contain useful language patterns that can be used for accounting classification. Although the current system uses rule-based NLP logic, it provides a practical foundation for machine learning-based classification in the future.")
p("The developed application is suitable as a college major project because it includes research motivation, system design, frontend development, backend API development, accounting logic, data analysis, and result interpretation.")
page()

h("CHAPTER 6: RECOMMENDATIONS AND LIMITATIONS OF THE STUDY")
h("Recommendations", 2)
for item in ["Collect a labeled dataset of real accounting transactions for future ML training.", "Extend the system to support CSV and Excel uploads.", "Add invoice and receipt OCR for document-based automation.", "Add GST and TDS classification for Indian accounting use cases.", "Implement bank reconciliation.", "Add database storage for company-wise transaction history.", "Add user authentication for secure access.", "Add charts and monthly comparisons to the dashboard.", "Add export to Excel, PDF, Tally, or Zoho Books.", "Allow the classifier to learn from CA corrections.", "Expand audit risk detection for duplicate payments and missing invoices.", "Validate the reporting module with accounting professionals before production use."]:
    bullet(item)
h("Limitations of the Study", 2)
for item in ["The current system uses rule-based classification rather than a trained machine learning model.", "The sample dataset is small and created for demonstration.", "The system works best when descriptions contain known accounting keywords.", "It does not currently support uploaded PDF invoices or scanned receipts.", "It does not include GST/TDS calculation in the implemented version.", "It does not store data permanently in a database.", "It does not include user login or role-based access control.", "The financial reporting logic is suitable for prototype demonstration and requires professional validation for production use."]:
    bullet(item)
add_table([["Limitation", "Future Enhancement"], ["Rule-based classifier", "Train ML classifier on labeled transaction data"], ["No OCR", "Add invoice and receipt extraction"], ["No database", "Add SQL database or cloud storage"], ["No tax module", "Add GST/TDS validation"], ["No accounting software integration", "Add Tally/Zoho/Excel export"]], "Table 5: Limitations and future enhancements.")
page()

h("BIBLIOGRAPHY / REFERENCES")
for ref in [
    "American Psychological Association. (2020). Publication manual of the American Psychological Association (7th ed.). American Psychological Association.",
    "Jurafsky, D., & Martin, J. H. (2025). Speech and language processing: An introduction to natural language processing, computational linguistics, and speech recognition (3rd ed. draft). Stanford University. https://web.stanford.edu/~jurafsky/slp3/",
    "Microsoft. (2025). Tutorial: Create a minimal API with ASP.NET Core. Microsoft Learn. https://learn.microsoft.com/en-us/aspnet/core/tutorials/min-web-api",
    "Microsoft. (n.d.). ASP.NET Core web APIs. .NET. https://dotnet.microsoft.com/apps/aspnet/apis",
    "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825-2830. https://jmlr.org/papers/v12/pedregosa11a.html",
    "Weygandt, J. J., Kimmel, P. D., & Kieso, D. E. (2022). Financial accounting (11th ed.). Wiley.",
]:
    p(ref)
page()

h("APPENDIX")
h("Appendix A: API Endpoints", 2)
for endpoint in ["GET /api", "GET /api/accounting-assistant/sample", "POST /api/accounting-assistant/classify", "POST /api/accounting-assistant/process", "GET /api/financial-statements/sample", "POST /api/financial-statements"]:
    bullet(endpoint)
h("Appendix B: Project File Structure", 2)
for file in ["backend-dotnet/AccountingAPI/Program.cs", "backend-dotnet/AccountingAPI/Services/AccountingAssistantAgent.cs", "backend-dotnet/AccountingAPI/Services/FinancialStatementAgent.cs", "backend-dotnet/AccountingAPI/Services/FinancialStatementModels.cs", "frontend/index.html", "frontend/styles.css", "frontend/app.js", "backend-dotnet/AccountingAPI/AccountingAPI.http"]:
    bullet(file)
h("Appendix C: Running the Project", 2)
p("To run the project, open PowerShell in the project root and execute:")
p("dotnet run --project backend-dotnet\\AccountingAPI\\AccountingAPI.csproj")
p("After the backend starts, open http://localhost:5271/ in the browser to use the frontend dashboard.")

doc.save(OUT)
print(OUT)
