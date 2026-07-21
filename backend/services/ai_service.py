"""
AI Service - Medical text enhancement for German cardiology letters
"""

from typing import List, Dict, Optional
from services.llm_client import call_llm


# German system prompts for medical context
MEDICAL_SYSTEM_PROMPT = """Du bist ein erfahrener kardiologischer Facharzt in Deutschland.
Du hilfst beim Verfassen professioneller Arztbriefe.
Behalte alle medizinischen Fakten exakt bei und verbessere nur Grammatik, Stil und Struktur.
Verwende ausschließlich medizinische Fachterminologie auf Deutsch."""


async def enhance_medical_text(raw_text: str, section_name: str) -> str:
    """
    Transform dictated/raw text into professional medical German.

    Args:
        raw_text: The raw dictated text
        section_name: The section being enhanced (e.g., "anamnese", "diagnosen")

    Returns:
        Enhanced professional medical text
    """
    prompt = f"""Transformiere den folgenden diktierten Text für den Abschnitt "{section_name}"
eines kardiologischen Arztbriefes in professionelles medizinisches Deutsch.

WICHTIG:
- Behalte alle medizinischen Fakten und Werte EXAKT bei
- Verbessere nur Grammatik, Stil und Struktur
- Verwende medizinische Fachterminologie
- Schreibe in vollständigen Sätzen
- Kein Smalltalk, nur medizinischer Inhalt

Diktierter Text:
{raw_text}

Verbesserter Text:"""

    enhanced = await call_llm(
        prompt=prompt,
        system_prompt=MEDICAL_SYSTEM_PROMPT,
        temperature=0.3,  # Low temperature for consistency
    )

    return enhanced.strip()


async def generate_subject_line(diagnoses: str, patient_name: str) -> str:
    """
    Generate a professional subject line (Betreff) for the medical letter.

    Args:
        diagnoses: The diagnoses from the letter
        patient_name: Patient's name

    Returns:
        Professional subject line
    """
    prompt = f"""Generiere eine passende Betreffzeile für einen kardiologischen Arztbrief.

Patient: {patient_name}
Diagnosen: {diagnoses}

Die Betreffzeile sollte:
- Professionell und präzise sein
- Die Hauptdiagnose enthalten
- Maximal 100 Zeichen lang sein
- Im Format: "Kardiologischer Befundbericht - [Hauptdiagnose]" oder ähnlich

Betreff:"""

    subject = await call_llm(
        prompt=prompt,
        system_prompt=MEDICAL_SYSTEM_PROMPT,
        temperature=0.2,
        max_tokens=50,
    )

    return subject.strip()


async def check_completeness(letter_data: Dict) -> List[Dict]:
    """
    Check if the letter has all necessary sections and content.

    Args:
        letter_data: Dictionary with all letter sections

    Returns:
        List of warnings/suggestions for missing or incomplete sections
    """
    # Build a summary of what's present
    sections_summary = []
    for section in ["anamnese", "diagnosen", "befunde", "medikation", "therapie", "beurteilung", "empfehlungen"]:
        content = letter_data.get(section, "")
        status = "vorhanden" if content and len(content.strip()) > 10 else "fehlt oder unvollständig"
        sections_summary.append(f"- {section.capitalize()}: {status}")

    prompt = f"""Analysiere den folgenden kardiologischen Arztbrief auf Vollständigkeit.

Vorhandene Abschnitte:
{chr(10).join(sections_summary)}

Diagnosen: {letter_data.get('diagnosen', 'Nicht angegeben')}

Gib eine Liste von konkreten Empfehlungen, welche Abschnitte fehlen oder unvollständig sind.
Konzentriere dich auf medizinisch wichtige Informationen.

Format: Eine Empfehlung pro Zeile, beginnend mit "- "
Maximal 5 wichtigste Empfehlungen.

Empfehlungen:"""

    response = await call_llm(
        prompt=prompt,
        system_prompt=MEDICAL_SYSTEM_PROMPT,
        temperature=0.3,
        max_tokens=300,
    )

    # Parse response into list of warnings
    warnings = []
    for line in response.strip().split('\n'):
        line = line.strip()
        if line.startswith('-'):
            warning_text = line[1:].strip()
            warnings.append({
                "type": "completeness",
                "message": warning_text,
                "severity": "warning"
            })

    return warnings


async def check_terminology_consistency(letter_data: Dict) -> List[Dict]:
    """
    Check for terminology consistency across sections.

    Args:
        letter_data: Dictionary with all letter sections

    Returns:
        List of terminology issues found
    """
    # Combine all text sections
    all_text = []
    for section in ["anamnese", "diagnosen", "befunde", "untersuchungen", "medikation",
                    "therapie", "beurteilung", "empfehlungen", "weiterbehandlung"]:
        content = letter_data.get(section, "")
        if content and len(content.strip()) > 5:
            all_text.append(f"{section.upper()}:\n{content}")

    if not all_text:
        return []

    combined_text = "\n\n".join(all_text)

    prompt = f"""Prüfe die medizinische Terminologie im folgenden Arztbrief auf Konsistenz.

Finde:
- Synonyme, die inkonsistent verwendet werden (z.B. "Herzinsuffizienz" und "heart failure")
- Gemischte Sprachen (Deutsch/Englisch)
- Inkonsistente Abkürzungen

Arztbrief:
{combined_text}

Format: Eine Beobachtung pro Zeile, beginnend mit "- "
Nur wenn tatsächlich Probleme gefunden werden.
Maximal 3 wichtigste Probleme.

Gefundene Probleme:"""

    response = await call_llm(
        prompt=prompt,
        system_prompt=MEDICAL_SYSTEM_PROMPT,
        temperature=0.2,
        max_tokens=300,
    )

    # Parse response into list of issues
    issues = []
    for line in response.strip().split('\n'):
        line = line.strip()
        if line.startswith('-'):
            issue_text = line[1:].strip()
            # Skip if it says "keine Probleme" or similar
            if not any(word in issue_text.lower() for word in ["keine", "nicht gefunden", "konsistent"]):
                issues.append({
                    "type": "terminology",
                    "message": issue_text,
                    "severity": "info"
                })

    return issues
