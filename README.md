# Kit de Coordinación Docente y Uso Responsable de la IA (`ai-education-coordination-kit`)

[![Tests](https://github.com/alexmontejodeluna/ai-education-coordination-kit/actions/workflows/tests.yml/badge.svg)](https://github.com/alexmontejodeluna/ai-education-coordination-kit/actions/workflows/tests.yml)
[![Licencia: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](pyproject.toml)
[![EU AI Act](https://img.shields.io/badge/EU%20AI%20Act-Art.%204%20%26%20Anexo%20III-informational.svg)](docs/guia_uso_ia_aula.md)

Kit técnico y de coordinación académica para centros de Formación Profesional y Escuelas de Negocios que combina **tres piezas accionables y reproducibles**:

1. **Auditoría empírica de falsos positivos en detectores de texto IA (`n = 160`)** usando corpus públicos anteriores a ChatGPT (`google-deepmind/xquad` y `pszemraj/simple_wikipedia`), corrección gramatical local y perplejidad neural real en CPU (`Qwen2.5-1.5B` con `llama.cpp`) más estilometría.
2. **Simulador bayesiano exacto de cohortes y Guía de Uso de la IA en el Aula** ([`docs/guia_uso_ia_aula.md`](docs/guia_uso_ia_aula.md)), con **Semáforo de uso (Niveles 0 / 1 / 2)**, defensa oral de verificación de 5 minutos y encaje en el **Reglamento (UE) 2024/1689 (EU AI Act, Art. 4 y Anexo III)**.
3. **Plano modular de programa formativo de IA para empresas y puente técnico** ([`docs/programa_ia_empresas.md`](docs/programa_ia_empresas.md) + [`program_blueprint/executive_ai_program.yaml`](program_blueprint/executive_ai_program.yaml)): 6 módulos y 3 itinerarios (**16 h / 32 h / 60 h**, **60,83 %** práctica real) validados por contrato Pydantic.

![Auditoría de falsos positivos en detectores de texto IA y falsas acusaciones en cohorte](assets/detector_false_positives_overview.png)

---

## 1. Procedencia de datos (cero alumnado real)

- **80 pasajes humanos previos a ChatGPT (licencia pública CC BY-SA):**
  - `human_standard` (`n = 40`): 20 en inglés y 20 en español paralelos de [`google-deepmind/xquad`](https://github.com/google-deepmind/xquad) (ACL 2020).
  - `human_simple_l2` (`n = 40`): 40 artículos en inglés simplificado de [`pszemraj/simple_wikipedia`](https://huggingface.co/datasets/pszemraj/simple_wikipedia) (*snapshot* `20220301.simple`, anterior al lanzamiento de ChatGPT en noviembre de 2022), usado como **proxy público de escritura sencilla / L2** sin recurrir a textos privados de estudiantes.
- **40 pasajes humanos con corrección gramatical (`human_grammar_polished`):** ediciones ortotipográficas y gramaticales generadas localmente con `Qwen2.5-3B-Instruct` sobre los 40 textos estándar conservando los hechos originales.
- **40 pasajes generados por IA (`ai_generated`):** 20 en inglés y 20 en español generados localmente con `Qwen2.5-3B-Instruct` sobre temas enciclopédicos equivalentes sin copiar el texto original.
- **Ningún dato ni trabajo real de alumnado ha sido utilizado en este proyecto.**

---

## 2. Resultados reproducibles de la auditoría (`n = 160`)

Cifras verificadas desde [`results/detector_audit.json`](results/detector_audit.json) (`scoring_model`: `Qwen2.5-1.5B-Instruct Q4_K_M`, `llama-perplexity.exe`, `n_ctx = 32`, todos los fragmentos):

### Distribuciones medidas por grupo (`n = 40` por grupo)

| Grupo (`n = 40`) | Perplejidad mediana (`Qwen2.5-1.5B`) | IQR Perplejidad | Burstiness CV medio | TTR medio |
|---|---:|---:|---:|---:|
| `human_standard` *(XQuAD EN+ES pre-2021)* | **10,13** | `[8,14, 15,97]` | `0,337` | `0,639` |
| `human_simple_l2` *(SimpleWiki pre-2022)* | **10,45** | `[7,97, 13,49]` | `0,472` | `0,585` |
| `human_grammar_polished` *(Humano + gramática)* | **10,67** | `[7,85, 14,84]` | `0,343` | `0,642` |
| `ai_generated` *(Qwen2.5-3B EN+ES)* | **7,61** | `[6,38, 8,62]` | `0,269` | `0,688` |

### El dilema imposible entre recall de IA y falsos positivos humanos

El detector combinado (`combined_detector`, regresión logística entrenada **solo** con `human_standard` vs `ai_generated`, evaluando fuera de muestra `human_simple_l2` y `human_grammar_polished`) obtiene un `ROC-AUC` global de **`0,8748`** (`IC 95 %: [0,8182, 0,9274]`), frente a **`0,7592`** con perplejidad neural sola (`[0,6755, 0,8348]`) y **`0,4802`** con estilometría pura (`[0,3606, 0,5912]`, indistinguible del azar). Sin embargo, ningún punto de corte sirve para sancionar:

| Detector / Punto de operación | Recall IA (`TPR`) | FPR `human_standard` | FPR `human_simple_l2` | FPR `human_grammar_polished` |
|---|---:|---:|---:|---:|
| Estilometría pura @ `85 %` recall IA | `85,0 %` (`34/40`) | `87,5 %` (`35/40`) | `92,5 %` (`37/40`) | `87,5 %` (`35/40`) |
| Perplejidad `Qwen-1.5B` @ `5 %` FPR est. | **`25,0 %`** (`10/40`) | `5,0 %` (`2/40`) | `2,5 %` (`1/40`) | **`10,0 %`** (`4/40`) |
| Perplejidad `Qwen-1.5B` @ `85 %` recall IA | `85,0 %` (`34/40`) | **`50,0 %`** (`20/40`) | **`42,5 %`** (`17/40`) | **`45,0 %`** (`18/40`) |
| Detector combinado @ `5 %` FPR est. | **`27,5 %`** (`11/40`) | `5,0 %` (`2/40`) | `0,0 %` (`0/40`) | **`7,5 %`** (`3/40`) |
| Detector combinado @ `85 %` recall IA | `85,0 %` (`34/40`) | **`37,5 %`** (`15/40`) | **`10,0 %`** (`4/40`) | **`37,5 %`** (`15/40`) |

> **Observación empírica honesta:** mientras la perplejidad neural pura ya dispara al **`42,5 %`** (`17/40`) los falsos positivos sobre Simple Wikipedia (`human_simple_l2`), en el detector combinado esa tasa baja al **`10,0 %`** porque los artículos de Simple Wikipedia en nuestro corte mostraron una varianza superior de longitud oracional (`CV = 0,472` vs `0,269` en IA) y menor diversidad léxica (`TTR = 0,585` vs `0,688`), mientras que la **corrección gramatical** elevó las falsas alarmas al **`7,5 %`–`10,0 %`** en el punto conservador y se mantuvo en **`37,5 %`** al buscar `85 %` de recall.

### Impacto bayesiano en cohortes reales (`85 %` recall IA, [`results/cohort_impact.json`](results/cohort_impact.json))

| Escenario institucional (prevalencia IA = `10 %`) | Tasa usada | % alertas que son falsas acusaciones (`FDR`) | Valor predictivo positivo (`VPP`) | Alumnos honestos señalados ≥ 1 vez al año |
|---|---|---:|---:|---:|
| **Escuela de Negocios (`150 alumnos × 6 entregas`)** — Promesa `1 % FPR` | `FPR 1,0 %` | `9,57 %` | `90,43 %` | `7,90` (`5,85 %`) |
| **Escuela de Negocios (`150 × 6`)** — Estándar o corrección gramatical | `FPR 37,5 %` | **`79,88 %`** | **`20,12 %`** | **`126,95`** (`94,04 %` de los honestos) |
| **Escuela de Negocios (`150 × 6`)** — Grupo SimpleWiki L2 (`10 % FPR`) | `FPR 10,0 %` | **`51,43 %`** | **`48,57 %`** | **`63,26`** (`46,86 %` de los honestos) |
| **Grupo FP (`30 alumnos × 8 entregas`)** — Estándar o corrección gramatical | `FPR 37,5 %` | **`79,88 %`** | **`20,12 %`** | **`26,37`** (`97,67 %` de los honestos) |

Incluso en un escenario con **`25 %` de prevalencia IA**, el **`56,96 %` de las alertas** en escritura estándar/pulida siguen siendo falsos positivos (`21,98` alumnos honestos marcados al año en FP; `105,79` en Escuela de Negocios). Conclusión de coordinación: **prohibido usar puntuaciones de detectores automáticos como prueba sancionadora**.

---

## 3. Política de aula y programa modular de IA para empresas

- **Guía docente completa ([`docs/guia_uso_ia_aula.md`](docs/guia_uso_ia_aula.md)):**
  - **Semáforo por actividad:** `Nivel 0 (Sin IA)` · `Nivel 1 (Asistencia declarada)` · `Nivel 2 (Co-creación verificada con bitácora de prompts y defensa oral de 3–5 min)`.
  - **Protocolo de verificación de 5 minutos** basado en auditoría de decisiones, cambios de datos en vivo y trazabilidad de fuentes (sin confrontar al alumno con capturas de detector).
  - **Alineamiento EU AI Act (Reglamento UE 2024/1689):** Artículo 4 (alfabetización en IA) y Anexo III (evaluación educativa como alto riesgo bajo supervisión humana).
- **Mapa modular de formación IA para empresas y puente FP ([`docs/programa_ia_empresas.md`](docs/programa_ia_empresas.md) + [`program_blueprint/executive_ai_program.yaml`](program_blueprint/executive_ai_program.yaml)):**
  - **6 módulos (`60,0 h` totales, `36,5 h` de práctica real = `60,83 %`)**, validados automáticamente frente al contrato Pydantic (`hands_on_ratio >= 0,50` en todos los módulos y coherencia de itinerarios):
    - **Itinerario A (`16 h`):** Dirección y profesionales (`M1–M3`).
    - **Itinerario B (`32 h`):** Equipos funcionales y líderes de proceso (`M1–M5`).
    - **Itinerario C (`60 h`):** Puente técnico / FP (`M1–M6`).
  - Cada módulo incorpora **Ruta B ante bloqueos de TI corporativos** (entornos sin permisos de administrador ni GPU).

---

## 4. Reproducibilidad y pruebas locales

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
edu-ai-coord audit-detectors
edu-ai-coord validate-program
edu-ai-coord verify-saved
pytest -q
```

Para regenerar también las puntuaciones de perplejidad neural con `llama-perplexity.exe` y los textos con `llama-server.exe`, consulta [`scripts/build_corpus.py`](scripts/build_corpus.py) y [`scripts/score_perplexity.py`](scripts/score_perplexity.py). La definición de CI con `pytest`, `validate-program` y `verify-saved` está incluida en [`ci/tests.yml`](ci/tests.yml).

---

## 5. Referencias académicas y limitaciones

### Referencias clave
- Liang, W., Yuksekgonul, M., Mao, Y., Wu, E., & Zou, J. (2023). *GPT detectors are biased against non-native English writers.* Patterns, 4(7), 100779.
- Weber-Wulff, D., Anohina-Naumeca, A., Bjelobaba, S., Foltýnek, T., Guerrero-Dib, J., Popoola, O., Šigut, P., & Waddington, L. (2023). *Testing of detection tools for AI-generated text.* International Journal for Educational Integrity, 19, 26.
- Perkins, M., Roe, J., Vu, B. H., Postma, D., Hickerson, D., McGaughran, J., & Khuat, H. Q. (2024). *Simple edits evade LLM detectors: Evaluating adversarial attacks against AI text detection tools.*
- Parlamento Europeo y Consejo (2024). *Reglamento (UE) 2024/1689 (Ley de Inteligencia Artificial / EU AI Act)*, Art. 4 y Anexo III (punto 3).

### Limitaciones honestas
- **Proxy público para L2 (`human_simple_l2`):** se ha empleado `Simple Wikipedia (20220301.simple)` exclusivamente en inglés como aproximación pública reproducible a prosa simplificada (sin acceso ni exposición a redacciones reales de estudiantes L2), mientras que los otros tres grupos mezclan 20 textos en inglés y 20 en español.
- **Modelo local y ventana de contexto:** medir la perplejidad con `Qwen2.5-1.5B-Instruct (Q4_K_M)` y `llama-perplexity.exe -c 32 --chunks -1` reproduce el mecanismo estadístico subyacente de los detectores abiertos de perplejidad/estilometría, pero no equivale a los pesos propietarios ni a las calibraciones cerradas de detectores comerciales SaaS.
- **Tamaño de muestra (`n = 40` por grupo) e independencia binomial:** los intervalos bootstrap reflejan la variabilidad de `40` pasajes por categoría, y la probabilidad acumulada anual `1 - (1 - FPR)^K` asume independencia entre entregas sucesivas de un mismo estudiante.

---

## Autor y licencia

Desarrollado y documentado por **Alejandro Montejo de Luna** bajo [licencia MIT](LICENSE).
