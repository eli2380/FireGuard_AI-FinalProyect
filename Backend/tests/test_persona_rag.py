"""
Unit tests for Curie's Persona-Adaptive RAG Engine, Natural Tone, and Finalize/Report Flow
FireGuard Curie-X - NASA Space Apps Challenge 2026

Verifies:
1. Dynamic resolution across the 4 user modalities (docencia, estudiantil, carrera, investigación).
2. Natural conversational flow: NO repetitive greetings ("Hola, soy Curie") in multi-turn responses.
3. Personalization on demand: career/discipline connections are ONLY injected when explicitly requested.
4. Robust detection of colloquial, slang, and vague terminology.
5. Session finalization and executive PDF report workflow:
   - Confirmation prompt upon finishing.
   - Acceptance ("Sí") provides structured PDF download.
   - Decline ("No") delivers cordial farewell and restores/resets the chat.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.bot.rag_persona_engine import (
    UserPersona,
    resolve_persona_from_area,
    get_persona_system_prompt,
    build_personalized_rag_prompt
)
from app.bot.condition_extractor import extract_conditions_from_text, extract_user_intents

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
    """Verifica que el saludo formal de Curie solo se emita en el inicio de la sesión."""
    res = client.post("/api/v1/assistant/session/start", json={"language": "es", "user_area": "docencia"})
    assert res.status_code == 200
    data = res.json()
    assert data["applied_persona"] == "teacher"
    assert "soy Curie" in data["greeting_text"]
    assert "en qué área estás trabajando o estudiando" in data["voice_text"]


def test_natural_tone_no_repeated_greeting_in_answers():
    """Verifica que Curie hable de forma natural y directa sin repetir 'Hola, soy Curie' en cada respuesta."""
    res = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "¿A qué porcentaje de oxígeno se apaga el etileno en microgravedad?",
            "user_area": "docencia",
            "language": "es"
        }
    )
    assert res.status_code == 200
    data = res.json()
    plain = data["plain_language_answer"]
    voice = data["voice_text"]

    # NO debe comenzar con el saludo robótico repetitivo
    assert not plain.startswith("Hola, soy Curie")
    assert not plain.startswith("¡Hola! Soy Curie")
    assert not voice.startswith("Hola, soy Curie")
    # Debe ser conversacional y directo
    assert "experimento" in plain.lower() or "catálogo" in plain.lower() or "etileno" in plain.lower()


def test_career_connection_only_on_demand():
    """Verifica que la conexión con el área o carrera solo ocurra cuando el usuario lo solicite expresamente."""
    # Caso 1: Pregunta científica normal de un docente -> NO debe forzar banners de docencia ni ideas de carrera
    res_normal = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "¿Qué diferencia hay entre la combustión con etileno y con metano en microgravedad?",
            "user_area": "docencia",
            "language": "es"
        }
    )
    assert res_normal.status_code == 200
    data_normal = res_normal.json()
    assert len(data_normal["research_ideas"]) == 0
    assert "Enfoque para el Aula" not in data_normal["plain_language_answer"]

    # Caso 2: El usuario solicita explícitamente vincular los experimentos con su área/docencia
    res_connected = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "¿Y cómo podría conectar esto con mi área en docencia para mis clases en el aula?",
            "user_area": "docencia",
            "language": "es"
        }
    )
    assert res_connected.status_code == 200
    data_connected = res_connected.json()
    assert data_connected["applied_persona"] == "teacher"
    assert "Aula" in data_connected["plain_language_answer"] or "Docencia" in data_connected["plain_language_answer"]
    assert "alumnos" in data_connected["plain_language_answer"].lower() or "clases" in data_connected["plain_language_answer"].lower()


def test_colloquial_and_vague_language_detection():
    """Verifica que el extractor reconozca lenguaje coloquial, informal y términos vagos."""
    colloquial_q = "se prende fuego un plástico allá arriba en la estación sin viento"
    conds = extract_conditions_from_text(colloquial_q)

    assert conds.fuel == "PMMA"  # plástico -> PMMA
    assert conds.gravity_level == "Microgravity"  # allá arriba en la estación -> Microgravity
    assert conds.flow_velocity == "0 cm/s (Quiescent)"  # sin viento -> 0 cm/s


def test_session_finalize_flow_accept_report():
    """Verifica el flujo cuando el usuario pide finalizar y ACEPTA el reporte PDF."""
    init_res = client.post("/api/v1/assistant/session/start", json={"language": "es", "user_area": "carrera"})
    session_id = init_res.json()["session_id"]

    # 1. El usuario pide finalizar el chat
    fin_res = client.post(f"/api/v1/assistant/session/{session_id}/finalize")
    assert fin_res.status_code == 200
    fin_data = fin_res.json()
    assert "¿Deseas un reporte" in fin_data["prompt_text"]
    assert fin_data["can_generate_pdf"] is True

    # 2. El usuario dice que SÍ (vía endpoint de decisión o chat)
    dec_res = client.post(
        f"/api/v1/assistant/session/{session_id}/finalize-decision",
        json={"wants_report": True}
    )
    assert dec_res.status_code == 200
    dec_data = dec_res.json()
    assert dec_data["wants_report"] is True
    assert "/report-pdf" in dec_data["pdf_download_url"]
    assert "reporte ejecutivo en PDF" in dec_data["message"]

    # 3. Descarga efectiva del PDF estructurado
    pdf_res = client.get(f"/api/v1/assistant/session/{session_id}/report-pdf")
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] in ("application/pdf", "text/html; charset=utf-8")
    assert len(pdf_res.content) > 500


def test_session_finalize_flow_decline_report_resets_chat():
    """Verifica el flujo cuando el usuario NO desea el reporte PDF: despedida cordial y reseteo del chat."""
    init_res = client.post("/api/v1/assistant/session/start", json={"language": "es", "user_area": "investigación"})
    session_id = init_res.json()["session_id"]

    # El usuario hace una pregunta para poblar el mini-chat
    client.post(
        "/api/v1/assistant/ask",
        json={"question": "¿Qué materiales se probaron?", "session_id": session_id}
    )

    # El usuario rechaza el reporte
    dec_res = client.post(
        f"/api/v1/assistant/session/{session_id}/finalize-decision",
        json={"wants_report": False}
    )
    assert dec_res.status_code == 200
    dec_data = dec_res.json()
    assert dec_data["wants_report"] is False
    assert dec_data["chat_reset"] is True
    assert "Hasta pronto" in dec_data["message"] or "restaurado" in dec_data["message"]


def test_session_finalize_via_chat_message():
    """Verifica el flujo conversacional directo en el mini-chat: finalizar por texto y responder sí/no."""
    init_res = client.post("/api/v1/assistant/session/start", json={"language": "es"})
    session_id = init_res.json()["session_id"]

    # El usuario escribe "finalizar chat"
    res1 = client.post(
        "/api/v1/assistant/ask",
        json={"question": "quiero terminar el chat", "session_id": session_id}
    )
    assert res1.status_code == 200
    assert "¿Deseas un reporte" in res1.json()["plain_language_answer"]

    # El usuario responde en el chat "sí por favor dame el pdf"
    res2 = client.post(
        "/api/v1/assistant/ask",
        json={"question": "sí por favor quiero el reporte", "session_id": session_id}
    )
    assert res2.status_code == 200
    assert "report-pdf" in res2.json()["plain_language_answer"] or res2.json()["ui_action"]["action_type"] == "DOWNLOAD_REPORT"


def test_onboarding_specialty_declaration_response():
    """Verifica que decir 'estoy especializada en lo que el área de química' configure el perfil cálidamente sin error de catálogo."""
    init_res = client.post("/api/v1/assistant/session/start", json={"language": "es"})
    session_id = init_res.json()["session_id"]

    res = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": "estoy especializada en lo que el área de química",
            "session_id": session_id
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["applied_persona"] == "chemist"
    assert "configurado tu perfil" in data["plain_language_answer"].lower()
    assert "no poseo la información" not in data["plain_language_answer"].lower()


def test_conversational_greetings_and_noise_handling():
    """Verifica que 'hola' y fragmentos como 'todos los días' respondan con cortesía y solicitud de clarificación."""
    # Saludo cordial
    res_greet = client.post(
        "/api/v1/assistant/ask",
        json={"question": "¡Hola buenos días!"}
    )
    assert res_greet.status_code == 200
    assert "soy curie" in res_greet.json()["plain_language_answer"].lower()
    assert "no poseo la información" not in res_greet.json()["plain_language_answer"].lower()

    # Fragmento vago / ruido
    res_noise = client.post(
        "/api/v1/assistant/ask",
        json={"question": "todos los días"}
    )
    assert res_noise.status_code == 200
    assert "claridad" in res_noise.json()["plain_language_answer"].lower() or "disculpa" in res_noise.json()["plain_language_answer"].lower()
    assert "no poseo la información" not in res_noise.json()["plain_language_answer"].lower()
