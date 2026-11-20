"""
Unit tests for Persona-Adaptive RAG Engine
FireGuard Curie-X - NASA Space Apps Challenge 2026
"""

import sys
from pathlib import Path

# Add project root and scripts directory to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "scripts"))

from scripts.rag_persona_engine import UserPersona, build_personalized_rag_prompt, PERSONA_SYSTEM_INSTRUCTIONS

def test_all_personas_defined():
    """Verify all 5 requested personas are supported in UserPersona enum."""
    expected_personas = {"aerospace_engineer", "physicist", "chemist", "mathematician", "student"}
    actual_personas = {p.value for p in UserPersona}
    assert expected_personas == actual_personas
    assert len(PERSONA_SYSTEM_INSTRUCTIONS) == 5

def test_persona_system_instructions_keywords():
    """Verify that each persona instruction has specific domain focus and anti-hallucination rules."""
    aerospace = PERSONA_SYSTEM_INSTRUCTIONS[UserPersona.AEROSPACE_ENGINEER]
    assert "ECLSS" in aerospace
    assert "NASA-STD-6001" in aerospace
    assert "REGLA DE ORO RAG" in aerospace

    physicist = PERSONA_SYSTEM_INSTRUCTIONS[UserPersona.PHYSICIST]
    assert "Grashof" in physicist or "boyamiento" in physicist
    assert "REGLA DE ORO RAG" in physicist

    chemist = PERSONA_SYSTEM_INSTRUCTIONS[UserPersona.CHEMIST]
    assert "pirólisis" in chemist or "cinética" in chemist
    assert "REGLA DE ORO RAG" in chemist

    mathematician = PERSONA_SYSTEM_INSTRUCTIONS[UserPersona.MATHEMATICIAN]
    assert "ecuaciones" in mathematician or "Random Forest" in mathematician
    assert "REGLA DE ORO RAG" in mathematician

    student = PERSONA_SYSTEM_INSTRUCTIONS[UserPersona.STEM_STUDENT]
    assert "analogías" in student or "pedagógica" in student
    assert "REGLA DE ORO RAG" in student

def test_build_prompt_with_valid_chunks():
    """Verify that build_personalized_rag_prompt integrates chunks and citations accurately."""
    mock_chunks = [
        {
            "source": "PSI-20_BRE_final_report_20220201.pdf",
            "investigation_id": "BRE",
            "text": "The Burning Rate Emulator was used to simulate solid fuel combustion in microgravity."
        },
        {
            "source": "PSI-01_BASS-II_combustion_science_report.pdf",
            "investigation_id": "BASS-II",
            "text": "Flames in microgravity extinguish radiatively when oxygen concentration falls below critical thresholds."
        }
    ]

    res = build_personalized_rag_prompt(
        user_persona="aerospace_engineer",
        query="¿Cuáles son los riesgos de incendio en ductos de ventilación en microgravedad?",
        retrieved_chunks=mock_chunks
    )

    assert res["persona_applied"] == "aerospace_engineer"
    assert "ECLSS" in res["system_prompt"]
    assert "PSI-20_BRE_final_report_20220201.pdf" in res["user_message"]
    assert "PSI-01_BASS-II_combustion_science_report.pdf" in res["user_message"]
    assert "PREGUNTA DEL USUARIO:" in res["user_message"]
    assert "EVIDENCIA CIENTÍFICA RECUPERADA DE NASA PSI (RAG GROUNDING):" in res["user_message"]

def test_build_prompt_with_ml_context():
    """Verify integration of ML prediction context into the prompt."""
    mock_chunks = [{"source": "test.pdf", "investigation_id": "TEST", "text": "Sample text"}]
    mock_ml = {
        "prediction": "Vigorous Combustion",
        "risk_score_0_100": 85.5,
        "risk_level": "EXTREME",
        "probabilities": {"Vigorous Combustion": 0.855, "Quenching / No Ignition": 0.145},
        "recommendation": "Activate immediate ventilation shutdown and inert gas suppression."
    }

    res = build_personalized_rag_prompt(
        user_persona="chemist",
        query="¿Qué tan reactivo es el PMMA a 30% de oxígeno?",
        retrieved_chunks=mock_chunks,
        ml_prediction_context=mock_ml
    )

    assert res["persona_applied"] == "chemist"
    assert "DATOS CUANTITATIVOS DEL MODELO DE MACHINE LEARNING FIREGUARD" in res["user_message"]
    assert "85.5" in res["user_message"]
    assert "EXTREME" in res["user_message"]

def test_fallback_persona_for_unknown():
    """Verify that an invalid persona string gracefully defaults to STEM_STUDENT."""
    res = build_personalized_rag_prompt(
        user_persona="unknown_profession",
        query="¿Cómo funciona el fuego en el espacio?",
        retrieved_chunks=[]
    )
    assert res["persona_applied"] == "student"
    assert "pedagógica" in res["system_prompt"] or "Divulgador" in res["system_prompt"]
