"""
Unit tests for Curie's Persona-Adaptive RAG Engine (rag_persona_engine.py)
FireGuard Curie-X - NASA Space Apps Challenge 2026

Verifies dynamic adaptation according to the 4 requested modalities:
- Docencia (Teacher)
- Estudiantil (Student)
- Carrera (Aerospace / Engineering Professional)
- Investigación (Researcher)
Plus specialized scientific disciplines (Chemist, Physicist, Mathematician/AI).
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.bot.rag_persona_engine import (
    UserPersona,
    resolve_persona_from_area,
    get_persona_system_prompt,
    build_personalized_rag_prompt,
    PERSONA_SYSTEM_INSTRUCTIONS_ES
)

client = TestClient(app)


def test_resolve_persona_from_area_modalities():
    """Verifica que las 4 modalidades solicitadas por el usuario y las disciplinas técnicas se resuelvan correctamente."""
    # 1. Docencia
    assert resolve_persona_from_area("docencia") == UserPersona.TEACHER
    assert resolve_persona_from_area("Soy profesor de ciencias") == UserPersona.TEACHER
    assert resolve_persona_from_area(user_role="teacher") == UserPersona.TEACHER
    assert resolve_persona_from_area(question_text="Trabajo en enseñanza didáctica escolar") == UserPersona.TEACHER

    # 2. Estudiantil
    assert resolve_persona_from_area("estudiantil") == UserPersona.STEM_STUDENT
    assert resolve_persona_from_area("estudiante de bachillerato") == UserPersona.STEM_STUDENT
    assert resolve_persona_from_area(user_role="student") == UserPersona.STEM_STUDENT
    assert resolve_persona_from_area(question_text="Soy alumna de secundaria") == UserPersona.STEM_STUDENT

    # 3. Carrera Profesional / Ingeniería
    assert resolve_persona_from_area("carrera") == UserPersona.AEROSPACE_ENGINEER
    assert resolve_persona_from_area("ingeniería aeroespacial") == UserPersona.AEROSPACE_ENGINEER
    assert resolve_persona_from_area(user_role="professional") == UserPersona.AEROSPACE_ENGINEER
    assert resolve_persona_from_area(question_text="Trabajo en la industria de naves espaciales") == UserPersona.AEROSPACE_ENGINEER

    # 4. Investigación
    assert resolve_persona_from_area("investigacion") == UserPersona.RESEARCHER
    assert resolve_persona_from_area("investigación científica y posgrado") == UserPersona.RESEARCHER
    assert resolve_persona_from_area(user_role="researcher") == UserPersona.RESEARCHER
    assert resolve_persona_from_area(question_text="Estoy realizando mi tesis doctoral en combustión") == UserPersona.RESEARCHER

    # Disciplinas especializadas
    assert resolve_persona_from_area("química") == UserPersona.CHEMIST
    assert resolve_persona_from_area("física teórica") == UserPersona.PHYSICIST
    assert resolve_persona_from_area("computación e inteligencia artificial") == UserPersona.MATHEMATICIAN


def test_session_init_with_persona_and_greeting():
    """Verifica que al inicializar la sesión se emita la pregunta auditiva y se fije el perfil si se envió."""
    res = client.post("/api/v1/assistant/session/start", json={"language": "es", "user_area": "docencia"})
    assert res.status_code == 200
    data = res.json()
    assert data["applied_persona"] == "teacher"
    assert "soy Curie" in data["greeting_text"]
    assert "en qué área estás trabajando o estudiando" in data["voice_text"]


def test_assistant_ask_adapts_to_teacher():
    """Verifica la respuesta personalizada para el perfil de Docencia."""
    res = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "¿Cómo se comporta una llama en microgravedad con etileno al 21% de oxígeno?",
            "user_area": "docencia",
            "language": "es"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["applied_persona"] == "teacher"
    assert "Docencia" in data["plain_language_answer"] or "Aula" in data["plain_language_answer"]
    assert "alumnos" in data["plain_language_answer"].lower() or "clases" in data["plain_language_answer"].lower()
    assert data["outcome_tendency"] in ("sustained", "unstable", "extinguished", "insufficient_data")


def test_assistant_ask_adapts_to_student():
    """Verifica la respuesta personalizada para el perfil Estudiantil."""
    res = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "¿Por qué el fuego flota en el espacio?",
            "user_area": "estudiantil",
            "language": "es"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["applied_persona"] == "student"
    assert "esfera azul" in data["plain_language_answer"].lower()
    assert "manta" in data["plain_language_answer"].lower()
    assert "Artemis" in data["plain_language_answer"] or "Luna" in data["plain_language_answer"]


def test_assistant_ask_adapts_to_career_aerospace():
    """Verifica la respuesta personalizada para Carrera / Ingeniería Aeroespacial."""
    res = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "¿Cuáles son los riesgos de incendio con polímeros en microgravedad?",
            "user_area": "carrera",
            "language": "es"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["applied_persona"] == "aerospace_engineer"
    assert "ECLSS" in data["plain_language_answer"] or "ventilación" in data["plain_language_answer"]
    assert "NASA-STD-6001" in data["plain_language_answer"]


def test_assistant_ask_adapts_to_researcher():
    """Verifica la respuesta personalizada para el perfil de Investigación."""
    res = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "¿Cuáles son las limitaciones de los ensayos con quemadores porosos?",
            "user_area": "investigación",
            "language": "es"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["applied_persona"] == "researcher"
    assert "Knowledge Gap" in data["plain_language_answer"] or "gravedad parcial" in data["plain_language_answer"]


def test_build_personalized_rag_prompt_structure():
    """Verifica la construcción del prompt RAG con regla de oro y citas."""
    chunks = [
        {
            "source": "PSI-20_BRE_final_report_20220201.pdf",
            "investigation_id": "BRE",
            "text": "Porous burner simulating PMMA pyrolysis in microgravity."
        }
    ]
    prompt_dict = build_personalized_rag_prompt(
        user_persona="aerospace_engineer",
        query="¿Qué riesgos tienen los ductos de cabina?",
        retrieved_chunks=chunks
    )
    assert prompt_dict["persona_applied"] == "aerospace_engineer"
    assert "ECLSS" in prompt_dict["system_prompt"]
    assert "REGLA DE ORO RAG" in prompt_dict["system_prompt"]
    assert "PSI-20_BRE_final_report_20220201.pdf" in prompt_dict["user_message"]
