# Guía de Uso de la Inteligencia Artificial en el Aula y Protocolo de Integridad Académica

> **Documento de coordinación docente** (FP de Grado Superior y Escuela de Negocios) basado en evidencia empírica propia y literatura revisada por pares, alineado con el **Reglamento (UE) 2024/1689 (EU AI Act)**.  
> **Autor:** Alejandro Montejo de Luna · **Licencia:** MIT

---

## 1. Por qué NO deben usarse detectores de texto IA como prueba sancionadora

La literatura científica y nuestra auditoría reproducible ([`results/detector_audit.json`](../results/detector_audit.json) y [`results/cohort_impact.json`](../results/cohort_impact.json)) coinciden en tres conclusiones operativas:

1. **Sesgo estructural contra escritura sencilla o no nativa (L2):** Liang et al. (*Patterns*, 2023) midieron tasas medias de falsos positivos del **61,22 %** en ensayos auténticos TOEFL (escritores no nativos) frente al **5,1 %** en ensayos nativos escolares. Los detectores penalizan la baja perplejidad y la sintaxis regular.
2. **Inestabilidad ante edición humana y traducción:** Weber-Wulff et al. (*International Journal for Educational Integrity*, 2023) evaluaron 14 detectores comerciales/públicos y concluyeron que ninguno alcanzaba el 80 % de precisión global fiable, degradándose ante paráfrasis o corrección lingüística. Perkins et al. (2024) confirmaron la vulnerabilidad ante ediciones habituales del alumnado y su impacto negativo en equidad educativa.
3. **La trampa bayesiana de los falsos positivos:** incluso un detector con una tasa de falsos positivos aparentemente baja (p. ej., 1 %–5 %) sobre una prevalencia real moderada de uso indebido (10 %–25 %) produce un **porcentaje elevado de falsas acusaciones** entre las alertas (*False Discovery Rate*) y garantiza que varios alumnos inocentes sean señalados al menos una vez a lo largo de 6–8 entregas anuales.

**Regla de centro:** Ningún porcentaje o etiqueta de un detector automático de texto IA puede constituir prueba única ni motivar por sí solo una sanción académica.

### 1.1 Resultados de nuestra auditoría reproducible (`n = 160`)

Los cálculos completos viven en [`results/detector_audit.json`](../results/detector_audit.json) y [`results/cohort_impact.json`](../results/cohort_impact.json) usando 80 pasajes humanos previos a ChatGPT (`google/xquad` y `pszemraj/simple_wikipedia`), 40 versiones humanas con corrección gramatical local y 40 textos generados con `Qwen2.5-3B-Instruct`, evaluados con perplejidad local de `Qwen2.5-1.5B`:

| Grupo / Métrica observada | Valor medido | Implicación para el centro |
|---|---:|---|
| Perplejidad mediana (`human_standard` vs `ai_generated`) | **10,13** vs **7,61** | Existe separación media, pero con amplio solapamiento (`IQR 8,14–15,97` vs `6,38–8,62`). |
| Detector combinado al **5 % FPR** sobre prosa estándar | Solo **27,5 %** recall IA *(y **7,5 %** FPR tras corrección gramatical)* | Si se exige poca falsa alarma, deja escapar **7 de cada 10** entregas de IA. |
| Detector combinado al **85 % recall** IA | **37,5 %** FPR humano estándar · **37,5 %** tras corrección gramatical · **10,0 %** SimpleWiki *(**42,5 %** con perplejidad sola)* | Para detectar la IA con un umbral único, dispara entre **10 % y 42,5 %** de falsos positivos humanos. |
| Cohorte **Escuela de Negocios (`150 alumnos × 6 entregas`, `10 %` IA)** | **79,88 %** FDR (estándar/pulido) · **51,43 %** FDR (grupo 10 % FPR) | De cada 10 alertas automáticas, **entre 5 y 8 acusan a alumnos inocentes** (`63,26`–`126,95` honestos marcados/año). |
| Cohorte **Grupo FP (`30 alumnos × 8 entregas`, `10 %` IA)** | **79,88 %** FDR · **26,37 / 27** alumnos honestos marcados ≥ 1 vez | Casi el **97,7 %** del alumnado honesto sufre al menos una falsa alarma en el curso. |

---

## 2. Semáforo de uso permitido de IA en actividades evaluables

Cada ficha de actividad debe declarar explícitamente su nivel en el aula antes de publicarse:

| Nivel | Etiqueta | Uso permitido al alumnado | Requisitos de evaluación |
|---|---|---|---|
| **Nivel 0** | **Sin IA** | Prohibido el uso de asistentes generativos. | Prueba presencial supervisada, código en aula sin red o defensa oral directa. |
| **Nivel 1** | **Asistencia declarada** | Corrección ortotipográfica, depuración sintáctica puntual o consulta conceptual. | El alumno declara la herramienta usada y conserva historial/borradores previos. |
| **Nivel 2** | **Co-creación verificada** | Generación de borradores, casos o código base como punto de partida. | Entrega obligatoria de **bitácora de prompts**, verificación manual de citas/cifras y **defensa técnica breve (3–5 min)** sobre decisiones y fallos. |

---

## 3. Protocolo docente ante sospecha de entrega no comprendida

1. **Prohibido confrontar con una captura de detector:** no se acusa por «probabilidad de IA».
2. **Defensa oral de verificación de 5 minutos (3 preguntas concretas):**
   - *«¿Por qué elegiste este criterio/umbral/fuente en el punto 2 frente a la alternativa?»*
   - *«Si cambiamos este dato de entrada en vivo, ¿qué resultado esperas y dónde falla tu solución?»*
   - *«Muéstrame de qué fuente verificada sale esta cifra o cita concreta.»*
3. **Trazabilidad del proceso:** revisión de historial de versiones (Git o documento), datos de prueba reproducibles y coherencia entre explicación escrita y código ejecutado.

---

## 4. Encaje en el Reglamento (UE) 2024/1689 (EU AI Act)

- **Artículo 4 (Alfabetización en IA):** exige medidas proporcionadas de capacitación crítica del alumnado y profesorado; prohíbe un enfoque puramente punitivo sin formación previa en verificación, sesgos y privacidad.
- **Anexo III (Ámbito educativo y formativo — Alto riesgo):** cualquier sistema utilizado para evaluar resultados de aprendizaje o determinar acceso/superación exige **gestión de riesgos, calidad de datos, trazabilidad y supervisión humana efectiva**, excluyendo decisiones automatizadas sin intervención docente.
