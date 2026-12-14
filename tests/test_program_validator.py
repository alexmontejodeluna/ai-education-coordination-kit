"""Pruebas del validador YAML de programas modulares de IA."""

from __future__ import annotations

from pathlib import Path
import pytest

from edu_ai_coord.program_validator import ProgramBlueprint, validate_program_yaml

ROOT = Path(__file__).resolve().parents[1]


def test_executive_ai_program_yaml_is_valid() -> None:
    res = validate_program_yaml(ROOT / "program_blueprint" / "executive_ai_program.yaml")
    assert res["valid"] is True
    assert res["n_modules"] == 6
    assert res["overall_hands_on_ratio"] >= 0.50
    assert res["tracks_hours"] == {
        "TRACK_A_EJECUTIVO_16H": 16.0,
        "TRACK_B_FUNCIONAL_32H": 32.0,
        "TRACK_C_PUENTE_FP_60H": 60.0,
    }


def test_validator_rejects_low_practice_ratio(tmp_path: Path) -> None:
    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text(
        """
program_title: "Test"
author: "Alejandro Montejo de Luna"
competency_ladder: ["1", "2", "3", "4"]
modules:
  - module_id: "M1"
    title: "T1"
    ladder_level: 1
    total_hours: 10
    hands_on_hours: 2
    learning_outcomes: ["a", "b"]
    deliverable: "Deliverable 1"
    evaluation_instrument: "Rubric 1"
    ruta_b_fallback: "Fallback long enough"
  - module_id: "M2"
    title: "T2"
    ladder_level: 2
    total_hours: 10
    hands_on_hours: 6
    learning_outcomes: ["a", "b"]
    deliverable: "Deliverable 2"
    evaluation_instrument: "Rubric 2"
    ruta_b_fallback: "Fallback long enough"
  - module_id: "M3"
    title: "T3"
    ladder_level: 3
    total_hours: 10
    hands_on_hours: 6
    learning_outcomes: ["a", "b"]
    deliverable: "Deliverable 3"
    evaluation_instrument: "Rubric 3"
    ruta_b_fallback: "Fallback long enough"
  - module_id: "M4"
    title: "T4"
    ladder_level: 4
    total_hours: 10
    hands_on_hours: 6
    learning_outcomes: ["a", "b"]
    deliverable: "Deliverable 4"
    evaluation_instrument: "Rubric 4"
    ruta_b_fallback: "Fallback long enough"
tracks:
  - track_id: "T1"
    name: "Track 1"
    target_audience: "All"
    declared_total_hours: 20
    included_module_ids: ["M1", "M2"]
  - track_id: "T2"
    name: "Track 2"
    target_audience: "All"
    declared_total_hours: 40
    included_module_ids: ["M1", "M2", "M3", "M4"]
""",
        encoding="utf-8",
    )
    with pytest.raises(Exception):
        validate_program_yaml(bad_yaml)
    assert ProgramBlueprint is not None
