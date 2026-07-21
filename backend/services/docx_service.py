"""
DOCX Generation Service
"""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from io import BytesIO


def generate_docx(letter_data: dict, patient_data: dict, recipient_data: dict, author_name: str = "Dr. med. Kardio") -> bytes:
    """
    Generate DOCX from letter data.

    Args:
        letter_data: Letter content (sections)
        patient_data: Patient information
        recipient_data: Recipient information
        author_name: Author/doctor name

    Returns:
        DOCX file as bytes
    """
    doc = Document()

    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(11)

    # Sender address
    sender = doc.add_paragraph()
    sender.add_run('Kardiologische Praxis\n').bold = True
    sender.add_run(f'{author_name}\n')
    sender.add_run('Musterstraße 1\n')
    sender.add_run('80331 München\n')
    sender.add_run('Tel: +49 89 12345678\n')
    sender.add_run('Fax: +49 89 12345679')

    # Space
    doc.add_paragraph()

    # Recipient address
    if recipient_data:
        recipient = doc.add_paragraph()
        if recipient_data.get('institution_name'):
            recipient.add_run(f"{recipient_data['institution_name']}\n")
        if recipient_data.get('department'):
            recipient.add_run(f"{recipient_data['department']}\n")
        if recipient_data.get('title') and recipient_data.get('first_name'):
            recipient.add_run(f"{recipient_data['title']} {recipient_data['first_name']} {recipient_data.get('last_name', '')}\n")
        if recipient_data.get('address'):
            recipient.add_run(f"{recipient_data['address']}\n")
        if recipient_data.get('postal_code') and recipient_data.get('city'):
            recipient.add_run(f"{recipient_data['postal_code']} {recipient_data['city']}")

    # Space
    doc.add_paragraph()

    # Date
    date_para = doc.add_paragraph()
    date_para.add_run('Datum: ').bold = True
    date_para.add_run(str(letter_data.get('letter_date', '')))

    # Subject
    subject_para = doc.add_paragraph()
    subject_para.add_run('Betreff: ').bold = True
    subject_para.add_run(letter_data.get('betreff', 'Arztbrief'))

    # Space
    doc.add_paragraph()

    # Patient data
    patient_para = doc.add_paragraph()
    patient_para.add_run('Patient: ').bold = True
    patient_para.add_run(f"{patient_data.get('first_name', '')} {patient_data.get('last_name', '')}\n")
    patient_para.add_run('Geburtsdatum: ').bold = True
    patient_para.add_run(f"{patient_data.get('date_of_birth', '')}\n")
    if patient_data.get('patient_id'):
        patient_para.add_run('Patienten-Nr.: ').bold = True
        patient_para.add_run(patient_data['patient_id'])

    # Space
    doc.add_paragraph()

    # Greeting
    doc.add_paragraph('Sehr geehrte Kollegin, sehr geehrter Kollege,')

    # Space
    doc.add_paragraph()

    # Sections
    sections = [
        ('Anamnese', 'anamnese'),
        ('Diagnosen', 'diagnosen'),
        ('Befunde', 'befunde'),
        ('Untersuchungen', 'untersuchungen'),
        ('Medikation', 'medikation'),
        ('Therapie', 'therapie'),
        ('Beurteilung', 'beurteilung'),
        ('Empfehlungen', 'empfehlungen'),
        ('Weiterbehandlung', 'weiterbehandlung'),
    ]

    for section_title, section_key in sections:
        content = letter_data.get(section_key, '')
        if content and content.strip():
            heading = doc.add_heading(section_title, level=2)
            doc.add_paragraph(content)

    # Space
    doc.add_paragraph()

    # Closing
    doc.add_paragraph('Mit kollegialen Grüßen')

    # Space
    doc.add_paragraph()
    doc.add_paragraph()

    # Signature
    sig = doc.add_paragraph()
    sig.add_run(author_name + '\n')
    sig.add_run('Facharzt für Kardiologie')

    # Save to BytesIO
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.read()
