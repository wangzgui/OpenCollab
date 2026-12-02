import ast


def inspect_code(source: str) -> list[str]:
    """A narrow pipeline-builder contract, not a Python security sandbox."""
    errors = []
    if len(source.encode()) > 64000:
        return ["candidate source exceeds 64KB"]
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"syntax error at line {exc.lineno}"]
    if len(tree.body) == 1 and isinstance(tree.body[0], ast.Expr) and source.strip().endswith((".json", ".py", ".csv")):
        errors.append("source: received a filename; omit source for the standard pipeline or supply Python text")
    entries = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build_pipeline"]
    if len(entries) != 1 or [arg.arg for arg in entries[0].args.args] != ["frame", "card", "kind", "seed"]:
        errors.append("build_pipeline(frame, card, kind, seed) is required")
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "card":
            if node.attr not in {"get", "items", "keys", "values", "copy"}:
                errors.append(f"source line {node.lineno}: card is a dict; use card[{node.attr!r}]")
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [n.name for n in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            if isinstance(node, ast.ImportFrom) and node.module in {"catboost", "lightgbm", "xgboost"}:
                allowed = {
                    "catboost": {"CatBoostClassifier", "CatBoostRegressor"},
                    "lightgbm": {"LGBMClassifier", "LGBMRegressor"},
                    "xgboost": {"XGBClassifier", "XGBRegressor"},
                }[node.module]
                if not {alias.name for alias in node.names} <= allowed:
                    errors.append("unsupported boosting import: import only the approved estimator class")
                continue
            if any(not (name == "sklearn" or name.startswith("sklearn.")) for name in names):
                errors.append("only sklearn imports are allowed; remove import: " + ", ".join(names))
        if isinstance(node, ast.Attribute) and (
            node.attr.startswith("_")
            or node.attr in {"fit", "fit_transform", "partial_fit", "to_csv", "to_pickle", "dump", "load"}
        ):
            errors.append(f"prohibited attribute: {node.attr}")
        if isinstance(node, ast.Name) and node.id in {
            "eval",
            "exec",
            "open",
            "compile",
            "__import__",
            "getattr",
            "setattr",
            "globals",
            "locals",
            "breakpoint",
            "input",
        }:
            errors.append(f"prohibited name: {node.id}")
        if isinstance(node, (ast.Global, ast.Nonlocal, ast.AsyncFunctionDef)):
            errors.append("global/nonlocal/async declarations are not supported")
    return sorted(set(errors))
