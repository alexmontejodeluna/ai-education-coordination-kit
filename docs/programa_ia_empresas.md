# Mapa Modular de Formación en IA para Empresas y Escuela de Negocios (16 h · 32 h · 60 h)

> **Documento de coordinación académica** · Diseño validado automáticamente mediante [`executive_ai_program.yaml`](../program_blueprint/executive_ai_program.yaml) y [`program_validator.py`](../src/edu_ai_coord/program_validator.py).  
> Todos los ejemplos de casos pertenecen a entornos corporativos ficticios y genéricos.

---

## 1. Principios de coordinación pedagógica

1. **Escalera de 4 peldaños de madurez:** ningún módulo avanzado se aborda sin asegurar antes la clasificación de privacidad (semáforo Verde/Ámbar/Rojo) y la verificación factual de salidas.
2. **Mínimo 50 % de práctica real en todas las sesiones:** verificado por contrato YAML (`hands_on_hours / total_hours >= 0,50` en cada módulo). Ciclo de aula activo **Conecta → Muestra → Haz → Revisa → Cierra**.
3. **Contingencia obligatoria ante bloqueos de TI (Ruta A / Ruta B):** en formación a empresas, es frecuente que un porcentaje relevante del alumnado trabaje en equipos corporativos con instalación restringida. Cada módulo define una **Ruta B** equivalente sin privilegios de administrador ni conectores externos.
4. **Evaluación pre/post observable:** encuesta inicial de peldaño de partida (`mediana`, no media, para evitar distorsiones de perfiles atípicos), entregable verificable en cada módulo y defensa de caso de uso de 3–5 minutos al cierre.

---

## 2. Arquitectura de tres itinerarios acumulativos

| Itinerario | Duración | Público objetivo | Módulos incluidos | Horas prácticas mín. |
|---|---|---|---|---|
| **Itinerario A · Ejecutivo y Profesionales** | **16 h** | Dirección y perfiles no técnicos | M1 (4 h) + M2 (6 h) + M3 (6 h) | 9,5 h (`59,4 %`) |
| **Itinerario B · Equipos Funcionales** | **32 h** | Mandos y líderes de proceso | M1–M3 + M4 (8 h) + M5 (8 h) | 18,5 h (`57,8 %`) |
| **Itinerario C · Puente Técnico / FP** | **60 h** | Analistas, TI y alumnado de FP | M1–M5 + M6 Puente Python/SQL/ML (28 h) | 36,5 h (`60,8 %`) |

---

## 3. Matriz resumida de evaluación y contingencia

| Módulo | Peldaño | Entregable evaluable | Instrumento de evaluación | Plan B ante bloqueo TI |
|---|---|---|---|---|
| **M1 · Privacidad y prompt** | 1 | Ficha de contexto + semáforo de 12 casos | Diagnóstico inicial + lista de cotejo | Entorno web controlado con datos sintéticos en verde |
| **M2 · Conocimiento y citas** | 2 | 5 respuestas con 2 fallos de cita detectados | Rúbrica de trazabilidad de fuentes | Subida directa de PDFs limpios sin conectores corporativos |
| **M3 · Datos tabulares** | 2 | Informe de 1 pág. con cifras trazadas a celda | Auditoría de precisión numérica | Carga de CSV sintético o script Python local de solo lectura |
| **M4 · Procedimientos de área** | 3 | Skill / plantilla probada en 3 casos (normal/límite/trampa) | Rúbrica de robustez operativa | Instrucciones de proyecto estándar con los mismos 3 tests |
| **M5 · Delegación y HITL** | 4 | Mapa de flujo con punto de control y EU AI Act | Simulación de incidente + defensa oral | Modelado sobre archivos locales sintéticos y bitácora manual |
| **M6 · Puente técnico Python/ML** | 4 | Prototipo reproducible con pruebas automáticas | Contrato automático + defensa técnica | Ejecución 100 % CPU offline sin GPU dedicada |
