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
    if not any(isinstance(node, ast.FunctionDef) and node.name == "build_pipeline" for node in tree.body):
        errors.append("build_pipeline(frame, card, kind, seed) is required")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [n.name for n in node.names] if isinstance(node, ast.Import) else [node.module or ""]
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
