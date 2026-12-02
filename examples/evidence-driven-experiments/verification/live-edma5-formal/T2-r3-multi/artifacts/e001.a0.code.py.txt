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


def build_pipeline(frame, card, kind, seed):
    numeric = list(frame.select_dtypes(include="number").columns)
    categorical = [c for c in frame.columns if c not in numeric]
    preprocessing = ColumnTransformer(
        [
            (
                "numeric",
                Pipeline(
                    [
                        (
                            "impute",
                            SimpleImputer(
                                strategy=card["preprocessing"]["numeric_imputation"], keep_empty_features=True
                            ),
                        ),
                        (
                            "scale",
                            StandardScaler() if card["preprocessing"]["scaling"] == "standard" else "passthrough",
                        ),
                        (
                            "features",
                            PolynomialFeatures(degree=2, include_bias=False)
                            if card["preprocessing"]["polynomial_degree"] == 2
                            else "passthrough",
                        ),
                    ]
                ),
                numeric,
            ),
            (
                "categorical",
                Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
                        ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
                    ]
                ),
                categorical,
            ),
        ]
    )
    if card["model"] == "lightgbm":
        from lightgbm import LGBMClassifier, LGBMRegressor

        constructor = LGBMClassifier if kind == "classification" else LGBMRegressor
        model = constructor(random_state=seed, n_jobs=1, verbosity=-1, **card["parameters"])
        return Pipeline([("preprocess", preprocessing), ("model", model)])
    if card["model"] == "catboost":
        from catboost import CatBoostClassifier, CatBoostRegressor

        constructor = CatBoostClassifier if kind == "classification" else CatBoostRegressor
        parameters = {"iterations": 100, **card["parameters"]}
        model = constructor(random_seed=seed, thread_count=1, allow_writing_files=False, verbose=False, **parameters)
        return Pipeline([("preprocess", preprocessing), ("model", model)])
    if card["model"] == "xgboost":
        from xgboost import XGBClassifier, XGBRegressor

        constructor = XGBClassifier if kind == "classification" else XGBRegressor
        model = constructor(random_state=seed, n_jobs=1, tree_method="hist", device="cpu", **card["parameters"])
        return Pipeline([("preprocess", preprocessing), ("model", model)])
    if kind == "classification":
        constructors = {
            "hist_gradient_boosting": HistGradientBoostingClassifier,
            "dummy": DummyClassifier,
            "linear": LogisticRegression,
            "random_forest": RandomForestClassifier,
            "extra_trees": ExtraTreesClassifier,
        }
    else:
        constructors = {
            "hist_gradient_boosting": HistGradientBoostingRegressor,
            "dummy": DummyRegressor,
            "linear": Ridge,
            "random_forest": RandomForestRegressor,
            "extra_trees": ExtraTreesRegressor,
        }
    parameters = dict(card["parameters"])
    if card["model"] != "dummy" or kind == "classification":
        parameters["random_state"] = seed
    if card["model"] in ["random_forest", "extra_trees"]:
        parameters["n_jobs"] = 1
    if kind == "classification" and card["model"] == "linear":
        parameters["max_iter"] = 1000
    model = constructors[card["model"]](**parameters)
    return Pipeline([("preprocess", preprocessing), ("model", model)])
