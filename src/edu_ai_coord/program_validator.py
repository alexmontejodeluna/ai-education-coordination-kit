"""Validador Pydantic v2 del plano modular de programas formativos de IA para empresas y FP."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, model_validator


class ProgramModule(BaseModel):
    module_id: str
    title: str
    ladder_level: int = Field(..., ge=1, le=4)
    total_hours: float = Field(..., gt=0)
    hands_on_hours: float = Field(..., ge=0)
    learning_outcomes: list[str] = Field(..., min_length=2)
    deliverable: str = Field(..., min_length=5)
    evaluation_instrument: str = Field(..., min_length=5)
    ruta_b_fallback: str = Field(..., min_length=10)

    @model_validator(mode="after")
    def _check_hands_on_ratio(self) -> "ProgramModule":
        if self.hands_on_hours > self.total_hours:
            raise ValueError(f"{self.module_id}: hands_on_hours > total_hours")
        if self.hands_on_hours / self.total_hours < 0.50:
            raise ValueError(
                f"{self.module_id}: hands_on ratio {self.hands_on_hours / self.total_hours:.2f} < 0.50"
            )
        return self


class ProgramTrack(BaseModel):
    track_id: str
    name: str
    target_audience: str
    declared_total_hours: float = Field(..., gt=0)
    included_module_ids: list[str] = Field(..., min_length=2)
    extra_capstone_hours: float = Field(default=0.0, ge=0.0)


class ProgramBlueprint(BaseModel):
    program_title: str
    author: str
    min_hands_on_ratio: float = Field(default=0.50, ge=0.50, le=1.0)
    competency_ladder: list[str] = Field(..., min_length=4, max_length=4)
    modules: list[ProgramModule] = Field(..., min_length=4)
    tracks: list[ProgramTrack] = Field(..., min_length=2)

    @model_validator(mode="after")
    def _validate_tracks_and_hours(self) -> "ProgramBlueprint":
        mod_map = {m.module_id: m for m in self.modules}
        if len(mod_map) != len(self.modules):
            raise ValueError("Duplicate module_id in program blueprint.")

        for tr in self.tracks:
            missing = [mid for mid in tr.included_module_ids if mid not in mod_map]
            if missing:
                raise ValueError(f"Track {tr.track_id} references unknown modules: {missing}")
            computed = sum(mod_map[mid].total_hours for mid in tr.included_module_ids) + tr.extra_capstone_hours
            if abs(computed - tr.declared_total_hours) > 1e-6:
                raise ValueError(
                    f"Track {tr.track_id}: declared_total_hours={tr.declared_total_hours} != computed={computed}"
                )
        return self


def validate_program_yaml(yaml_path: str | Path) -> dict[str, Any]:
    raw = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8"))
    bp = ProgramBlueprint.model_validate(raw)
    total_mod_hours = sum(m.total_hours for m in bp.modules)
    total_practice = sum(m.hands_on_hours for m in bp.modules)
    return {
        "valid": True,
        "program_title": bp.program_title,
        "n_modules": len(bp.modules),
        "n_tracks": len(bp.tracks),
        "module_hours_sum": total_mod_hours,
        "hands_on_hours_sum": total_practice,
        "overall_hands_on_ratio": round(total_practice / total_mod_hours, 4),
        "tracks_hours": {t.track_id: t.declared_total_hours for t in bp.tracks},
    }
