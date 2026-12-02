"""Small KiCad S-expression reader/writer. Retains atom versus string types."""
import json
import re


class Atom(str):
    pass


def parse(text):
    stack = []
    root = None
    for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', text):
        if token == '(':
            node = []
            if stack:
                stack[-1].append(node)
            else:
                root = node
            stack.append(node)
        elif token == ')':
            stack.pop()
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else Atom(token))
    if stack:
        raise ValueError('Unbalanced input')
    return root


def children(node, key):
    return [child for child in node if isinstance(child, list) and child and child[0] == key]


def one(node, key):
    items = children(node, key)
    return items[0] if items else []


def n(key, *values):
    return [Atom(key), *values]


def dump(node, level=0):
    def scalar(value):
        if isinstance(value, Atom):
            return str(value)
        if isinstance(value, str):
            return json.dumps(value, ensure_ascii=False)
        return str(value)
    atoms = [value for value in node if not isinstance(value, list)]
    nested = [value for value in node if isinstance(value, list)]
    prefix = '(' + ' '.join(scalar(value) for value in atoms)
    if not nested:
        return prefix + ')'
    return prefix + '\n' + '\n'.join('\t' * (level + 1) + dump(value, level + 1) for value in nested) + '\n' + '\t' * level + ')'


def properties(node):
    return {child[1]: child[2] for child in children(node, 'property')}
