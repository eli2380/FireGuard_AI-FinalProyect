# Ranuras para el backend (el frontend ya las muestra; hoy responde un servicio simulado en js/extras.js y js/pdf.js)
Configura `window.FG_CONFIG={API_URL:'https://servidor/api'}` en js/config.js y el frontend usa fetch real.
| Endpoint | Envía | Debe devolver | Dónde se muestra |
|---|---|---|---|
| POST /analyze | {text} | detected[{k,v}], missing[], needs[], similar[{id,matched[]}], answer, confidence, confidence_reason, inferred, predicted | Análisis · Resultado (4 pasos), Resumen de 30 s |
| GET /experiments, /experiments/:id | – | id, name, gravity, fuel, o2, pressure, temp, result, objective, method, authors, institution, year, source{title,url,verified}, data_url | Experimentos, Ficha, Comparador, Evidencia |
| POST /chat | {message} | answerable, sections[{title,text}], refs[] | Asistente IA |
| POST /coverage | {o2,pressure,temp} | covered, similar[], reason, confidence | Simulador · Estado y evidencia (gris rayada si covered=false) |
La confianza nunca se inventa en el frontend: se muestra solo si el backend la envía con su justificación.
