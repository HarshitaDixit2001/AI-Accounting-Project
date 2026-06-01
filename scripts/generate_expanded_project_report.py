from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import re

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "report_assets"
OUT = DOCS / "NLP_Accounting_Automation_Project_Report_Expanded.docx"
TITLE = "NLP-Based Intelligent Accounting Automation System for Financial Data Classification and Reporting"
RUNNING_HEAD = "NLP-BASED ACCOUNTING AUTOMATION SYSTEM"


def count_words_docx(path: Path) -> int:
    doc = Document(path)
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return len(re.findall(r"\b[\w’'-]+\b", "\n".join(parts)))


def configure(doc: Document):
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    for style_name in ["Normal", "Heading 1", "Heading 2", "Heading 3"]:
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.color.rgb = RGBColor(0, 0, 0)
    doc.styles["Normal"].font.size = Pt(12)
    doc.styles["Normal"].paragraph_format.line_spacing = 2
    doc.styles["Normal"].paragraph_format.space_after = Pt(6)
    doc.styles["Heading 1"].font.size = Pt(16)
    doc.styles["Heading 1"].font.bold = True
    doc.styles["Heading 2"].font.size = Pt(14)
    doc.styles["Heading 2"].font.bold = True
    doc.styles["Heading 3"].font.size = Pt(12)
    doc.styles["Heading 3"].font.bold = True
    header = section.header.paragraphs[0]
    header.text = RUNNING_HEAD
    header.runs[0].font.name = "Times New Roman"
    header.runs[0].font.size = Pt(10)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.text = "PAGE"
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    run._r.extend([b, instr, e])


doc = Document()
configure(doc)


def p(text="", align=None, bold=False):
    para = doc.add_paragraph()
    para.paragraph_format.line_spacing = 2
    if align:
        para.alignment = align
    run = para.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.bold = bold
    return para


def h(text, level=1):
    return doc.add_heading(text, level=level)


def bullet(text):
    para = doc.add_paragraph(style="List Bullet")
    para.paragraph_format.line_spacing = 2
    para.add_run(text)


def num(text):
    para = doc.add_paragraph(style="List Number")
    para.paragraph_format.line_spacing = 2
    para.add_run(text)


def page():
    doc.add_page_break()


def add_table(rows, caption):
    table = doc.add_table(rows=1, cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, value in enumerate(rows[0]):
        table.rows[0].cells[i].text = str(value)
        for run in table.rows[0].cells[i].paragraphs[0].runs:
            run.bold = True
    for row in rows[1:]:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
    cap = p(caption, WD_ALIGN_PARAGRAPH.CENTER)
    cap.runs[0].italic = True
    return table


def fig(name, caption):
    path = ASSETS / name
    if path.exists():
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.add_run().add_picture(str(path), width=Inches(6.4))
        cap = p(caption, WD_ALIGN_PARAGRAPH.CENTER)
        cap.runs[0].italic = True


def paragraph_pack(topic, domain, project_detail, practical_value):
    return [
        f"{topic} is an important part of this study because it connects the accounting problem with the technical design of the proposed system. In the selected project, {domain} is not treated as an isolated theory but as a working requirement that affects how financial data is accepted, interpreted, classified, and reported. The project therefore looks at accounting data as both business information and computational input. This approach is useful because a transaction description such as rent paid, product sale, laptop purchased, or loan received contains language clues that can guide automated classification when the system is designed carefully.",
        f"In the implemented system, {project_detail}. This makes the project more practical than a simple static report generator. The backend receives structured company data, the classification module studies the text description, and the reporting module converts the output into accounting summaries. The project also gives attention to the fact that accounting decisions must be explainable. For that reason, the system does not only return a ledger name; it also returns a reason, a confidence score, and a review status.",
        f"The practical value of {topic.lower()} can be seen in the way the dashboard presents results to the user. {practical_value}. This supports the main purpose of the project, which is to reduce repetitive accounting effort while keeping important review decisions visible. In an academic context, this also demonstrates how artificial intelligence concepts can be converted into a usable software application instead of remaining only as theoretical discussion.",
    ]


def add_pack(topic, domain, detail, value):
    h(topic, 2)
    for text in paragraph_pack(topic, domain, detail, value):
        p(text)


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
abstract_paras = [
    "Accounting is one of the most important functions of every business organization because it records, classifies, summarizes, and reports financial activities. In a traditional accounting environment, a large amount of work depends on manual interpretation of transaction descriptions, ledger selection, journal entry preparation, and financial report generation. Even when accounting software is used, many users still need to decide whether a transaction is revenue, expense, asset, liability, equity, cost of goods sold, or financing. This manual dependency creates delays and classification errors, especially when the number of transactions increases or when descriptions are incomplete.",
    "The project titled NLP-Based Intelligent Accounting Automation System for Financial Data Classification and Reporting is developed to address this issue by applying natural language processing ideas to transaction classification. The system accepts financial transaction data of a company and analyzes the text written in the transaction description. On the basis of recognized accounting terms and phrases, it suggests suitable ledgers, assigns account types, generates confidence scores, creates journal entries, identifies entries requiring CA review, and prepares financial statements. The reports generated by the system include Income Statement, Balance Sheet, and Cash Flow Statement.",
    "The project follows a full-stack implementation approach. The backend is developed using ASP.NET Core Minimal API and C#. It contains service classes for accounting assistance, transaction classification, journal generation, and financial statement preparation. The frontend is developed using HTML, CSS, and JavaScript. It provides a dashboard where the user can load sample company data, process it, and review the generated classifications, journal entries, financial statements, and review summary. The frontend communicates with the backend through REST API endpoints.",
    "The present implementation uses an NLP-inspired rule-based classification method. It searches for meaningful accounting keywords and phrases in transaction descriptions. For example, a description containing sale is classified as Sales Revenue, rent is classified as Rent Expense, cloud hosting charges are classified as Cloud Hosting Expense, owner capital is classified as Owner Capital, and laptop purchased is classified as Computer Equipment. If the system cannot confidently classify a transaction, it places the entry in Suspense Account and marks it for review.",
    "A key feature of the project is the CA review mechanism. Accounting automation should not hide uncertain decisions from the user. Therefore, the system marks transactions as AutoApproved, NeedsCaReview, or HighRisk. Transactions may be flagged because of high value amounts, missing reference numbers, low confidence, unclear ledger mapping, or large cash activity. This makes the system suitable as an intelligent assistant rather than an uncontrolled automatic accounting tool.",
    "The study is exploratory and descriptive in nature. It explores the application of NLP-based classification in accounting automation and describes the design, methodology, implementation, and results of the developed system. The prototype uses sample transaction data for functional testing. Although the present system does not train a machine learning model, it is designed so that a supervised ML classifier can be integrated in the future when a larger labeled dataset becomes available.",
    "The project demonstrates that financial transaction descriptions contain useful language patterns that can support intelligent classification. By converting raw financial descriptions into structured accounting outputs, the system reduces repetitive work and improves the speed of report preparation. It also provides educational value because it combines artificial intelligence concepts, accounting principles, backend API development, frontend dashboard design, and result interpretation in one working project.",
    "Overall, the project provides a strong academic and practical foundation for AI-based accounting automation. It is useful for demonstrating how NLP can support financial data classification and how classified transaction data can be used for reporting. Future enhancements may include machine learning model training, invoice OCR, GST and TDS validation, bank reconciliation, database storage, user authentication, dashboard analytics, and integration with accounting software such as Tally, Zoho Books, or Excel exports.",
]
for text in abstract_paras:
    p(text)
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
for item in [
    "Abstract", "Declaration", "Certificate", "List of Tables", "List of Figures",
    "Chapter 1: Introduction to the Topic", "Chapter 2: Review of Literature",
    "Chapter 3: Research Objectives and Methodology", "Chapter 4: Data Analysis, Results, and Interpretation",
    "Chapter 5: Findings and Conclusion", "Chapter 6: Recommendations and Limitations of the Study",
    "Bibliography / References", "Appendix"
]:
    p(item + " ................................................................................")
page()

h("LIST OF TABLES")
for i, item in enumerate([
    "Research methodology summary", "System modules and functions", "Sample transaction classification result",
    "Input data structure", "API endpoint summary", "Test case summary", "Limitations and future enhancements",
    "Future development roadmap"
], 1):
    p(f"Table {i}: {item}")
page()

h("LIST OF FIGURES")
for i, item in enumerate([
    "System architecture diagram", "Research and system methodology flow", "Frontend dashboard interface",
    "Backend API endpoint mapping code", "NLP classification logic code", "Financial reporting logic code",
    "Sample API response output"
], 1):
    p(f"Figure {i}: {item}")
page()

# Chapter 1
h("CHAPTER 1: INTRODUCTION TO THE TOPIC")
intro_topics = [
    ("Meaning of Accounting Automation", "accounting automation", "the system reduces manual ledger selection by converting transaction descriptions into structured accounting categories", "the user can view automatic classification instead of manually deciding every ledger"),
    ("Importance of Financial Data Classification", "financial classification", "each transaction is classified into an account type such as Revenue, Expense, Asset, Equity, Financing, or Other", "incorrect entries can be identified early through review status and risk flags"),
    ("Role of NLP in Transaction Understanding", "natural language processing", "the project reads short transaction descriptions and identifies useful words such as rent, sale, loan, capital, software, and laptop", "ordinary financial text becomes usable data for accounting calculations"),
    ("Need for Intelligent Accounting Systems", "intelligent accounting systems", "the application combines rules, accounting logic, and dashboard output to support faster reporting", "common entries are handled automatically and doubtful entries are separated for human attention"),
    ("Relevance to Artificial Intelligence and Machine Learning", "AI and ML specialization", "the classifier is modular and can later be replaced or supported by a trained ML model", "the project demonstrates a realistic path from rule-based NLP to future machine learning"),
    ("Real-World Context of Small Business Accounting", "small business accounting", "sample company data represents capital introduction, sales, purchases, rent, asset purchase, loan receipt, and unknown payment", "the workflow reflects the kind of repeated tasks seen in small business bookkeeping"),
    ("Need for CA Review in Automation", "CA review workflow", "the system produces AutoApproved, NeedsCaReview, and HighRisk statuses", "professional review is preserved for entries that are uncertain or financially sensitive"),
    ("Financial Reporting Requirement", "financial reporting", "classified transactions are summarized into Income Statement, Balance Sheet, and Cash Flow Statement", "the user can connect individual transaction classification with final accounting reports"),
    ("Project Motivation", "project motivation", "the work was selected because it combines finance, NLP, backend APIs, frontend interface, and practical reporting", "the project can be demonstrated through working software instead of only theoretical explanation"),
    ("Project Overview", "project overview", "the backend exposes REST endpoints and the frontend displays a complete accounting review workspace", "the dashboard makes the system easy to evaluate during project demonstration"),
]
for args in intro_topics:
    add_pack(*args)
extended_intro_topics = [
    ("Accounting as a Decision Support Function", "decision support accounting", "the project converts transaction-level data into reports that can help understand profit, cash flow, and financial position", "business users can move from raw transaction entries to useful financial summaries"),
    ("Challenges in Manual Ledger Selection", "manual ledger selection", "the system reduces the need to manually decide the ledger for every common transaction", "users get a suggested classification with an explanation and can review exceptions"),
    ("Need for Structured Financial Data", "structured financial data", "the project uses fixed fields such as date, description, amount, counterparty, and reference number", "consistent input improves processing accuracy and makes reporting easier"),
    ("Importance of Explainable Automation", "explainable automation", "the output includes reason text and confidence values for transaction classification", "accountants can accept or question the result instead of trusting a black-box answer"),
    ("Role of Review Status in Accounting", "review status design", "the application separates automatic approvals from entries needing CA attention", "high-risk and uncertain transactions become visible during review"),
    ("Academic Value of the Topic", "academic value", "the project includes research method, source code, frontend, backend, testing, figures, and report writing", "it demonstrates both technical development and applied domain understanding"),
    ("Practical Value for Students", "student learning", "the dashboard connects accounting concepts with actual debit-credit and reporting output", "students can understand how transactions flow into financial statements"),
    ("Practical Value for Small Businesses", "small business usefulness", "the system can be extended to process recurring business transactions and prepare basic summaries", "small teams can reduce repetitive work and focus on exceptions"),
    ("Reason for Full-Stack Implementation", "full-stack implementation", "frontend and backend are developed together to show a complete working system", "evaluators can test the system through a browser instead of only reading code"),
    ("Future Business Relevance", "future relevance", "the architecture supports future additions like OCR, bank reconciliation, GST/TDS checks, and ML classification", "the project can grow from a college prototype into a practical accounting assistant"),
]
extended_intro_topics = extended_intro_topics[:5]
for args in extended_intro_topics:
    add_pack(*args)
h("Justification for Selection of Topic", 2)
for item in [
    "Accounting automation is a practical requirement for modern organizations.",
    "Financial transaction classification is repetitive and suitable for intelligent assistance.",
    "NLP concepts can be applied to transaction descriptions that contain useful accounting keywords.",
    "The project matches the Artificial Intelligence and Machine Learning specialization.",
    "The system has academic value because it combines research methodology with working software.",
    "The project has future scope in ML classification, OCR, GST/TDS validation, and bank reconciliation.",
]:
    bullet(item)
fig("figure_dashboard.png", "Figure 3: Frontend dashboard interface prepared from the implemented project.")
page()

# Chapter 2
h("CHAPTER 2: REVIEW OF LITERATURE")
literature_topics = [
    ("Accounting Automation", "accounting automation research", "manual bookkeeping tasks are converted into software-supported workflows", "classification and reporting become faster when repeated steps are automated"),
    ("Natural Language Processing", "NLP theory", "transaction descriptions are treated as short text inputs that can be analyzed for meaningful words and phrases", "the system can recognize language clues from business descriptions"),
    ("Rule-Based NLP Systems", "rule-based classification", "predefined accounting patterns are used to assign ledger names and account types", "the prototype remains transparent because every decision can be explained"),
    ("Machine Learning Classification", "machine learning classification", "the project structure allows future replacement of rules with a trained classifier", "historical CA-approved data can later improve classification accuracy"),
    ("Financial Statement Preparation", "financial reporting literature", "classified transactions are summarized into formal accounting statements", "the reporting output supports interpretation of profit, assets, liabilities, equity, and cash movement"),
    ("Accounting Information Systems", "accounting information systems", "the application works as a small accounting information system with input, processing, output, and feedback", "users can move from raw data to organized reports through one dashboard"),
    ("Explainable AI in Finance", "explainable AI", "the system returns reasons and review flags instead of only returning final categories", "accountants can understand why a transaction was classified in a particular way"),
    ("Risk Identification in Accounting", "risk review", "high value entries, missing reference numbers, and unclear descriptions are flagged", "review effort is directed toward transactions that may affect reliability"),
    ("Web API Based Application Design", "web API design", "the backend uses REST endpoints to separate processing from interface display", "future clients such as mobile apps, Excel tools, or accounting integrations can reuse the same API"),
    ("Research Gap", "research gap analysis", "many systems store data and generate reports but still require manual ledger classification", "this project addresses the gap through transaction text classification and review-based reporting"),
]
for args in literature_topics:
    add_pack(*args)
extended_literature_topics = [
    ("Evolution from Manual Accounting to Digital Systems", "digital accounting evolution", "the project represents the next step where software not only stores accounting data but also interprets it", "automation becomes more valuable when it assists classification decisions"),
    ("Importance of Domain Knowledge in AI Systems", "domain knowledge", "the rules used in the classifier reflect basic accounting relationships between descriptions and ledgers", "AI-style systems become more reliable when domain logic is included"),
    ("Comparison of Rule-Based and ML-Based Approaches", "classification approach comparison", "the present implementation uses rules while keeping the structure open for future ML models", "the project can be defended honestly and extended technically"),
    ("Need for Human-in-the-Loop Systems", "human-in-the-loop design", "CA review flags keep professional judgement inside the workflow", "automation supports rather than removes the role of accounting professionals"),
    ("Use of Confidence Scores in Classification", "confidence scores", "the classifier assigns a confidence value to every suggested ledger", "users can quickly identify which results are more reliable"),
    ("Suspense Account as an Accounting Control", "suspense account control", "unclear transactions are not forced into a random ledger and are instead placed in Suspense Account", "the system avoids hiding uncertainty in final reports"),
    ("REST APIs in Modern Business Applications", "REST API architecture", "the backend exposes processing functions through clear HTTP endpoints", "future integrations can call the same processing logic"),
    ("Frontend Dashboards for Financial Review", "financial dashboard design", "the dashboard converts JSON output into readable review tables and report sections", "non-technical users can understand the result more easily"),
    ("Financial Data Privacy Considerations", "financial data privacy", "the current prototype uses sample data instead of real confidential company information", "future production use would need authentication and secure storage"),
    ("Research Relevance of the Proposed System", "research relevance", "the project combines literature from NLP, accounting automation, financial reporting, and web systems", "it creates a multidisciplinary academic contribution"),
]
extended_literature_topics = extended_literature_topics[:6]
for args in extended_literature_topics:
    add_pack(*args)
page()

# Chapter 3
h("CHAPTER 3: RESEARCH OBJECTIVES AND METHODOLOGY")
h("Research Objectives", 2)
for item in [
    "To design an intelligent accounting automation system using NLP-based transaction classification.",
    "To classify financial transaction descriptions into suitable accounting categories and ledgers.",
    "To generate double-entry journal entries automatically from classified transactions.",
    "To prepare financial reports including Income Statement, Balance Sheet, and Cash Flow Statement.",
    "To provide CA review flags for uncertain, high-value, or risky transactions.",
    "To develop a frontend dashboard and backend API for practical demonstration.",
    "To create an architecture that can support future machine learning and OCR integration.",
]:
    bullet(item)
h("Study Hypotheses", 2)
p("Null hypothesis H0: An NLP-based accounting automation system does not significantly improve the efficiency or consistency of financial transaction classification and reporting when compared with manual processing.")
p("Alternative hypothesis H1: An NLP-based accounting automation system improves the efficiency and consistency of financial transaction classification and reporting by reducing manual effort, generating structured journal entries, and producing financial reports automatically.")
method_topics = [
    ("Research Problem", "research problem definition", "the project investigates how transaction descriptions can be interpreted and converted into accounting outputs", "the problem statement connects manual classification difficulty with NLP-based automation"),
    ("Research Design", "research design", "the study follows exploratory and descriptive design", "it explores the technical possibility and describes the implemented workflow"),
    ("Type of Data Used", "data type", "the project uses structured sample financial transactions with date, description, amount, counterparty, and reference number", "the data is simple enough for demonstration but realistic enough for accounting interpretation"),
    ("Data Collection Method", "data collection", "sample transactions are created to represent common business events", "the method allows controlled testing of revenue, expense, asset, equity, financing, and suspense cases"),
    ("Data Collection Instrument", "data collection instrument", "JSON input is used through the frontend editor and backend API", "the same structure can later be adapted for Excel, CSV, invoice, or bank statement imports"),
    ("Sample Size", "sample size", "nine transactions are used in the prototype demonstration", "the sample is small but covers multiple accounting classes"),
    ("Sampling Technique", "sampling technique", "non-probability purposive sampling is used", "transactions are intentionally selected to test important accounting scenarios"),
    ("Data Preparation", "data preparation", "transaction fields are standardized before processing", "classification becomes easier when data has consistent fields"),
    ("Classification Method", "classification method", "keyword and phrase matching is used to identify accounting meaning", "rules are transparent and easy to explain during evaluation"),
    ("Data Analysis Tool", "data analysis tool", "the developed application acts as the tool for data processing and result interpretation", "the dashboard provides immediate visual and tabular output"),
    ("Validity and Reliability", "validity and reliability", "results are checked through known sample cases and expected ledger outputs", "repeatable rules make classification consistent for matching descriptions"),
    ("Ethical Considerations", "ethical consideration", "the prototype avoids using real confidential company data", "sample data protects privacy while demonstrating the system workflow"),
]
for args in method_topics:
    add_pack(*args)
extended_method_topics = [
    ("Operational Definition of Transaction", "transaction definition", "a transaction is represented as a dated business event with description, amount, counterparty, and optional reference number", "the system can process each record consistently"),
    ("Operational Definition of Classification", "classification definition", "classification means assigning a suggested ledger and account type to a transaction", "the output becomes directly useful for journal generation"),
    ("Operational Definition of Reporting", "reporting definition", "reporting means summarizing classified transactions into Income Statement, Balance Sheet, and Cash Flow Statement", "the final result supports financial interpretation"),
    ("Prototype Evaluation Method", "prototype evaluation", "the system is evaluated through functional test cases using known transaction examples", "expected and actual results can be compared clearly"),
    ("Reason for Using Sample Data", "sample data rationale", "sample data avoids privacy issues while still demonstrating common business cases", "the evaluator can repeat the same test without requiring real company records"),
    ("Reason for Using JSON Input", "JSON input rationale", "JSON is easy for APIs and can represent nested company data and transaction lists", "the same input format is simple to test from frontend and REST client tools"),
    ("Backend Methodology", "backend methodology", "the backend separates endpoint mapping, classification service, model definitions, and reporting service", "modular code improves maintainability and explanation"),
    ("Frontend Methodology", "frontend methodology", "the frontend loads sample data and calls the backend process endpoint using JavaScript", "users can test the system through a dashboard"),
    ("Testing Methodology", "testing methodology", "each feature is checked through expected output such as ledger name, account type, review status, and report value", "functional testing confirms that the workflow operates end to end"),
    ("Methodological Limitation", "methodological limitation", "the study does not use a large random sample and does not claim statistical generalization", "the result should be understood as a working prototype evaluation"),
]
for args in extended_method_topics:
    add_pack(*args)
add_table([
    ["Methodology Element", "Description"],
    ["Research design", "Exploratory and descriptive"],
    ["Sampling technique", "Non-probability purposive sampling"],
    ["Data type", "Structured sample financial transaction data"],
    ["Collection instrument", "JSON input through API/frontend"],
    ["Analysis method", "Rule-based NLP classification and accounting calculation"],
    ["Output", "Classification, journal entries, reports, CA review flags"],
], "Table 1: Research methodology summary.")
fig("figure_methodology.png", "Figure 2: Research and system methodology flow.")
fig("figure_architecture.png", "Figure 1: System architecture diagram.")
page()

# Chapter 4
h("CHAPTER 4: DATA ANALYSIS, RESULTS, AND INTERPRETATION")
analysis_topics = [
    ("System Input Analysis", "input analysis", "the frontend loads sample company data into a JSON editor", "the user can inspect and modify company transactions before processing"),
    ("Transaction Description Analysis", "description analysis", "the classifier reads descriptions and counterparties together", "words in the transaction text become the basis for accounting classification"),
    ("Ledger Mapping Result", "ledger mapping", "matching descriptions are mapped to ledgers such as Sales Revenue, Rent Expense, Cloud Hosting Expense, Owner Capital, Loan Payable, and Computer Equipment", "classification output is meaningful to accounting users"),
    ("Account Type Result", "account type result", "each ledger is connected with an account type such as Revenue, Expense, Asset, Equity, Financing, or Other", "the reporting engine can use account type to calculate statements"),
    ("Confidence Score Result", "confidence scoring", "each classification receives a confidence value based on the matched rule", "low-confidence classifications are easier to identify and review"),
    ("Review Status Result", "review status", "transactions are marked as AutoApproved, NeedsCaReview, or HighRisk", "the accountant can focus on exceptions rather than reading every entry manually"),
    ("Journal Entry Result", "journal generation", "the system creates debit and credit lines for each classified transaction", "classification becomes connected with formal double-entry accounting"),
    ("Income Statement Result", "income statement output", "revenue, cost of goods sold, operating expenses, gross profit, and net income are calculated", "the user can see the profit position from processed transaction data"),
    ("Balance Sheet Result", "balance sheet output", "cash, assets, liabilities, and equity are summarized", "the report helps users understand the company position after transactions"),
    ("Cash Flow Result", "cash flow output", "cash movement is separated into operating, investing, and financing effects", "the system shows how transactions affect cash availability"),
    ("Dashboard Result", "dashboard result", "tables and summary cards display the processed output", "the interface converts raw JSON into readable accounting information"),
    ("API Result", "API result", "the process endpoint returns classifications, journals, statements, and review summary", "the backend can support future clients beyond the current frontend"),
    ("Code Evidence", "code evidence", "figures from actual source files show endpoint mapping, classification logic, and report calculation", "the project report connects written explanation with working implementation"),
    ("Hypothesis Interpretation", "hypothesis interpretation", "functional testing shows that common transactions can be classified and reported automatically", "the alternative hypothesis is supported at prototype demonstration level"),
]
for args in analysis_topics:
    add_pack(*args)
extended_analysis_topics = [
    ("Analysis of Revenue Classification", "revenue classification", "sales invoice descriptions are mapped to Sales Revenue and account type Revenue", "the Income Statement can calculate revenue from classified sales transactions"),
    ("Analysis of Expense Classification", "expense classification", "rent and cloud hosting descriptions are mapped to expense ledgers", "operating expenses can be summarized automatically"),
    ("Analysis of Asset Classification", "asset classification", "laptop purchased is mapped to Computer Equipment and account type Asset", "asset purchases can be separated from routine expenses"),
    ("Analysis of Financing Classification", "financing classification", "business loan received is mapped to Loan Payable and account type Financing", "cash inflow and liability impact can be represented"),
    ("Analysis of Equity Classification", "equity classification", "owner capital introduced is mapped to Owner Capital and account type Equity", "capital contribution is separated from income"),
    ("Analysis of Suspense Classification", "suspense classification", "unknown payment is assigned to Suspense Account when no confident rule is found", "the system avoids inaccurate automatic classification"),
    ("Analysis of Missing References", "missing reference analysis", "transactions without invoice or reference number are flagged", "documentation weakness becomes visible to the reviewer"),
    ("Analysis of High-Value Transactions", "high value analysis", "large amounts are marked as high risk even when classification confidence is good", "material transactions receive extra attention"),
    ("Analysis of Journal Output", "journal output analysis", "each transaction is converted into debit and credit lines", "the project demonstrates formal accounting entry generation"),
    ("Analysis of Statement Output", "statement output analysis", "classified data flows into report calculations", "the relationship between classification and reporting becomes visible"),
    ("Analysis of User Interaction", "user interaction analysis", "the user can load sample data and process it with a button click", "the demonstration is simple for evaluators"),
    ("Analysis of API Reusability", "API reusability analysis", "the process endpoint returns structured JSON output", "the backend can later support mobile apps, file upload tools, or third-party integrations"),
]
for args in extended_analysis_topics:
    add_pack(*args)
add_table([
    ["Module", "Function"],
    ["Frontend dashboard", "Accepts and displays company data"],
    ["Backend API", "Processes requests and returns JSON output"],
    ["NLP classification module", "Maps transaction descriptions to ledgers"],
    ["Journal entry module", "Creates debit and credit entries"],
    ["Financial statement module", "Generates Income Statement, Balance Sheet, and Cash Flow Statement"],
    ["CA review module", "Flags risky or uncertain transactions"],
], "Table 2: System modules and functions.")
add_table([
    ["Transaction Description", "Suggested Ledger", "Account Type", "Review Status"],
    ["Product sale invoice to ABC Retail", "Sales Revenue", "Revenue", "HighRisk"],
    ["Office rent paid", "Rent Expense", "Expense", "AutoApproved"],
    ["AWS cloud hosting charges", "Cloud Hosting Expense", "Expense", "AutoApproved"],
    ["Laptop purchased for accounts team", "Computer Equipment", "Asset", "AutoApproved"],
    ["Unknown payment", "Suspense Account", "Other", "NeedsCaReview"],
], "Table 3: Sample transaction classification result.")
add_table([
    ["Field", "Purpose"],
    ["companyName", "Identifies company being processed"],
    ["startingCash", "Opening cash or bank balance"],
    ["transactions", "List of business events"],
    ["description", "Main NLP text used for classification"],
    ["amount", "Cash value of transaction"],
    ["referenceNumber", "Invoice or document reference used for review"],
], "Table 4: Input data structure.")
add_table([
    ["Endpoint", "Method", "Purpose"],
    ["/api", "GET", "Shows backend API information"],
    ["/api/accounting-assistant/sample", "GET", "Returns sample company data"],
    ["/api/accounting-assistant/classify", "POST", "Classifies one transaction"],
    ["/api/accounting-assistant/process", "POST", "Processes full company data"],
    ["/api/financial-statements", "POST", "Generates financial statements"],
], "Table 5: API endpoint summary.")
add_table([
    ["Test Case", "Expected Result", "Actual Result", "Status"],
    ["Open frontend dashboard", "Dashboard should load", "Dashboard served successfully", "Pass"],
    ["Load sample data", "Sample JSON should appear", "Sample company data returned", "Pass"],
    ["Classify AWS charge", "Cloud Hosting Expense expected", "Cloud Hosting Expense returned", "Pass"],
    ["Classify laptop purchase", "Computer Equipment expected", "Computer Equipment returned", "Pass"],
    ["Process full company data", "Reports and journals expected", "Classifications, journals, and statements returned", "Pass"],
], "Table 6: Test case summary.")
fig("figure_api_output.png", "Figure 7: Sample API response output from the accounting assistant process endpoint.")
fig("figure_code_program.png", "Figure 4: Backend API endpoint mapping code screenshot.")
fig("figure_code_classifier.png", "Figure 5: NLP classification logic code screenshot.")
fig("figure_code_reports.png", "Figure 6: Financial reporting logic code screenshot.")
page()

# Chapter 5
h("CHAPTER 5: FINDINGS AND CONCLUSION")
finding_topics = [
    ("Finding 1: Automated Classification is Feasible", "classification feasibility", "common financial descriptions contain useful accounting words", "the system can classify many routine entries without manual ledger selection"),
    ("Finding 2: Explainability Improves Trust", "explainability", "each classification includes a reason and confidence score", "users can understand the basis of the suggested ledger"),
    ("Finding 3: Review Flags are Necessary", "review need", "uncertain, high-value, and incomplete entries are highlighted", "automation remains controlled and suitable for accounting review"),
    ("Finding 4: Reporting Depends on Classification", "reporting dependency", "classified account types feed the financial statement engine", "accurate ledger mapping directly affects the final reports"),
    ("Finding 5: Frontend Improves Usability", "usability", "the dashboard presents results in tables and sections", "the project becomes easier to demonstrate than raw API output"),
    ("Finding 6: Architecture Supports Future Scope", "system architecture", "services are separated into assistant logic and reporting logic", "future ML, OCR, tax, or database modules can be added without rewriting the entire system"),
]
for args in finding_topics:
    add_pack(*args)
extended_finding_topics = [
    ("Finding 7: Sample Data is Sufficient for Prototype Demonstration", "prototype sample finding", "the selected transactions cover multiple accounting classes", "the demonstration can show classification variety without using confidential data"),
    ("Finding 8: Code Modularity Supports Maintenance", "code modularity finding", "Program.cs handles endpoints while service classes handle business logic", "future changes can be made without mixing all logic in one file"),
    ("Finding 9: Report Output Helps Evaluation", "report output finding", "the system prepares all three core financial reports", "the project title is supported by visible reporting functionality"),
    ("Finding 10: Rule Transparency is a Strength", "rule transparency finding", "classification rules can be explained in simple accounting language", "this helps viva explanation and project defense"),
    ("Finding 11: Future ML Requires Data", "future ML finding", "the project needs labeled transaction history before supervised learning can be trained", "future scope is realistic because it depends on data availability"),
    ("Finding 12: Human Review Remains Important", "human review finding", "the system flags rather than hides uncertain transactions", "professional judgement remains part of the accounting workflow"),
]
for args in extended_finding_topics:
    add_pack(*args)
h("Conclusion", 2)
for text in [
    "The project successfully demonstrates an NLP-based intelligent accounting automation system for financial data classification and reporting. It combines transaction text analysis, ledger classification, journal entry generation, financial statement preparation, and CA review flags in one working prototype.",
    "The study shows that accounting transaction descriptions can be used as a meaningful source of classification information. Even a rule-based NLP approach can classify several common transaction types when descriptions contain recognizable business terms. This supports the use of NLP in accounting automation and provides a foundation for more advanced ML-based classification.",
    "The project also shows that automation in accounting should be responsible and review-oriented. The system does not treat every result as final. It marks doubtful or risky transactions for CA review, which makes the solution more practical for real financial work. This balance between automation and review is one of the important outcomes of the project.",
    "From a technical perspective, the project includes backend API design, frontend dashboard development, JSON data handling, classification logic, financial statement generation, and software testing. From an academic perspective, it follows a research-based structure with objectives, methodology, literature review, data analysis, findings, recommendations, limitations, and references.",
]:
    p(text)
page()

# Chapter 6
h("CHAPTER 6: RECOMMENDATIONS AND LIMITATIONS OF THE STUDY")
h("Recommendations", 2)
for item in [
    "Collect a larger labeled dataset of real accounting transactions after removing confidential details.",
    "Train a supervised machine learning classifier after enough labeled data is available.",
    "Add CSV and Excel upload so users do not need to paste JSON manually.",
    "Add invoice and receipt OCR to extract data from documents.",
    "Add GST and TDS classification for Indian accounting use cases.",
    "Implement bank reconciliation to match bank transactions with accounting records.",
    "Add a database to store company data, transactions, reports, and review history.",
    "Add user authentication and role-based access for business users and CA reviewers.",
    "Allow the system to learn from corrections made by the CA.",
    "Add export options for Excel, PDF, Tally, and Zoho Books.",
    "Add visual analytics such as monthly revenue, expense trends, and profit comparison.",
    "Validate the financial reporting logic with accounting professionals before real-world use.",
    "Add audit risk detection for duplicate invoices, missing bills, and unusual cash payments.",
    "Add a natural language question-answer feature for financial insight queries.",
    "Improve the frontend with file upload, company selection, and report download features.",
]:
    bullet(item)
h("Limitations of the Study", 2)
for item in [
    "The current prototype uses rule-based NLP classification and does not yet train a machine learning model.",
    "The sample dataset is small and created for academic demonstration.",
    "The system works best when transaction descriptions contain known accounting keywords.",
    "The project does not currently process PDF invoices, scanned receipts, or images.",
    "GST and TDS calculations are mentioned as future scope and are not implemented in the current version.",
    "The system does not yet include permanent database storage.",
    "The frontend currently uses sample JSON input rather than file upload.",
    "The application does not include user authentication or company-wise access control.",
    "The financial statement logic is suitable for prototype demonstration and requires professional validation before production use.",
    "The project does not currently integrate with Tally, Zoho Books, or bank APIs.",
]:
    bullet(item)
add_table([
    ["Limitation", "Future Enhancement"],
    ["Rule-based classifier", "Train ML classifier on labeled transaction data"],
    ["No OCR", "Add invoice and receipt extraction"],
    ["No database", "Add SQL database or cloud storage"],
    ["No tax module", "Add GST/TDS validation"],
    ["No accounting software integration", "Add Tally/Zoho/Excel export"],
], "Table 7: Limitations and future enhancements.")
add_table([
    ["Phase", "Future Work"],
    ["Phase 1", "CSV/Excel upload and database storage"],
    ["Phase 2", "ML classifier trained on labeled accounting data"],
    ["Phase 3", "OCR for invoices and bank statements"],
    ["Phase 4", "GST/TDS validation and reconciliation"],
    ["Phase 5", "Business insights, chat assistant, and accounting software integration"],
], "Table 8: Future development roadmap.")
h("Detailed Future Plan", 2)
future_topics = [
    ("Future Plan: Machine Learning Classifier", "machine learning future plan", "a labeled dataset can be prepared from CA-approved transactions and used to train a supervised classifier", "the system can move beyond fixed rules and handle more description variations"),
    ("Future Plan: Invoice OCR", "OCR future plan", "uploaded invoice images or PDFs can be processed to extract vendor, date, amount, GST number, and line items", "manual data entry can be reduced further"),
    ("Future Plan: Bank Reconciliation", "bank reconciliation future plan", "bank transactions can be matched with invoices, receipts, and journal records", "missing or duplicate entries can be detected more quickly"),
    ("Future Plan: GST and TDS Support", "tax automation future plan", "Indian tax rules can be added to check GST categories, TDS applicability, and missing tax references", "the project can become more relevant for Indian CA workflows"),
    ("Future Plan: Database and User Accounts", "database future plan", "company records, transaction history, reports, and review corrections can be stored securely", "the system can support repeated use instead of one-time sample processing"),
    ("Future Plan: Learning from Corrections", "feedback learning future plan", "when a CA changes a suggested ledger, the correction can be stored as training data", "the system can improve based on actual review decisions"),
    ("Future Plan: Report Export", "export future plan", "generated statements can be exported as PDF, Excel, or accounting software compatible files", "users can submit or share results more easily"),
    ("Future Plan: Conversational Financial Assistant", "chat assistant future plan", "a future NLP layer can answer questions such as why profit decreased or which transactions need review", "business users can interact with accounting data in natural language"),
]
future_topics = future_topics[:4]
for args in future_topics:
    add_pack(*args)
page()

h("BIBLIOGRAPHY / REFERENCES")
refs = [
    "American Psychological Association. (2020). Publication manual of the American Psychological Association (7th ed.). American Psychological Association.",
    "Jurafsky, D., & Martin, J. H. (2025). Speech and language processing: An introduction to natural language processing, computational linguistics, and speech recognition (3rd ed. draft). Stanford University. https://web.stanford.edu/~jurafsky/slp3/",
    "Microsoft. (2025). Tutorial: Create a minimal API with ASP.NET Core. Microsoft Learn. https://learn.microsoft.com/en-us/aspnet/core/tutorials/min-web-api",
    "Microsoft. (n.d.). ASP.NET Core web APIs. .NET. https://dotnet.microsoft.com/apps/aspnet/apis",
    "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825-2830. https://jmlr.org/papers/v12/pedregosa11a.html",
    "scikit-learn developers. (n.d.). Supervised learning. scikit-learn. https://scikit-learn.org/stable/supervised_learning.html",
    "Weygandt, J. J., Kimmel, P. D., & Kieso, D. E. (2022). Financial accounting (11th ed.). Wiley.",
]
for ref in refs:
    p(ref)
page()

h("APPENDIX")
h("Appendix A: API Endpoints", 2)
for endpoint in ["/api", "/api/accounting-assistant/sample", "/api/accounting-assistant/classify", "/api/accounting-assistant/process", "/api/financial-statements/sample", "/api/financial-statements"]:
    bullet(endpoint)
h("Appendix B: Project File Structure", 2)
for file in [
    "backend-dotnet/AccountingAPI/Program.cs",
    "backend-dotnet/AccountingAPI/Services/AccountingAssistantAgent.cs",
    "backend-dotnet/AccountingAPI/Services/FinancialStatementAgent.cs",
    "backend-dotnet/AccountingAPI/Services/FinancialStatementModels.cs",
    "frontend/index.html",
    "frontend/styles.css",
    "frontend/app.js",
    "backend-dotnet/AccountingAPI/AccountingAPI.http",
]:
    bullet(file)
h("Appendix C: Running the Project", 2)
p("To run the project, open PowerShell in the project root and execute the following command:")
p("dotnet run --project backend-dotnet\\AccountingAPI\\AccountingAPI.csproj")
p("After the backend starts, open http://localhost:5271/ in the browser to use the frontend dashboard.")

doc.save(OUT)
print(OUT)
print(count_words_docx(OUT))
