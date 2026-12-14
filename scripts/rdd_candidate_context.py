#!/usr/bin/env python3
# Run me when: reviewing exact Python candidate identities and their source contexts.
"""Locate receipt candidates without assigning a disposition or changing a gate."""
import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path
import sys

if __package__:
    from scripts.check_rdd_coverage import digest
else:
    from check_rdd_coverage import digest

ROOT = Path(__file__).resolve().parents[1]


def contexts(path, text):
    found = defaultdict(list)

    class Visitor(ast.NodeVisitor):
        def __init__(self):
            self.scope = []

        def visit_FunctionDef(self, node):
            self.scope.append(node.name)
            self.generic_visit(node)
            self.scope.pop()

        visit_AsyncFunctionDef = visit_FunctionDef
        visit_ClassDef = visit_FunctionDef

        def add(self, node, kind, value):
            found[(path, kind, digest(value))].append({
                'line': node.lineno, 'column': node.col_offset,
                'scope': '.'.join(self.scope) or '<module>',
                'expression': ast.get_source_segment(text, node),
            })

        def visit_Constant(self, node):
            self.add(node, 'python_literal', node.value)

        def visit_Compare(self, node):
            self.add(node, 'python_comparison', ast.dump(node, include_attributes=False))
            self.generic_visit(node)

        def visit_Call(self, node):
            if (isinstance(node.func, ast.Attribute) and node.func.attr in {'get', 'setdefault'}
                    and len(node.args) >= 2):
                self.add(node, 'python_fallback', ast.dump(node, include_attributes=False))
            self.generic_visit(node)

    Visitor().visit(ast.parse(text, filename=path))
    return found


def locate(path, text, members, kind):
    """Return exact contexts; receipt counts may be less than total census counts."""
    found = contexts(path, text)
    output = []
    for value_hash, count in sorted(members.items()):
        hits = found.get((path, kind, value_hash), [])
        if not isinstance(count, int) or count <= 0 or len(hits) < count:
            raise ValueError(f'missing or changed candidate: {path}: {kind}: {value_hash}')
        output.append({'digest': value_hash, 'added_count': count,
                       'total_count': len(hits), 'contexts': hits})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', help='exact repository-relative Python source path')
    parser.add_argument('kind', choices=('python_literal', 'python_comparison', 'python_fallback'))
    args = parser.parse_args()
    try:
        receipt = json.loads((ROOT / 'docs/rdd-candidate-deltas.json').read_text())
        groups = [g for g in receipt['groups'] if g['path'] == args.path and g['kind'] == args.kind]
        if len(groups) != 1:
            raise ValueError('expected exactly one matching unreviewed receipt group')
        path = Path(args.path)
        if path.is_absolute() or '..' in path.parts or path.suffix != '.py':
            raise ValueError('unsafe source path')
        source = ROOT / path
        if source.is_symlink():
            raise ValueError('unsafe source symlink')
        print(json.dumps(locate(args.path, source.read_text(), groups[0]['members'], args.kind), indent=2))
    except (OSError, ValueError, KeyError, SyntaxError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
