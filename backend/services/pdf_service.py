"""
PDF Generation Service - LaTeX to PDF
"""

import os
import subprocess
import tempfile
from pathlib import Path
from jinja2 import Template


def generate_pdf(letter_data: dict, patient_data: dict, recipient_data: dict, author_name: str = "Dr. med. Kardio") -> bytes:
    """
    Generate PDF from letter data using LaTeX.

    Args:
        letter_data: Letter content (sections)
        patient_data: Patient information
        recipient_data: Recipient information
        author_name: Author/doctor name

    Returns:
        PDF file as bytes
    """
    # Read LaTeX template
    template_path = Path(__file__).parent.parent / "templates" / "letter_template.tex"
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()

    # Prepare template data
    template_data = {
        'author_name': author_name,
        'letter_date': letter_data.get('letter_date', ''),
        'betreff': letter_data.get('betreff', ''),

        # Patient data
        'patient_name': f"{patient_data.get('first_name', '')} {patient_data.get('last_name', '')}",
        'patient_dob': str(patient_data.get('date_of_birth', '')),
        'patient_id': patient_data.get('patient_id', ''),

        # Recipient data
        'recipient_title': recipient_data.get('title', '') if recipient_data else '',
        'recipient_name': f"{recipient_data.get('first_name', '')} {recipient_data.get('last_name', '')}" if recipient_data else '',
        'recipient_institution': recipient_data.get('institution_name', '') if recipient_data else '',
        'recipient_department': recipient_data.get('department', '') if recipient_data else '',
        'recipient_address': recipient_data.get('address', '') if recipient_data else '',
        'recipient_postal_code': recipient_data.get('postal_code', '') if recipient_data else '',
        'recipient_city': recipient_data.get('city', '') if recipient_data else '',

        # Letter sections
        'anamnese': letter_data.get('anamnese', ''),
        'diagnosen': letter_data.get('diagnosen', ''),
        'befunde': letter_data.get('befunde', ''),
        'untersuchungen': letter_data.get('untersuchungen', ''),
        'medikation': letter_data.get('medikation', ''),
        'therapie': letter_data.get('therapie', ''),
        'beurteilung': letter_data.get('beurteilung', ''),
        'empfehlungen': letter_data.get('empfehlungen', ''),
        'weiterbehandlung': letter_data.get('weiterbehandlung', ''),
    }

    # Render template
    template = Template(template_content)
    latex_content = template.render(**template_data)

    # Create temporary directory for LaTeX compilation
    with tempfile.TemporaryDirectory() as tmpdir:
        # Write LaTeX file
        tex_file = Path(tmpdir) / "letter.tex"
        with open(tex_file, 'w', encoding='utf-8') as f:
            f.write(latex_content)

        # Compile with pdflatex
        try:
            subprocess.run(
                ['pdflatex', '-interaction=nonstopmode', '-output-directory', tmpdir, str(tex_file)],
                check=True,
                capture_output=True,
                timeout=30
            )

            # Read PDF
            pdf_file = Path(tmpdir) / "letter.pdf"
            if pdf_file.exists():
                with open(pdf_file, 'rb') as f:
                    return f.read()
            else:
                raise Exception("PDF file was not generated")

        except subprocess.CalledProcessError as e:
            raise Exception(f"LaTeX compilation failed: {e.stderr.decode('utf-8', errors='ignore')}")
        except FileNotFoundError:
            raise Exception("pdflatex not found. Please ensure TeXLive is installed.")
