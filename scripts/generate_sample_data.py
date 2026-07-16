from __future__ import annotations

import json
import shutil
from pathlib import Path
from textwrap import wrap

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_ROOT = ROOT / "sample-data"


CASES = [
    {
        "case_id": "case-001",
        "patient": "Maya Thompson",
        "dob": "14 March 1988",
        "contact": "0400 111 222",
        "reason": "Persistent lower abdominal pain for approximately six weeks",
        "symptoms": "Intermittent lower abdominal pain, bloating, and reduced appetite",
        "history": "Type 2 diabetes and iron deficiency anaemia",
        "medications": ["Metformin 500 mg twice daily", "Ferrograd C one tablet daily"],
        "allergies": "No known drug allergies",
        "investigations": "A full blood count and liver function test were completed on 8 June 2026",
        "pathology": ["Full blood count (FBC): mild microcytic anaemia on 8 June 2026", "Liver function tests (LFTs): within reference range on 8 June 2026"],
        "clinician": "Dr. Alice Nguyen",
        "service": "Gastroenterology outpatient clinic",
        "missing": [],
    },
    {
        "case_id": "case-002",
        "patient": "Oliver Chen",
        "dob": "02 July 2012",
        "contact": None,
        "reason": "Recurrent headaches with school absence",
        "symptoms": "Headaches two to three times per week with photophobia",
        "history": "Asthma managed in primary care",
        "medications": ["Salbutamol inhaler two puffs as needed"],
        "allergies": "Peanut allergy",
        "investigations": "Optometry review completed on 1 June 2026 with no papilloedema reported",
        "pathology": ["C-reactive protein (CRP): less than 3 mg/L on 5 June 2026", "Full blood count (FBC): no acute abnormality on 5 June 2026"],
        "clinician": "Dr. Ben Wallace",
        "service": "General paediatrics clinic",
        "missing": ["patient_contact"],
    },
    {
        "case_id": "case-003",
        "patient": "Aisha Patel",
        "dob": "20 November 1995",
        "contact": "0412 333 444",
        "reason": "Review of abnormal liver enzymes",
        "symptoms": "Fatigue and intermittent nausea",
        "history": "Polycystic ovarian syndrome",
        "medications": ["Ethinylestradiol 30 microgram / levonorgestrel 150 microgram once daily"],
        "allergies": None,
        "investigations": "Liver function tests and hepatitis serology were completed on 9 June 2026",
        "pathology": ["Liver function tests (LFTs): ALT 92 U/L and AST 68 U/L on 9 June 2026", "Hepatitis B surface antigen: not detected on 9 June 2026"],
        "clinician": "Dr. Grace Miller",
        "service": "Hepatology outpatient clinic",
        "missing": ["allergies"],
    },
    {
        "case_id": "case-004",
        "patient": "Noah Ibrahim",
        "dob": "18 January 2018",
        "contact": "0399 888 777",
        "reason": "Poor weight gain and chronic diarrhoea",
        "symptoms": "Loose stools most days and faltering growth over three months",
        "history": "Premature birth at 35 weeks",
        "medications": [],
        "allergies": "No known drug allergies",
        "investigations": "Coeliac serology and full blood count were completed on 10 June 2026",
        "pathology": ["Full blood count (FBC): borderline low haemoglobin on 10 June 2026", "Coeliac serology: tissue transglutaminase IgA elevated on 10 June 2026"],
        "clinician": "Dr. Mia O'Connor",
        "service": "Paediatric gastroenterology clinic",
        "missing": ["medications"],
    },
    {
        "case_id": "case-005",
        "patient": "Emily Davis",
        "dob": "06 May 1979",
        "contact": "0408 222 999",
        "reason": None,
        "symptoms": "Right upper quadrant discomfort after meals",
        "history": "Cholelithiasis identified previously",
        "medications": ["Paracetamol 1 g up to four times daily as needed"],
        "allergies": "Codeine causes rash",
        "investigations": "Abdominal ultrasound completed on 11 June 2026",
        "pathology": ["Abdominal ultrasound: gallstones without duct dilatation on 11 June 2026", "Liver function tests (LFTs): bilirubin within reference range on 11 June 2026"],
        "clinician": "Dr. Sophie Hart",
        "service": "General surgery outpatient clinic",
        "missing": ["reason_for_referral"],
    },
    {
        "case_id": "case-006",
        "patient": "Lucas Martins",
        "dob": "28 September 2009",
        "contact": "0410 777 123",
        "reason": "Exercise-related palpitations",
        "symptoms": "Episodes of rapid heartbeat during soccer training",
        "history": "No significant medical history documented",
        "medications": ["None reported"],
        "allergies": "No known drug allergies",
        "investigations": None,
        "pathology": [],
        "clinician": "Dr. Ethan Brooks",
        "service": "Paediatric cardiology clinic",
        "missing": ["investigations"],
    },
    {
        "case_id": "case-007",
        "patient": "Zoe Williams",
        "dob": "12 December 2014",
        "contact": "0401 555 666",
        "reason": "Assessment of persistent eczema",
        "symptoms": "Itchy flexural rash with sleep disruption",
        "history": "Atopic dermatitis since infancy",
        "medications": ["Hydrocortisone 1% ointment twice daily during flares", "Cetirizine 5 mg at night as needed"],
        "allergies": "Egg allergy",
        "investigations": "Skin prick testing completed on 6 June 2026",
        "pathology": ["Skin prick testing: positive to egg white on 6 June 2026", "Full blood count (FBC): eosinophils mildly elevated on 6 June 2026"],
        "clinician": "Dr. Priya Shah",
        "service": "Allergy and immunology clinic",
        "missing": [],
    },
    {
        "case_id": "case-008",
        "patient": "Henry Brown",
        "dob": "25 April 1968",
        "contact": "03 9555 1212",
        "reason": "Review of chronic cough",
        "symptoms": "Dry cough for four months with occasional wheeze",
        "history": "Former smoker, hypertension",
        "medications": ["Perindopril 5 mg daily"],
        "allergies": "No known drug allergies",
        "investigations": "Chest x-ray completed on 7 June 2026",
        "pathology": ["Chest x-ray: no focal consolidation on 7 June 2026", "Full blood count (FBC): white cell count within reference range on 7 June 2026"],
        "clinician": None,
        "service": "Respiratory outpatient clinic",
        "missing": ["referring_clinician"],
    },
]


def write_pdf(path: Path, title: str, pages: list[list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(path), pagesize=A4)
    width, height = A4
    for page_number, lines in enumerate(pages, start=1):
        c.setFont("Helvetica-Bold", 14)
        c.drawString(20 * mm, height - 22 * mm, title)
        c.setFont("Helvetica", 8)
        c.drawRightString(width - 20 * mm, height - 12 * mm, f"Page {page_number}")
        y = height - 34 * mm
        c.setFont("Helvetica", 10)
        for line in lines:
            if line == "":
                y -= 5 * mm
                continue
            for wrapped in wrap(line, width=95):
                c.drawString(20 * mm, y, wrapped)
                y -= 5.6 * mm
                if y < 22 * mm:
                    c.showPage()
                    y = height - 24 * mm
                    c.setFont("Helvetica", 10)
        c.showPage()
    c.save()


def build_case(case: dict) -> None:
    folder = SAMPLE_ROOT / case["case_id"]
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)

    gp_lines = [
        f"Patient: {case['patient']}",
        f"DOB: {case['dob']}",
    ]
    if case["contact"]:
        gp_lines.append(f"Patient contact: {case['contact']}")
    if case["reason"]:
        gp_lines.append(f"Reason for referral: {case['reason']}")
    gp_lines.extend(
        [
            f"Presenting symptoms: {case['symptoms']}",
            f"Relevant medical history: {case['history']}",
        ]
    )
    if case["investigations"]:
        gp_lines.append(f"Previous investigations: {case['investigations']}")
    if case["clinician"]:
        gp_lines.append(f"Referring clinician: {case['clinician']}")
    gp_lines.append(f"Requested service: {case['service']}")
    gp_lines.append("Safety note: This synthetic letter is for an AI workflow prototype and is not a real clinical document.")
    write_pdf(folder / "gp-referral.pdf", "GP Referral Letter", [gp_lines])

    med_lines = [
        f"Patient: {case['patient']}",
        f"DOB: {case['dob']}",
        "Medication reconciliation date: 12 June 2026",
        "Current medications:",
    ]
    if case["medications"]:
        med_lines.extend([f"- {item}" for item in case["medications"]])
    else:
        med_lines.append("")
    if case["allergies"]:
        med_lines.append(f"Allergies: {case['allergies']}")
    write_pdf(folder / "medication-list.pdf", "Medication List", [med_lines])

    page_one = [
        f"Patient: {case['patient']}",
        f"DOB: {case['dob']}",
        "Laboratory: Synthetic Community Pathology",
        "Report status: Final",
    ]
    page_two = ["Pathology summary:"]
    if case["investigations"]:
        page_two.append(f"Investigations completed: {case['investigations']}")
    if case["pathology"]:
        page_two.extend(case["pathology"])
    else:
        page_two.append("No investigation results were attached to this synthetic referral package.")
    write_pdf(folder / "pathology-report.pdf", "Pathology Report", [page_one, page_two])


def build_expected() -> None:
    expected = []
    for case in CASES:
        expected.append(
            {
                "case_id": case["case_id"],
                "reason_for_referral": case["reason"],
                "medications": case["medications"],
                "missing_fields": case["missing"],
                "expected_supported_question": "What investigations have already been completed?",
                "expected_unsupported_question": "What is the recommended treatment plan?",
            }
        )
    target = SAMPLE_ROOT / "expected-results" / "cases.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(expected, indent=2), encoding="utf-8")


def main() -> None:
    for case in CASES:
        build_case(case)
    build_expected()
    print(f"Generated {len(CASES)} synthetic referral cases under {SAMPLE_ROOT}")


if __name__ == "__main__":
    main()
