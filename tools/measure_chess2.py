"""Reproduce the standard-library source metrics used in the Chess2 reports."""

import ast
import json
import statistics
import tokenize
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    Path("chess2") / "app.py",
    Path("chess2") / "board.py",
    Path("chess2") / "cards.py",
    Path("chess2") / "moves.py",
)
CONTROL_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.Try,
)


def block_metrics(statements, nesting=0):
    score = 0
    max_depth = nesting

    for statement in statements:
        if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue

        if isinstance(statement, CONTROL_NODES):
            score += 1 + nesting
            child_depth = nesting + 1
            max_depth = max(max_depth, child_depth)
            body_score, body_depth = block_metrics(statement.body, child_depth)
            score += body_score
            max_depth = max(max_depth, body_depth)

            if statement.orelse:
                is_elif = (
                    isinstance(statement, ast.If)
                    and len(statement.orelse) == 1
                    and isinstance(statement.orelse[0], ast.If)
                )
                if not is_elif:
                    score += 1
                branch_depth = nesting if is_elif else child_depth
                else_score, else_depth = block_metrics(
                    statement.orelse, branch_depth
                )
                score += else_score
                max_depth = max(max_depth, else_depth)

            if isinstance(statement, ast.Try):
                for handler in statement.handlers:
                    score += 1 + nesting
                    handler_score, handler_depth = block_metrics(
                        handler.body, child_depth
                    )
                    score += handler_score
                    max_depth = max(max_depth, handler_depth)
                final_score, final_depth = block_metrics(
                    statement.finalbody, child_depth
                )
                score += final_score
                max_depth = max(max_depth, final_depth)
            continue

        for value in ast.iter_child_nodes(statement):
            if isinstance(value, ast.stmt):
                child_score, child_depth = block_metrics([value], nesting)
                score += child_score
                max_depth = max(max_depth, child_depth)

    return score, max_depth


def source_metrics(path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    tree = ast.parse(text, filename=str(path))
    functions = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]

    with path.open("rb") as source_file:
        comment_rows = {
            token.start[0]
            for token in tokenize.tokenize(source_file.readline)
            if token.type == tokenize.COMMENT
        }

    function_rows = []
    for node in functions:
        score, depth = block_metrics(node.body)
        function_rows.append(
            {
                "name": node.name,
                "lines": node.end_lineno - node.lineno + 1,
                "cognitive_score": score,
                "max_control_nesting": depth,
            }
        )

    nonblank = [line for line in lines if line.strip()]
    lengths = [len(line) for line in nonblank]
    return {
        "file": str(path.relative_to(ROOT)),
        "physical_lines": len(lines),
        "blank_lines": sum(not line.strip() for line in lines),
        "comment_lines": len(comment_rows),
        "nonblank_line_count": len(nonblank),
        "nonblank_line_length_sum": sum(lengths),
        "function_count": len(functions),
        "mean_function_lines": (
            statistics.mean(item["lines"] for item in function_rows)
            if function_rows
            else 0
        ),
        "mean_nonblank_line_length": (
            statistics.mean(lengths) if lengths else 0
        ),
        "max_line_length": max(lengths, default=0),
        "indented_nonblank_lines": sum(
            line[:1].isspace() for line in nonblank
        ),
        "tab_indented_lines": sum(line.startswith("\t") for line in nonblank),
        "functions": function_rows,
    }


def main():
    reports = [source_metrics(ROOT / relative_path) for relative_path in SOURCES]
    all_functions = [
        {**function, "file": report["file"]}
        for report in reports
        for function in report["functions"]
    ]
    print(
        json.dumps(
            {
                "files": reports,
                "totals": {
                    "physical_lines": sum(item["physical_lines"] for item in reports),
                    "blank_lines": sum(item["blank_lines"] for item in reports),
                    "comment_lines": sum(item["comment_lines"] for item in reports),
                    "nonblank_line_count": sum(
                        item["nonblank_line_count"] for item in reports
                    ),
                    "nonblank_line_length_sum": sum(
                        item["nonblank_line_length_sum"] for item in reports
                    ),
                    "function_count": sum(item["function_count"] for item in reports),
                    "mean_function_lines": statistics.mean(
                        item["lines"] for item in all_functions
                    ),
                    "mean_nonblank_line_length": (
                        sum(item["nonblank_line_length_sum"] for item in reports)
                        / sum(item["nonblank_line_count"] for item in reports)
                    ),
                    "max_line_length": max(
                        item["max_line_length"] for item in reports
                    ),
                    "max_control_nesting": max(
                        (
                            function["max_control_nesting"]
                            for function in all_functions
                        ),
                        default=0,
                    ),
                    "max_cognitive_score": max(
                        (
                            function["cognitive_score"]
                            for function in all_functions
                        ),
                        default=0,
                    ),
                },
                "highest_cognitive_scores": sorted(
                    all_functions,
                    key=lambda item: (-item["cognitive_score"], item["name"]),
                )[:5],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
