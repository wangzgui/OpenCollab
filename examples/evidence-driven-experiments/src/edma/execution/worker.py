"""Trusted container entrypoint. Never execute this on candidate code on the host."""

import hashlib
import importlib.util
import json
import platform
import resource
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import (
    ExtraTreesClassifier,
    ExtraTreesRegressor,
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler


def check_preprocessing(model, frame, declared):
    if list(model.named_steps) != ["preprocess", "model"]:
        raise ValueError("pipeline steps must be preprocess, model")
    preprocessing = model.named_steps["preprocess"]
    if type(preprocessing) is not ColumnTransformer or preprocessing.remainder != "drop":
        raise ValueError("preprocess must be a ColumnTransformer with remainder=drop")
    if preprocessing.get_params(deep=False) != ColumnTransformer(preprocessing.transformers).get_params(deep=False):
        raise ValueError("undeclared ColumnTransformer settings")
    if [entry[0] for entry in preprocessing.transformers] != ["numeric", "categorical"]:
        raise ValueError("expected numeric and categorical branches")
    numeric_names = list(frame.select_dtypes(include="number").columns)
    categorical_names = [name for name in frame if name not in numeric_names]
    numeric, categorical = (entry[1] for entry in preprocessing.transformers)
    if (
        list(preprocessing.transformers[0][2]) != numeric_names
        or list(preprocessing.transformers[1][2]) != categorical_names
    ):
        raise ValueError("preprocessing columns differ from declared feature scope")
    if type(numeric) is not Pipeline or list(numeric.named_steps) != ["impute", "scale", "features"]:
        raise ValueError("numeric preprocessing contract mismatch")
    if numeric.get_params(deep=False) != Pipeline(numeric.steps).get_params(deep=False):
        raise ValueError("undeclared numeric Pipeline settings")
    imputer, scale, features = (numeric.named_steps[name] for name in ("impute", "scale", "features"))
    if (
        type(imputer) is not SimpleImputer
        or not imputer.keep_empty_features
        or imputer.strategy != declared["numeric_imputation"]
    ):
        raise ValueError("numeric imputation differs from card")
    expected_imputer = SimpleImputer(strategy=declared["numeric_imputation"], keep_empty_features=True)
    if imputer.get_params() != expected_imputer.get_params():
        raise ValueError("undeclared numeric imputation settings")
    if declared["scaling"] == "standard":
        if type(scale) is not StandardScaler:
            raise ValueError("scaling differs from card")
        if scale.get_params() != StandardScaler().get_params():
            raise ValueError("undeclared scaling settings")
    elif not isinstance(scale, str) or scale != "passthrough":
        raise ValueError("undeclared scaling")
    if declared["polynomial_degree"] == 2:
        if type(features) is not PolynomialFeatures or features.degree != 2 or features.include_bias:
            raise ValueError("polynomial features differ from card")
        if features.get_params() != PolynomialFeatures(degree=2, include_bias=False).get_params():
            raise ValueError("undeclared polynomial settings")
    elif not isinstance(features, str) or features != "passthrough":
        raise ValueError("undeclared feature expansion")
    if type(categorical) is not Pipeline or list(categorical.named_steps) != ["impute", "encode"]:
        raise ValueError("categorical preprocessing contract mismatch")
    if categorical.get_params(deep=False) != Pipeline(categorical.steps).get_params(deep=False):
        raise ValueError("undeclared categorical Pipeline settings")
    imputer, encoder = (categorical.named_steps[name] for name in ("impute", "encode"))
    if type(imputer) is not SimpleImputer or imputer.strategy != "most_frequent" or not imputer.keep_empty_features:
        raise ValueError("categorical imputation contract mismatch")
    if type(encoder) is not OneHotEncoder or encoder.handle_unknown != "ignore" or encoder.sparse_output:
        raise ValueError("categorical encoding contract mismatch")
    if imputer.get_params() != SimpleImputer(strategy="most_frequent", keep_empty_features=True).get_params():
        raise ValueError("undeclared categorical imputation settings")
    if encoder.get_params() != OneHotEncoder(handle_unknown="ignore", sparse_output=False).get_params():
        raise ValueError("undeclared categorical encoding settings")


def transform_features(training, evaluation, recipes):
    train, test = training.copy(), evaluation.copy()
    learned = []
    for index, recipe in enumerate(recipes):
        op, inputs = recipe["op"], recipe["inputs"]
        reference = training[inputs[0]]
        if op == "frequency":
            frequencies = reference.value_counts(normalize=True, dropna=False)
        elif op in {"clip", "bin"}:
            quantiles = reference.quantile([0.01, 0.25, 0.5, 0.75, 0.99]).to_numpy()
        learned.append(
            {
                "recipe": recipe,
                "frequencies": frequencies if op == "frequency" else None,
                "quantiles": quantiles if op in {"clip", "bin"} else None,
            }
        )
        for frame in (train, test):
            x = frame[inputs[0]]
            if op == "frequency":
                value = x.map(frequencies).fillna(0)
            elif op == "missing":
                value = x.isna().astype(float)
            elif op == "log":
                value = np.sign(x) * np.log1p(abs(x))
            elif op == "clip":
                value = x.clip(quantiles[0], quantiles[-1])
            elif op == "bin":
                value = pd.Series(np.searchsorted(quantiles[1:-1], x), index=x.index).where(x.notna())
            else:
                other = frame[inputs[1]]
                if op == "ratio":
                    value = x / other.replace(0, np.nan)
                elif op == "difference":
                    value = x - other
                elif op == "product":
                    value = x * other
                else:
                    raise ValueError("unsupported transform")
            frame[f"__derived_{index}"] = value.replace([np.inf, -np.inf], np.nan)
    return train, test, learned


def main():
    inputs, output = Path("/input"), Path("/output")
    config = json.loads((inputs / "config.json").read_text())
    card = config["card"]
    train = pd.read_csv(inputs / "train.csv")
    evaluation = pd.read_csv(inputs / "evaluation.csv")
    row, target = "__edma_row_id", "__edma_target"
    if target in evaluation:
        raise ValueError("evaluation labels must never enter the candidate environment")
    feature_names = card["features"] or [c for c in train.columns if c not in {row, target}]
    x, y = train[feature_names], train[target]
    x, eval_x, learned_transforms = transform_features(x, evaluation[feature_names], card.get("transforms", []))
    spec = importlib.util.spec_from_file_location("candidate", inputs / "candidate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    model = module.build_pipeline(x.copy(), card, config["kind"], config["seed"])
    if type(model) is not Pipeline or "model" not in model.named_steps:
        raise ValueError("candidate must return sklearn Pipeline with final step named model")
    if model.get_params(deep=False) != Pipeline(model.steps).get_params(deep=False):
        raise ValueError("undeclared top-level Pipeline settings")
    estimator = model.named_steps["model"]
    classes = {
        "classification": {
            "hist_gradient_boosting": HistGradientBoostingClassifier,
            "dummy": DummyClassifier,
            "linear": LogisticRegression,
            "random_forest": RandomForestClassifier,
            "extra_trees": ExtraTreesClassifier,
        },
        "regression": {
            "hist_gradient_boosting": HistGradientBoostingRegressor,
            "dummy": DummyRegressor,
            "linear": Ridge,
            "random_forest": RandomForestRegressor,
            "extra_trees": ExtraTreesRegressor,
        },
    }
    if card["model"] == "lightgbm":
        from lightgbm import LGBMClassifier, LGBMRegressor

        classes["classification"]["lightgbm"] = LGBMClassifier
        classes["regression"]["lightgbm"] = LGBMRegressor
    if card["model"] == "catboost":
        from catboost import CatBoostClassifier, CatBoostRegressor

        classes["classification"]["catboost"] = CatBoostClassifier
        classes["regression"]["catboost"] = CatBoostRegressor
    if card["model"] == "xgboost":
        from xgboost import XGBClassifier, XGBRegressor

        classes["classification"]["xgboost"] = XGBClassifier
        classes["regression"]["xgboost"] = XGBRegressor
    if type(estimator) is not classes[config["kind"]][card["model"]]:
        raise ValueError("model class differs from Experiment Card")
    check_preprocessing(model, x, card["preprocessing"])
    parameters = estimator.get_params(deep=False)
    expected_parameters = classes[config["kind"]][card["model"]]().get_params(deep=False)
    expected_parameters.update(card["parameters"])
    if "random_state" in expected_parameters:
        expected_parameters["random_state"] = config["seed"]
    if card["model"] in {"random_forest", "extra_trees"}:
        expected_parameters["n_jobs"] = 1
    if config["kind"] == "classification" and card["model"] == "linear":
        expected_parameters["max_iter"] = 1000
    if card["model"] in {"lightgbm", "xgboost"}:
        expected_parameters.update(random_state=config["seed"], n_jobs=1)
        if card["model"] == "lightgbm":
            expected_parameters["verbosity"] = -1
        else:
            expected_parameters.update(tree_method="hist", device="cpu")
    if card["model"] == "catboost":
        expected_parameters.update(
            iterations=card["parameters"].get("iterations", 100),
            random_seed=config["seed"],
            thread_count=1,
            verbose=False,
            allow_writing_files=False,
        )

    # XGBoost exposes NaN as a missing-value sentinel in get_params().
    def serializable(params):
        return {k: "NaN" if isinstance(v, float) and np.isnan(v) else v for k, v in params.items()}

    parameters, expected_parameters = serializable(parameters), serializable(expected_parameters)
    if parameters != expected_parameters:
        differences = {
            name: {"expected": value, "actual": parameters.get(name)}
            for name, value in expected_parameters.items()
            if parameters.get(name) != value
        }
        raise ValueError(
            "resolved model parameters differ from declared parameters and fixed defaults: "
            + json.dumps(differences, sort_keys=True)
        )
    for name, value in model.get_params(deep=True).items():
        if name.endswith("n_jobs") and value not in (None, 1):
            raise ValueError("all parallelism settings must be 1 or None")
    if (parameters.get("n_estimators") or 100) > 200:
        raise ValueError("at most 200 trees")
    for name, value in card["parameters"].items():
        if parameters.get(name) != value:
            raise ValueError(f"parameter mismatch: {name}")
    if "n_jobs" in parameters and parameters["n_jobs"] not in (None, 1):
        raise ValueError("n_jobs must be 1 or None")
    if "random_state" in parameters and parameters["random_state"] != config["seed"]:
        raise ValueError("random_state must equal the declared seed")
    import time

    fit_started = time.perf_counter()
    model.fit(x, y)
    pipeline_fit_seconds = time.perf_counter() - fit_started
    prediction = pd.DataFrame({row: evaluation[row], "prediction": model.predict(eval_x)})
    if config["kind"] == "classification" and hasattr(model, "predict_proba"):
        proba = model.predict_proba(eval_x)
        for index, label in enumerate(model.classes_):
            prediction[f"probability_{int(label)}"] = proba[:, index]
    prediction.to_csv(output / "predictions.csv", index=False)
    joblib.dump(
        {"format": "edma-v02", "pipeline": model, "transforms": learned_transforms}, output / "model.joblib", compress=3
    )
    record = {
        "card_id": config["card_id"],
        "split_id": config["split_id"],
        "partition": config["partition"],
        "code_sha256": hashlib.sha256((inputs / "candidate.py").read_bytes()).hexdigest(),
        "model": card["model"],
        "parameters": {k: parameters[k] for k in card["parameters"]},
        "preprocessing": card["preprocessing"],
        "resolved_model_parameters": parameters,
        "features": feature_names,
        "seed": config["seed"],
        "train_rows": len(train),
        "prediction_rows": len(evaluation),
        "pipeline": repr(model),
        "transforms": card.get("transforms", []),
        "model_format": "edma-v02-pipeline-and-transforms",
        "training_scope": "all_labeled"
        if len(train) == config.get("full_labeled_rows")
        else "configured_training_partition",
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "sklearn": sklearn.__version__,
        },
        "resources": {
            "pipeline_fit_seconds": pipeline_fit_seconds,
            "cpu_seconds": resource.getrusage(resource.RUSAGE_SELF).ru_utime
            + resource.getrusage(resource.RUSAGE_SELF).ru_stime,
            "max_rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
    }
    (output / "execution.json").write_text(json.dumps(record, allow_nan=False))


if __name__ == "__main__":
    main()
