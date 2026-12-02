from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from .contracts import Task, digest, file_hash

ROW = "__edma_row_id"
TARGET = "__edma_target"


def distribution_shift(train: pd.DataFrame, test: pd.DataFrame):
    result = {}
    for column in train.columns.intersection(test.columns):
        a, b = train[column], test[column]
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            denominator = float(a.std())
            delta = float(abs(a.mean() - b.mean()))
            result[column] = {
                "mean_difference": delta if np.isfinite(delta) else None,
                "constant_training_feature": bool(np.isfinite(denominator) and denominator == 0),
                "standardized_mean_difference": delta / denominator
                if np.isfinite(denominator) and denominator > 0 and np.isfinite(delta)
                else None,
            }
        else:
            av, bv = (
                a.fillna("<missing>").astype(str).value_counts(normalize=True),
                b.fillna("<missing>").astype(str).value_counts(normalize=True),
            )
            index = av.index.union(bv.index)
            result[column] = {
                "total_variation": float(
                    (av.reindex(index, fill_value=0) - bv.reindex(index, fill_value=0)).abs().sum() / 2
                )
            }
    return result


def profile_frame(frame: pd.DataFrame, target: str, kind: str):
    if frame.empty or target not in frame or frame[target].isna().any():
        raise ValueError("nonempty data with a complete target is required")
    features = frame.drop(columns=target)
    if features.empty or len(features.columns) > 200 or len(frame) > 100000:
        raise ValueError("scope: 1..200 features and <=100000 rows")
    columns, warnings = {}, []
    for name, values in features.items():
        record = {"dtype": str(values.dtype), "missing": int(values.isna().sum()), "unique": int(values.nunique())}
        if pd.api.types.is_numeric_dtype(values):
            clean = values.replace([np.inf, -np.inf], np.nan).dropna()
            q1, q3 = clean.quantile([0.25, 0.75]) if len(clean) else (0.0, 0.0)
            record.update(
                mean=float(clean.mean()) if len(clean) else None,
                std=float(clean.std()) if len(clean) > 1 else None,
                outliers_iqr=int(((clean < q1 - 1.5 * (q3 - q1)) | (clean > q3 + 1.5 * (q3 - q1))).sum()),
                quantiles={str(q): float(clean.quantile(q)) for q in (0, 0.25, 0.5, 0.75, 1)} if len(clean) else {},
            )
        else:
            record["top_values"] = {str(k)[:120]: int(v) for k, v in values.value_counts().head(8).items()}
        if record["unique"] == len(frame):
            warnings.append(f"{name}: unique identifier or continuous feature; review semantics")
        if values.astype(str).equals(frame[target].astype(str)):
            warnings.append(f"{name}: identical to target; likely leakage")
        if any(s in name.lower() for s in ("target", "outcome", "label", "future", "post_")):
            warnings.append(f"{name}: name suggests possible leakage; semantic review required")
        columns[name] = record
    numeric = features.select_dtypes(include="number").replace([np.inf, -np.inf], np.nan)
    corr = numeric.corr().fillna(0)
    correlations = [
        {"a": a, "b": b, "correlation": float(corr.loc[a, b])}
        for i, a in enumerate(corr.columns)
        for b in corr.columns[i + 1 :]
        if abs(corr.loc[a, b]) >= 0.8
    ][:100]
    target_summary = (
        {str(k): int(v) for k, v in frame[target].value_counts().head(30).items()}
        if kind == "classification"
        else {str(k): float(v) for k, v in frame[target].describe().items()}
    )
    associations = {}
    for name, values in features.items():
        if kind == "regression" and pd.api.types.is_numeric_dtype(values):
            value = values.corr(frame[target])
            associations[name] = {"pearson": float(value) if np.isfinite(value) else None}
        elif kind == "classification" and not pd.api.types.is_numeric_dtype(values):
            from sklearn.metrics import normalized_mutual_info_score

            associations[name] = {
                "normalized_mutual_information": float(
                    normalized_mutual_info_score(frame[target].astype(str), values.fillna("<missing>").astype(str))
                )
            }
        elif kind == "classification":
            clean = values.replace([np.inf, -np.inf], np.nan)
            mean, total = clean.mean(), ((clean - clean.mean()) ** 2).sum()
            between = sum(
                group.notna().sum() * (group.mean() - mean) ** 2
                for _, group in clean.groupby(frame[target])
                if group.notna().any()
            )
            associations[name] = {"eta_squared": float(between / total) if total > 0 else None}
    return {
        "rows": len(frame),
        "columns": columns,
        "duplicate_rows": int(frame.duplicated().sum()),
        "high_correlations": correlations,
        "target": target_summary,
        "feature_target_associations": associations,
        "warnings": warnings,
        "limitations": [
            "IQR flags are descriptive, not proof of errors",
            "Leakage checks are heuristic",
            "Random splits do not establish time/group independence",
        ],
    }


def prepare(task: Task, directory):
    from .submission import prepare_submission, read_table

    directory.mkdir(parents=True, exist_ok=True)
    directory.chmod(0o700)
    frame = read_table(task.csv, task.id_column)
    if ROW in frame or TARGET in frame or len(set(frame.columns)) != len(frame.columns):
        raise ValueError("reserved or duplicate columns")
    if task.target not in frame:
        raise ValueError("target missing")
    if task.id_column:
        pd.DataFrame({ROW: np.arange(len(frame)), "original_id": frame[task.id_column]}).to_csv(
            directory / "training-ids.csv", index=False
        )
        frame = frame.drop(columns=task.id_column)
    # Split before profiling: adaptive planning never observes final holdout statistics.
    y = frame[task.target]
    if y.isna().any():
        raise ValueError("target contains missing values")
    labels = None
    if task.kind == "classification":
        encoder = LabelEncoder()
        y = pd.Series(encoder.fit_transform(y), index=frame.index)
        labels = [str(v) for v in encoder.classes_]
        if len(labels) < 2 or len(labels) > 30 or y.value_counts().min() < 5:
            raise ValueError("classification requires 2..30 classes and >=5 examples per class")
        if task.metric == "roc_auc" and len(labels) != 2:
            raise ValueError("MVP roc_auc supports binary classification only")
    else:
        y = pd.to_numeric(y, errors="raise")
        if not np.isfinite(y).all():
            raise ValueError("regression target must be finite")
    indices = np.arange(len(frame))
    stratify = y if task.kind == "classification" else None
    if task.split in {"random", "kfold", "stratified_kfold"}:
        development, holdout = train_test_split(
            indices, test_size=task.holdout_fraction, random_state=task.seed, stratify=stratify
        )
        train, valid = train_test_split(
            development,
            test_size=task.validation_fraction / (1 - task.holdout_fraction),
            random_state=task.seed,
            stratify=y.iloc[development] if stratify is not None else None,
        )
    else:
        key = frame.pop(task.split_column)
        if key.isna().any():
            raise ValueError("missing group/time identifier")
        if task.split in {"group", "stratified_group_kfold"}:
            from sklearn.model_selection import GroupShuffleSplit

            def grouped(ids, fraction):
                splitter = GroupShuffleSplit(n_splits=1, test_size=fraction, random_state=task.seed)
                left, right = next(splitter.split(ids, groups=key.iloc[ids]))
                return ids[left], ids[right]

            development, holdout = grouped(indices, task.holdout_fraction)
            train, valid = grouped(development, task.validation_fraction / (1 - task.holdout_fraction))
        else:
            stamps = pd.to_datetime(key, utc=True, errors="raise")
            ordered = np.sort(stamps.unique())
            train_end = int(len(ordered) * (1 - task.validation_fraction - task.holdout_fraction))
            valid_end = int(len(ordered) * (1 - task.holdout_fraction))
            if not 0 < train_end < valid_end < len(ordered):
                raise ValueError("insufficient distinct timestamps")
            train = indices[stamps < ordered[train_end]]
            valid = indices[(stamps >= ordered[train_end]) & (stamps < ordered[valid_end])]
            holdout = indices[stamps >= ordered[valid_end]]
            development = np.concatenate([train, valid])
        if task.kind == "classification" and set(y.iloc[train]) != set(y):
            raise ValueError("training partition lacks classes")
    cv = []
    if task.split in {"kfold", "stratified_kfold", "stratified_group_kfold"}:
        from sklearn.model_selection import KFold, StratifiedGroupKFold, StratifiedKFold

        method = (
            StratifiedGroupKFold if task.split == "stratified_group_kfold"
            else StratifiedKFold if task.split == "stratified_kfold" else KFold
        )
        splitter = method(n_splits=task.folds, shuffle=True, random_state=task.seed)
        groups = key.iloc[development] if task.split == "stratified_group_kfold" else None
        for a, b in splitter.split(development, y.iloc[development], groups=groups):
            fold_train, fold_valid = development[a], development[b]
            if task.kind == "classification" and set(y.iloc[fold_train]) != set(y):
                raise ValueError("fold training partition lacks classes")
            cv.append({"train": fold_train.tolist(), "validation": fold_valid.tolist()})
        train, valid = np.array(cv[0]["train"]), np.array(cv[0]["validation"])
    features = frame.drop(columns=task.target).replace([np.inf, -np.inf], np.nan)
    development_frame = frame.iloc[development].copy()
    profile = profile_frame(development_frame, task.target, task.kind)
    profile["scope"] = "development partition only; final holdout withheld"
    profile["train_validation_shift"] = distribution_shift(features.iloc[train], features.iloc[valid])
    hashes = pd.util.hash_pandas_object(features, index=False)
    overlapping = len(set(hashes.iloc[train]) & set(hashes.iloc[valid]))
    profile["train_validation_identical_feature_rows"] = overlapping
    if overlapping:
        profile["warnings"].append(
            "Identical feature rows span training and validation; review whether repeated entities require grouping"
        )
    if task.test_csv:
        external = read_table(task.test_csv, task.id_column)
        prepare_submission(task, external, labels, directory)
        if task.id_column:
            external = external.drop(columns=task.id_column)
        if task.split in {"time", "group", "stratified_group_kfold"}:
            external = external.drop(columns=[task.split_column], errors="ignore")
        if set(external.columns) != set(features.columns):
            raise ValueError("external test must contain exactly the feature columns, without target")
        profile["external_test_shift"] = distribution_shift(features.iloc[development], external)
        external = external.reindex(columns=features.columns)
        external.insert(0, ROW, np.arange(len(external)))
        external.to_csv(directory / "external.csv", index=False)
    protocol = {
        "seed": task.seed,
        "strategy": task.split,
        "data_sha256": file_hash(Path(task.csv)),
        "stratified": task.kind == "classification" and task.split == "random",
        "train": train.tolist(),
        "validation": valid.tolist(),
        "holdout": holdout.tolist(),
        "labels": labels,
    }
    if cv:
        protocol["folds"] = cv
    protocol["id"] = digest(protocol)
    pd.DataFrame({ROW: indices, TARGET: y.to_numpy()}).to_csv(directory / "labels.csv", index=False)
    (directory / "labels.csv").chmod(0o600)
    for name, ids in (("train", train), ("validation", valid), ("holdout", holdout)):
        part = features.iloc[ids].copy()
        part.insert(0, ROW, ids)
        if name == "train":
            part[TARGET] = y.iloc[ids].to_numpy()
        part.to_csv(directory / f"{name}.csv", index=False)
    for fold, row in enumerate(cv):
        for part_name in ("train", "validation"):
            idx = row[part_name]
            part = features.iloc[idx].copy()
            part.insert(0, ROW, idx)
            if part_name == "train":
                part[TARGET] = y.iloc[idx].to_numpy()
            part.to_csv(directory / f"fold-{fold}-{part_name}.csv", index=False)
    if cv:
        dev = features.iloc[development].copy()
        dev.insert(0, ROW, development)
        dev[TARGET] = y.iloc[development].to_numpy()
        dev.to_csv(directory / "development.csv", index=False)
    if task.final_refit and task.test_csv:
        full = features.copy()
        full.insert(0, ROW, indices)
        full[TARGET] = y.to_numpy()
        full.to_csv(directory / "refit.csv", index=False)
    return {
        "profile": profile,
        "protocol": protocol,
        "features": list(features.columns),
        "feature_hashes": hashes,
        "y": y,
        "directory": directory,
        "ids": {"train": train, "validation": valid, "holdout": holdout},
    }
