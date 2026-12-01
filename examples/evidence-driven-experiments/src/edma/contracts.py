from __future__ import annotations

import dataclasses
import hashlib
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class Limits:
    max_experiments: int = 3
    max_failures: int = 2
    repair_attempts: int = 1
    total_tokens: int = 60000
    stage_tokens: int = 8000
    max_steps: int = 12
    max_cost: float = 1.0
    wall_seconds: int = 900
    execution_seconds: int = 60
    cpus: float = 1.0
    memory: str = "1g"
    pids: int = 64
    max_output_bytes: int = 16 * 1024 * 1024

    def __post_init__(self):
        for name in (
            "max_experiments",
            "max_failures",
            "total_tokens",
            "stage_tokens",
            "max_steps",
            "wall_seconds",
            "execution_seconds",
            "pids",
            "max_output_bytes",
        ):
            value = getattr(self, name)
            if type(value) is not int or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if type(self.repair_attempts) is not int or not 0 <= self.repair_attempts <= 1:
            raise ValueError("repair_attempts must be 0 or 1")
        for name in ("max_cost", "cpus"):
            if (
                isinstance(getattr(self, name), bool)
                or not math.isfinite(getattr(self, name))
                or getattr(self, name) <= 0
            ):
                raise ValueError(f"{name} must be finite and positive")
        import re

        if not re.fullmatch(r"[1-9][0-9]*[bkmgBKMG]?", self.memory):
            raise ValueError("invalid memory limit")


@dataclass
class Task:
    csv: str
    target: str
    description: str
    kind: str = "classification"
    metric: str = "accuracy"
    test_csv: str | None = None
    id_column: str | None = None
    sample_submission: str | None = None
    submission_type: str = "label"
    probability_columns: dict[str, str] = field(default_factory=dict)
    seed: int = 42
    validation_fraction: float = 0.2
    holdout_fraction: float = 0.2
    split: str = "random"
    image: str = "edma-worker:0.1"
    mode: str = "multi"
    limits: Limits = field(default_factory=Limits)

    def __post_init__(self):
        supported = {
            "classification": {"accuracy", "balanced_accuracy", "f1", "roc_auc"},
            "regression": {"rmse", "mae", "r2"},
        }
        if self.kind not in supported or self.metric not in supported[self.kind]:
            raise ValueError("unsupported task/metric combination")
        if self.mode not in {"single", "multi"} or self.split != "random":
            raise ValueError("only single/multi mode and random split are supported")
        if self.id_column in {self.target, "__edma_row_id", "__edma_target"}:
            raise ValueError("ID column cannot be target or an internal column")
        if self.sample_submission and not self.test_csv:
            raise ValueError("sample_submission requires test_csv")
        if self.submission_type not in {"label", "probability"}:
            raise ValueError("submission_type must be label or probability")
        if self.submission_type == "probability" and self.kind != "classification":
            raise ValueError("probability submissions require classification")
        if not isinstance(self.probability_columns, dict) or not all(
            isinstance(k, str) and isinstance(v, str) and v for k, v in self.probability_columns.items()
        ):
            raise ValueError("probability_columns must map class names to column names")
        if not self.target or not self.description.strip() or type(self.seed) is not int:
            raise ValueError("target, description and integer seed are required")
        if not (
            0 < self.validation_fraction < 0.5
            and 0 < self.holdout_fraction < 0.5
            and self.validation_fraction + self.holdout_fraction < 0.8
        ):
            raise ValueError("invalid split fractions")

    @classmethod
    def load(cls, path: Path):
        raw = json.loads(path.read_text(encoding="utf-8"))
        raw["limits"] = Limits(**raw.get("limits", {}))
        for name in ("csv", "test_csv", "sample_submission"):
            if raw.get(name):
                raw[name] = str((path.parent / raw[name]).resolve())
        return cls(**raw)

    def public(self):
        return {k: v for k, v in dataclasses.asdict(self).items() if k not in {"csv", "test_csv", "sample_submission"}}


CARD_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "hypothesis",
        "source",
        "model",
        "parameters",
        "preprocessing",
        "features",
        "rationale",
        "parents",
        "estimated_seconds",
    ],
    "properties": {
        "hypothesis": {"type": "string", "minLength": 5, "maxLength": 1200},
        "source": {"type": "string", "minLength": 1, "maxLength": 1000},
        "model": {"type": "string", "enum": ["dummy", "linear", "random_forest", "extra_trees"]},
        "parameters": {"type": "object", "additionalProperties": {"type": ["number", "string", "boolean", "null"]}},
        "preprocessing": {
            "type": "object",
            "additionalProperties": False,
            "required": ["numeric_imputation", "scaling", "polynomial_degree"],
            "properties": {
                "numeric_imputation": {"type": "string", "enum": ["mean", "median"]},
                "scaling": {"type": "string", "enum": ["none", "standard"]},
                "polynomial_degree": {"type": "integer", "enum": [1, 2]},
            },
        },
        "features": {"type": "array", "items": {"type": "string"}, "maxItems": 200},
        "rationale": {"type": "string", "minLength": 1, "maxLength": 1600},
        "parents": {"type": "array", "items": {"type": "string"}, "maxItems": 10},
        "estimated_seconds": {"type": "integer", "minimum": 1, "maximum": 600},
    },
}
AUDIT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["verdict", "findings", "next_action"],
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "REJECT", "INSUFFICIENT_EVIDENCE"]},
        "findings": {
            "type": "array",
            "minItems": 1,
            "maxItems": 12,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["claim", "evidence"],
                "properties": {
                    "claim": {"type": "string", "maxLength": 1200},
                    "evidence": {"type": "array", "minItems": 1, "items": {"type": "string"}},
                },
            },
        },
        "next_action": {"type": "string", "maxLength": 1600},
    },
}


def audit_schema(evidence_ids=None):
    import copy

    schema = copy.deepcopy(AUDIT_SCHEMA)
    item = schema["properties"]["findings"]["items"]["properties"]["evidence"]["items"]
    item.update(
        pattern=r"^[A-Za-z0-9_.-]{1,100}$",
        description="Exact artifact ID only; explanations belong in claim, never in this array",
    )
    if evidence_ids:
        item["enum"] = sorted(evidence_ids)
    return schema


def model_parameter_contract(kind):
    return {
        "dummy": [],
        "linear": ["C"] if kind == "classification" else ["alpha"] if kind == "regression" else ["C", "alpha"],
        "random_forest": ["n_estimators", "max_depth", "min_samples_leaf"],
        "extra_trees": ["n_estimators", "max_depth", "min_samples_leaf"],
    }


def experiment_card_schema(kind, columns=None):
    import copy

    schema = copy.deepcopy(CARD_SCHEMA)
    definitions = {
        "C": {"type": "number", "minimum": 0, "description": "Must be strictly positive; Controller rejects zero"},
        "alpha": {"type": "number", "minimum": 0, "description": "Must be strictly positive; Controller rejects zero"},
        "n_estimators": {"type": "integer", "minimum": 1, "maximum": 200},
        "max_depth": {"type": ["integer", "null"], "minimum": 1},
        "min_samples_leaf": {"type": "integer", "minimum": 1},
    }
    keys = set().union(*map(set, model_parameter_contract(kind).values()))
    schema["properties"]["parameters"] = {
        "type": "object",
        "additionalProperties": False,
        "properties": {key: definitions[key] for key in sorted(keys)},
    }
    schema["oneOf"] = [
        {
            "properties": {
                "model": {"enum": [name]},
                "parameters": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {key: definitions[key] for key in allowed},
                },
            }
        }
        for name, allowed in model_parameter_contract(kind).items()
    ]
    if columns:
        schema["properties"]["features"]["items"]["enum"] = list(columns)
    return schema


def validate_card(card: dict, columns: list[str], known: set[str], kind=None):
    if not isinstance(card, dict) or set(card) != set(CARD_SCHEMA["required"]):
        raise ValueError("invalid Experiment Card fields")
    if card["model"] not in CARD_SCHEMA["properties"]["model"]["enum"]:
        raise ValueError("unsupported model")
    if not set(card["features"]).issubset(columns) or len(set(card["features"])) != len(card["features"]):
        raise ValueError("unknown or duplicate feature")
    if not set(card["parents"]).issubset(known):
        raise ValueError("unknown parent experiment")
    preprocessing = card["preprocessing"]
    if not isinstance(preprocessing, dict) or set(preprocessing) != {
        "numeric_imputation",
        "scaling",
        "polynomial_degree",
    }:
        raise ValueError("invalid preprocessing declaration")
    if preprocessing["numeric_imputation"] not in {"mean", "median"} or preprocessing["scaling"] not in {
        "none",
        "standard",
    }:
        raise ValueError("unsupported preprocessing")
    if type(preprocessing["polynomial_degree"]) is not int or preprocessing["polynomial_degree"] not in {1, 2}:
        raise ValueError("polynomial degree must be 1 or 2")
    if preprocessing["polynomial_degree"] == 2 and len(card["features"] or columns) > 40:
        raise ValueError("quadratic expansion requires <=40 selected features")
    if type(card["estimated_seconds"]) is not int or not 1 <= card["estimated_seconds"] <= 600:
        raise ValueError("invalid estimated_seconds")
    allowed = {name: set(params) for name, params in model_parameter_contract(kind).items()}
    if not isinstance(card["parameters"], dict) or not set(card["parameters"]).issubset(allowed[card["model"]]):
        raise ValueError("unsupported model parameter")
    for key, value in card["parameters"].items():
        if key == "max_depth" and value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError("parameters must be positive finite numbers")
        if key in {"max_depth", "min_samples_leaf", "n_estimators"} and type(value) is not int:
            raise ValueError("tree parameters must be integers")
        if key == "n_estimators" and value > 200:
            raise ValueError("at most 200 trees")
    canonical(card)


def proposal_key(card: dict) -> str:
    return digest({k: card[k] for k in ("model", "parameters", "features", "preprocessing")})
