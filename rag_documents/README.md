# 📚 RAG Documents Knowledge Base — FireGuard Curie-X
**Corpus de Documentación Científica Oficial de NASA Physical Sciences Informatics (PSI)**

Esta carpeta contiene los documentos científicos, reportes finales, manuales de interpretación de datos (DoD), guías de requisitos de ciencia (SRD) y presentaciones técnicas de investigadores principales (PIs) de la NASA.

> [!NOTE]
> Todos los archivos han sido renombrados con el prefijo **`PSI-n_...`** correspondiente a su código oficial de investigación en el catálogo de NASA PSI (`psi.nasa.gov`), facilitando la identificación inmediata de la fuente y la citación de metadatos al recuperar fragmentos de texto en pipelines RAG.

---

## 1. Estructura de Carpetas

```text
rag_documents/
├── manifest.json                                              # Metadatos estructurados de todos los documentos
├── README.md                                                  # Este índice técnico
├── ACME_BRE_Burning_Rate_Emulator/                            # PSI-20 (7 documentos)
├── ACME_CFI-G_Coflow_and_Inverse_Flames/                      # PSI-159 (1 documento)
├── ACME_E-FIELD_Electric_Field_Flames/                        # PSI-22 (3 documentos)
├── BASS_Burning_and_Suppression_of_Solids/                    # PSI-26 (3 documentos)
├── BASS-II_Burning_and_Suppression_of_Solids_II/              # PSI-25 (3 documentos)
├── FLEX_Flame_Extinction_Experiment/                          # PSI-69 (1 documento)
├── FLEX-2_Flame_Extinction_Experiment_2/                      # PSI-68 (1 documento)
├── SAFFIRE-II_Spacecraft_Fire_Safety/                         # PSI-99 (1 documento)
├── SAME_Smoke_Aerosol_Measurement_Experiment/                 # PSI-102 (4 documentos)
└── SAME-R_Smoke_Aerosol_Measurement_Experiment_Reflight/      # PSI-101 (1 documento)
```

---

## 2. Catálogo Oficial de Documentos con Prefijo `PSI-n` (25 Archivos)

| Campaña | Formato | Tamaño | Nombre de Archivo con Prefijo `PSI-n` | Contenido Temático |
|---|---|---|---|---|
| **ACME BRE** | `PDF` | 5.7 MB | `PSI-20_BRE_final_report_20220201.pdf` | Reporte final oficial del quemador emulador de tasa de quemado. |
| **ACME BRE** | `PDF` | 1.5 MB | `PSI-20_ISS_Researchers_Guide_-_Combustion_In_Reduced_Gravity.pdf` | Guía de investigadores de la ISS para combustión en microgravedad. |
| **ACME BRE** | `PDF` | 716 KB | `PSI-20_ACME CSSCI paper 20220402.pdf` | Paper científico sobre radiación y soot en llamas esféricas. |
| **ACME BRE** | `PDF` | 716 KB | `PSI-20_BRE_data_interpretation_20220804.pdf` | Manual de interpretación de sensores, espectrómetros y flujos. |
| **ACME BRE** | `PDF` | 372 KB | `PSI-20_ACME_non-imaging_data_file_description.pdf` | Descripción de señales de fotodiodos y radiómetros. |
| **ACME BRE** | `DOCX`| 132 KB | `PSI-20_ACME-BRE_DoD.docx` | Definición de datos (Definition of Data). |
| **ACME BRE** | `DOCX`| 128 KB | `PSI-20_ACME-BRE_Test_Summary.docx` | Resumen de puntos de ensayo y matrices operacionales. |
| **ACME E-FIELD** | `PDF` | 3.4 MB | `PSI-22_E-FIELD Flames Final Report.pdf` | Reporte final de interacción entre campos eléctricos y llamas. |
| **ACME E-FIELD** | `PDF` | 1.6 MB | `PSI-22_Chien et al 2018 Electric-Field Effects on Flames in Microgravity.pdf` | Publicación de referencia sobre viento iónico en microgravedad. |
| **ACME E-FIELD** | `PDF` | 892 KB | `PSI-22_E-FIELD Flames data interpretation document.pdf` | Calibración de mallas de alto voltaje y corrientes iónicas. |
| **ACME CFI-G** | `PDF` | 3.8 MB | `PSI-159_Reports_FinalRpt_ACME.CFI-G.pdf` | Reporte final de llamas co-flujo e invertidas en microgravedad. |
| **BASS** | `PDF` | 4.5 MB | `PSI-26_ISS Denver 2013-BASS.pdf` | Presentación técnica plenaria sobre supresión de incendios en ISS. |
| **BASS** | `PDF` | 2.7 MB | `PSI-26_CI US National Meeting-BASS SIBAL talk.pdf` | Comportamiento del tejido algodón/fibra de vidrio (SIBAL). |
| **BASS** | `PDF` | 864 KB | `PSI-26_SRD_BASS.pdf` | Science Requirements Document original de la misión BASS. |
| **BASS-II** | `PDF` | 47 MB  | `PSI-25_BASS-II Summary Report.pdf` | Reporte maestro completo con los 6 equipos de investigación de BASS-II. |
| **BASS-II** | `PDF` | 1.1 MB | `PSI-25_SRD_BASS-II.pdf` | Documento de requerimientos científicos y materiales ensayados. |
| **BASS-II** | `DOCX`| 24 KB  | `PSI-25_BASS-II data FAQ.docx` | Preguntas frecuentes sobre telemetría y video de combustión. |
| **FLEX** | `DOCX`| 20 KB  | `PSI-69_FLEX DoD.docx` | Definición de datos de combustión de gotas en CIR. |
| **FLEX-2** | `PDF` | 980 KB | `PSI-68_FLEX-2 SRD Final.pdf` | Documento final de requerimientos científicos de gotas aisladas. |
| **SAFFIRE-II** | `DOCX`| 132 KB | `PSI-99_SAFFIRE-II DoD.docx` | Protocolo y definición de datos de incendios a escala de nave en Cygnus. |
| **SAME** | `PDF` | 3.6 MB | `PSI-102_SAME Final Science report 03 18 10 with papers attached.pdf` | Reporte científico de partículas de humo y precursores de fuego. |
| **SAME** | `PDF` | 244 KB | `PSI-102_SAME_Baseline Concept Description Document_001 Rev A.pdf` | Arquitectura del sensor de humo para cabinas espaciales. |
| **SAME** | `PPTX`| 11 MB  | `PSI-102_SAME ICES 2012 07 15 2012.pptx` | Presentación de conferencia ICES sobre pirólisis en cables. |
| **SAME** | `PPTX`| 5.4 MB | `PSI-102_SAME ICES 2013 07 15 final as presented.pptx`| Validación en vuelo de monitoreo de aerosoles en ISS. |
| **SAME-R** | `PDF` | 4.4 MB | `PSI-101_SAMER_Final 0602 2014.pdf` | Reporte final del re-vuelo SAME-R con sensores mejorados. |

---

## 3. Recomendaciones para el Pipeline de Ingesta RAG

1. **Extracción y Lectores:**
   - Para PDF: `pypdf`, `pymupdf` (fitz) o `pdfplumber`.
   - Para DOCX: `python-docx` o `unstructured`.
   - Para PPTX: `python-pptx` o `unstructured`.
2. **Chunking y Tamaño de Ventana:**
   - Tamaño de chunk: `800 - 1200 tokens`.
   - Solapamiento (Overlap): `150 - 200 tokens`.
3. **Inyección de Metadatos por Chunk:**
   Al vectorizar cada fragmento, inyectar desde `manifest.json`:
   ```python
   metadata = {
       "source": "NASA PSI",
       "investigation_id": doc["investigation_id"],
       "campaign": doc["campaign"],
       "filename": doc["filename"],
       "format": doc["format"]
   }
   ```
4. **Ventaja del Prefijo `PSI-n` en Inferencia:**
   Cuando el modelo LLM responde a una consulta citando fragmentos recuperados, el nombre del archivo contiene directamente el identificador `PSI-XX` (por ejemplo, `[Fuente: PSI-20_BRE_final_report_20220201.pdf]`), lo que permite vincular la respuesta directamente con la ficha de investigación de la base de datos sin pasos adicionales de post-procesamiento.
