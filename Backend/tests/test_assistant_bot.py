import io
import pytest

from app.bot.condition_extractor import extract_conditions_from_text


def test_condition_extractor_free_text():
    text = "Methane fire inside lunar habitat with 30% oxygen and low flow"
    conditions = extract_conditions_from_text(text)

    assert conditions.fuel == "Methane"
    assert conditions.oxygen_percentage == 30.0
    assert conditions.gravity_level == "1/6 g"
    assert "Low" in (conditions.flow_velocity or "")

    # Gravity should be tagged as inferred because of "lunar habitat"
    grav_item = next(i for i in conditions.items if i.variable == "gravity_level")
    assert grav_item.source == "inferred"


def test_condition_extractor_with_overrides():
    text = "Fuego en cabina"
    overrides = {
        "fuel": "Heptane",
        "oxygen_percentage": 25.5,
        "gravity_level": "Microgravity"
    }
    conditions = extract_conditions_from_text(text, overrides=overrides)

    assert conditions.fuel == "Heptane"
    assert conditions.oxygen_percentage == 25.5
    assert conditions.gravity_level == "Microgravity"


@pytest.fixture
def populated_dataset_for_bot(client):
    csv_content = (
        b"Investigation,Experiment,Fuel,O2,Pressure_kPa,Flow_Rate,Gravity,Result\n"
        b"BRE,BRE-01,Methane,21.0,101.3,5.0,Microgravity,sustained\n"
        b"BRE,BRE-02,Methane,30.0,101.3,0.0,Microgravity,sustained\n"
        b"FLEX,FLEX-01,Heptane,18.0,95.0,2.5,Microgravity,extinguished\n"
        b"CFI-G,21088 L1,Ethane,21.0,101.3,0.0,Microgravity,sustained\n"
        b"CFI-G,21112 H1,Propane,21.0,101.3,0.0,Microgravity,sustained\n"
    )
    files = {"file": ("bot_test_data.csv", io.BytesIO(csv_content), "text/csv")}
    upload_res = client.post("/api/files/analyze", files=files)
    assert upload_res.status_code == 200
    return upload_res.json()["dataset_id"]


def test_assistant_ask_with_matching_evidence(client, populated_dataset_for_bot):
    payload = {
        "question": "What is the behavior of a methane fire in microgravity with 21% oxygen?",
        "max_evidence_count": 3
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["sufficiency_status"] == "SUFFICIENT"
    assert data["confidence"] in ("HIGH", "MEDIUM")
    assert data["detected_conditions"]["fuel"] == "Methane"
    assert data["detected_conditions"]["oxygen_percentage"] == 21.0
    assert len(data["evidence_used"]) >= 1

    # Verify epistemic honesty in claims
    assert len(data["claims"]) > 0
    valid_statuses = {"OBSERVED", "INFERRED", "PREDICTED", "UNKNOWN"}
    for claim in data["claims"]:
        assert claim["epistemic_status"] in valid_statuses
        assert len(claim["statement"]) > 5

    # Check answers exist
    assert len(data["plain_language_answer"]) > 20
    assert len(data["technical_view"]) > 20
    assert data["outcome_tendency"] in ("sustained", "unstable", "extinguished")


def test_assistant_ask_no_data(client, populated_dataset_for_bot):
    payload = {
        "question": "How does kerosene burn in 80% oxygen under martian gravity?"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    # Should report no data or insufficient data
    assert data["sufficiency_status"] in ("NO_DATA", "INSUFFICIENT")
    assert data["confidence"] in ("NO_DATA", "LOW")
    assert len(data["knowledge_gaps"]) >= 1


def test_assistant_models_endpoint(client):
    res = client.get("/api/assistant/models")
    assert res.status_code == 200
    data = res.json()
    assert "configured_fallback_models" in data
    assert len(data["configured_fallback_models"]) >= 2
    assert "gemini-3.8-flash" in data["configured_fallback_models"]


def test_assistant_colloquial_and_vague_query(client, populated_dataset_for_bot):
    # Pregunta vaga y coloquial exactamente como la planteó el usuario
    payload = {
        "question": "Oe decime algunos experimentos que se caractericen con fuego de metano en microgravedad con oxigeno d bajo porcentaje al igual que el flujo"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["sufficiency_status"] == "SUFFICIENT"
    assert data["detected_conditions"]["fuel"] == "Methane"
    assert data["detected_conditions"]["gravity_level"] == "Microgravity"
    assert data["detected_conditions"]["oxygen_level"] == "low"
    assert "Low" in (data["detected_conditions"]["flow_velocity"] or "")
    assert data["overall_match_percentage"] > 70

    # Verificar que el mensaje es conversacional y menciona el porcentaje de coincidencia
    plain = data["plain_language_answer"]
    assert "Claro" in plain or "coinciden" in plain or "experimento" in plain
    assert "%" in plain
    assert len(data["evidence_used"]) >= 1
    assert data["evidence_used"][0]["match_percentage"] > 70


def test_curie_session_onboarding_and_voice(client):
    """Prueba el flujo de onboarding auditivo de Curie y selección de idioma."""
    res_es = client.post("/api/assistant/session/start", json={"language": "es"})
    assert res_es.status_code == 200
    data_es = res_es.json()
    assert "Curie" in data_es["greeting_text"]
    assert "¿me podrías decir en qué área estás trabajando o estudiando?" in data_es["prompt_question"]
    assert "Curie" in data_es["voice_text"]
    assert data_es["language"] == "es"

    res_en = client.post("/api/assistant/session/start", json={"language": "en"})
    assert res_en.status_code == 200
    data_en = res_en.json()
    assert "Curie" in data_en["greeting_text"]
    assert "what area you are working in or studying?" in data_en["prompt_question"]
    assert data_en["language"] == "en"


def test_curie_career_recommendation_and_weaknesses(client, populated_dataset_for_bot):
    """Prueba la conexión interdisciplinaria con la carrera del usuario y debilidades del ensayo."""
    payload = {
        "question": "Yo estudio ingeniería en computación, ¿de qué manera puedo aplicar lo aprendido de estos experimentos con mi carrera? Dame ideas de investigaciones",
        "user_area": "Ingeniería en Computación",
        "language": "es"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["user_area"] == "Ingeniería en Computación / IA"
    assert "voice_text" in data
    assert len(data["voice_text"]) > 10

    # Verificar generación de propuestas de investigación adaptadas
    assert len(data["research_ideas"]) >= 1
    idea = data["research_ideas"][0]
    assert "PINNs" in idea["title"] or "Neuronal" in idea["title"] or "Computadora" in idea["title"]
    assert len(idea["nasa_connection"]) > 10

    # Verificar debilidades y fortalecimiento de ensayos
    assert len(data["weaknesses_and_strengthening"]) >= 1


def test_curie_reactive_ui_chart_generation(client, populated_dataset_for_bot):
    """Prueba la detección de variables y emisión de acción de gráfica reactiva para el frontend."""
    payload = {
        "question": "Muestrame una grafica comparando la diferencia de oxigeno entre los experimentos de metano",
        "language": "es"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["ui_action"] is not None
    assert data["ui_action"]["action_type"] == "SHOW_CHART"
    assert data["ui_action"]["chart_type"] == "BAR_COMPARISON"
    assert len(data["ui_action"]["data_points"]) >= 2
    assert "Oxígeno" in data["ui_action"]["y_label"] or "O2" in data["ui_action"]["y_label"]


def test_curie_finalize_and_pdf_download(client, populated_dataset_for_bot):
    """Prueba la finalización de sesión y generación del informe ejecutivo descargable."""
    # 1. Iniciar sesión y hacer una consulta
    init_res = client.post("/api/assistant/session/start", json={"language": "es", "user_area": "Química"})
    session_id = init_res.json()["session_id"]

    client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "¿Cómo se comporta el metano a 21% de oxígeno en microgravedad?"
    })

    # 2. Finalizar sesión
    fin_res = client.post(f"/api/assistant/session/{session_id}/finalize")
    assert fin_res.status_code == 200
    assert "¿Deseas un reporte de los datos compartidos en esta sesión?" in fin_res.json()["prompt_text"]

    # 3. Descargar PDF / HTML ejecutivo
    pdf_res = client.get(f"/api/assistant/session/{session_id}/report-pdf")
    assert pdf_res.status_code == 200
    assert len(pdf_res.content) > 100
    # Comprobar que no es un chat plano sino un reporte científico
    content_str = pdf_res.content.decode("utf-8", errors="ignore")
    assert "FIREGUARD AI" in content_str or pdf_res.content.startswith(b"%PDF")


def test_assistant_psi_investigation_query(client, populated_dataset_for_bot):
    """Verifica que preguntar por 'la investigación psi 159' reconozca CFI-G y recupere experimentos del proyecto."""
    payload = {
        "question": "me gustaría que me hables un poco sobre la investigación psi 159",
        "language": "es"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    # Detección de la investigación
    assert data["detected_conditions"]["investigation"] == "CFI-G"
    assert data["detected_conditions"]["investigation_psi_id"] == "PSI-159"

    # Suficiencia y recuperación de datos de la investigación
    assert data["sufficiency_status"] == "SUFFICIENT"
    assert "CFI-G" in data["plain_language_answer"] or "PSI-159" in data["plain_language_answer"]
    assert "no poseo la información" not in data["plain_language_answer"].lower()
    # Comprobar tono pedagógico fluido
    assert "burbuja" in data["plain_language_answer"].lower() or "llamas frías" in data["plain_language_answer"].lower()


def test_assistant_psy_phonetic_normalization(client, populated_dataset_for_bot):
    """Verifica robustez acústica ante transcripciones fonéticas del navegador como 'psy veintidós' o 'psy 20'."""
    payload = {
        "question": "cuéntame de la investigación psy veintidós",
        "language": "es"
    }
    res = client.post("/api/assistant/ask", json=payload)
    assert res.status_code == 200
    data = res.json()

    # Detección fonética normalizada a E-FIELD / PSI-22
    assert data["detected_conditions"]["investigation"] == "E-FIELD"
    assert data["detected_conditions"]["investigation_psi_id"] == "PSI-22"
    assert "E-FIELD" in data["plain_language_answer"] or "PSI-22" in data["plain_language_answer"]
    assert "campos eléctricos" in data["plain_language_answer"].lower() or "electricidad" in data["plain_language_answer"].lower()


def test_assistant_direct_pdf_request_in_chat(client, populated_dataset_for_bot):
    """Verifica que solicitar el PDF directamente en el chat genere y entregue el reporte de inmediato."""
    # 1. Iniciar sesión y realizar una consulta de combustible
    init_res = client.post("/api/assistant/session/start", json={"language": "es", "user_area": "Química"})
    session_id = init_res.json()["session_id"]

    client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "¿Cómo se comporta el metano a 21% de oxígeno en microgravedad?"
    })

    # 2. Solicitar el PDF directamente por chat en cualquier momento
    pdf_ask_res = client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "por favor me puedes dar el reporte en pdf con los datos discutidos?"
    })
    assert pdf_ask_res.status_code == 200
    pdf_data = pdf_ask_res.json()

    # Comprobar acción de descarga UI en el chat
    assert pdf_data["ui_action"] is not None
    assert pdf_data["ui_action"]["action_type"] == "DOWNLOAD_REPORT"
    assert f"/api/v1/assistant/session/{session_id}/report-pdf" in pdf_data["ui_action"]["description"]
    assert "### 📄 Tu Reporte Ejecutivo de la NASA está listo" in pdf_data["plain_language_answer"]
    assert "report-pdf" in pdf_data["plain_language_answer"]

    # 3. Comprobar que el endpoint del reporte responde con el archivo
    report_res = client.get(f"/api/assistant/session/{session_id}/report-pdf")
    assert report_res.status_code == 200
    assert len(report_res.content) > 100


def test_assistant_career_followup_no_intro_repetition(client, populated_dataset_for_bot):
    """Verifica que una pregunta de seguimiento de carrera vaya al grano sin repetir la analogía elemental del fuego."""
    init_res = client.post("/api/assistant/session/start", json={"language": "es", "user_area": "Ingeniería en Computación"})
    session_id = init_res.json()["session_id"]

    # Consulta inicial sobre etileno
    client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "¿Cómo se comporta el etileno en microgravedad?"
    })

    # Pregunta de seguimiento a la carrera
    career_res = client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "y cómo puedo aplicar esto a mi carrera",
        "user_area": "Ingeniería en Computación"
    })
    assert career_res.status_code == 200
    career_data = career_res.json()

    answer = career_data["plain_language_answer"]
    # Debe tener la sección estructurada directa
    assert "### 🎯 Conexión con tu Especialidad" in answer
    assert "#### 💡 Propuesta de Investigación Aplicada" in answer
    # NO debe repetir la analogía elemental introductoria de 1g vs 0g
    assert "En la Tierra, el fuego siempre busca subir" not in answer


def test_assistant_structured_multicondition_experiment_search(client, populated_dataset_for_bot):
    """Verifica que una búsqueda paramétrica compleja (oxígeno alto, combustión baja, presión media, fuera de la tierra):
    1. Extraiga gravedad Microgravedad (sin confundir 'fuera de la tierra' con 1 g).
    2. Entregue porcentaje de coincidencia específico por experimento.
    3. Ofrezca resumen individual detallado de cada ensayo.
    4. Evalué comparativamente los ensayos.
    5. No repita la introducción elemental de 'En la Tierra el fuego busca subir...'.
    6. Genere la acción de interfaz SHOW_CHART con los puntos de datos comparativos.
    """
    res = client.post("/api/assistant/ask", json={
        "question": "me gustaría centrarme en proyectos que tengan un oxígeno alto pero una combustión baja y una presión media que sean experimentos que se hayan realizado fuera de la tierra",
        "language": "es"
    })
    assert res.status_code == 200
    data = res.json()

    # Detección de condiciones
    conds = data["detected_conditions"]
    assert conds["gravity_level"] == "Microgravity"
    assert conds["outcome_filter"] == "extinguished"

    # Estructura del mensaje en 4 fases
    plain = data["plain_language_answer"]
    assert "En la Tierra, el fuego siempre busca subir" not in plain
    assert "### 🎯 Experimentos de la NASA Encontrados" in plain
    assert "cumple con una coincidencia del" in plain
    assert "%" in plain
    assert "### 🔬 Resumen Específico de Cada Ensayo" in plain
    assert "### ⚖️ Evaluación Comparativa de los Ensayos" in plain

    # Gráfica reactiva emitida
    assert data["ui_action"] is not None
    assert data["ui_action"]["action_type"] == "SHOW_CHART"
    assert len(data["ui_action"]["data_points"]) >= 2
    assert "Oxígeno" in data["ui_action"]["y_label"] or "O2" in data["ui_action"]["y_label"]


def test_assistant_followup_mini_summary_of_shown_experiments(client, populated_dataset_for_bot):
    """Verifica que una pregunta de seguimiento pidiendo mini resumen y explicación de coincidencia:
    1. Reutilice los experimentos previamente presentados en la sesión.
    2. Explique de qué trata la investigación pedagógicamente sin repetir la plantilla de 4 fases de búsqueda.
    3. Justifique punto por punto por qué coinciden con el oxígeno alto, microgravedad, presión media y autoextinción.
    4. Concluya con el principio físico clave y no duplique gráficos reactivos innecesarios.
    """
    # 1. Iniciar sesión y realizar búsqueda paramétrica
    init_res = client.post("/api/assistant/session/start", json={"language": "es"})
    assert init_res.status_code == 200
    session_id = init_res.json()["session_id"]

    search_res = client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "me gustaría centrarme en proyectos que tengan un oxígeno alto pero una combustión baja y una presión media que sean experimentos que se hayan realizado fuera de la tierra",
        "language": "es"
    })
    assert search_res.status_code == 200
    search_data = search_res.json()
    assert len(search_data["evidence_used"]) >= 1

    # 2. Enviar pregunta de seguimiento conversacional
    followup_res = client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "quiero que un mini resumen si de qué tratan estos experimentos que me mostraste por qué coinciden con mi búsqueda",
        "language": "es"
    })
    assert followup_res.status_code == 200
    followup_data = followup_res.json()

    ans = followup_data["plain_language_answer"]
    # Debe contener la estructura de mini resumen
    assert "### 💡 Mini Resumen: ¿De qué tratan y por qué coinciden con tu búsqueda?" in ans
    assert "#### 1. ¿De qué tratan en esencia estos ensayos" in ans
    assert "#### 2. Resumen Específico de Cada Ensayo Mostrado:" in ans
    assert "#### 3. ¿Por qué coinciden exactamente con tus criterios de búsqueda?" in ans
    assert "Entorno fuera de la Tierra (Microgravedad)" in ans
    assert "Oxígeno Alto" in ans
    assert "Presión Media de Cabina" in ans
    assert "Baja Combustión y Autoextinción" in ans
    assert "Conclusión clave:" in ans

    # NO debe repetir la plantilla de búsqueda paramétrica ni redibujar gráfica
    assert "### 🎯 Experimentos de la NASA Encontrados" not in ans
    assert "cumple con una coincidencia del" not in ans
    assert followup_data["ui_action"] is None
    assert followup_data["outcome_tendency"] == "summary_provided"


def test_assistant_earth_gravity_inquiry_honesty(client, populated_dataset_for_bot):
    """Verifica que una consulta solicitando incendios en la Tierra (1 g):
    1. Detecte correctamente '1 g'.
    2. No devuelva falsos positivos de microgravedad fingiendo que coinciden.
    3. Explique con honestidad científica que el catálogo de NASA PSI es exclusivo de microgravedad.
    4. Explique la diferencia física entre la flotabilidad en la Tierra y la difusión en microgravedad.
    """
    res = client.post("/api/assistant/ask", json={
        "question": "quiero que me muestre experimentos que se hayan realizado cuando el incendio suceda siempre dentro de la tierra",
        "language": "es"
    })
    assert res.status_code == 200
    data = res.json()

    assert data["detected_conditions"]["gravity_level"] == "1 g"
    assert data["sufficiency_status"] in ("NO_DATA", "INSUFFICIENT")
    assert len(data["evidence_used"]) == 0

    ans = data["plain_language_answer"]
    assert "Ensayos de Combustión en la Tierra (1 g) vs. Catálogo de la NASA" in ans
    assert "microgravedad" in ans
    assert "flotabilidad" in ans


def test_assistant_followup_explain_each_trial_colloquial(client, populated_dataset_for_bot):
    """Verifica que la frase exacta del usuario:
    'sí pero quiero que me expliques cada uno de los experimentos que me estás mostrando como un mini resumen'
    se reconozca como intención de mini resumen, no como confirmación de reporte ni como nueva búsqueda,
    y devuelva el resumen de cada ensayo."""
    init_res = client.post("/api/assistant/session/start", json={"language": "es"})
    session_id = init_res.json()["session_id"]

    # 1. Búsqueda previa
    client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "¿Cómo se comporta el etileno en microgravedad con alto oxígeno?",
        "language": "es"
    })

    # 2. Pregunta de seguimiento exacta del usuario
    res = client.post("/api/assistant/ask", json={
        "session_id": session_id,
        "question": "sí pero quiero que me expliques cada uno de los experimentos que me estás mostrando como un mini resumen",
        "language": "es"
    })
    assert res.status_code == 200
    data = res.json()

    ans = data["plain_language_answer"]
    assert "### 💡 Mini Resumen: ¿De qué tratan y por qué coinciden con tu búsqueda?" in ans
    assert "#### 2. Resumen Específico de Cada Ensayo Mostrado:" in ans
    assert "cumple con una coincidencia del" not in ans
    assert data["ui_action"] is None
    assert data["outcome_tendency"] == "summary_provided"





