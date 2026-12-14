from collections import Counter


def analyze(payload):
    assemblies, build = payload['assemblies'], payload['build']
    if not isinstance(assemblies, dict) or not isinstance(build, dict) or not build:
        raise ValueError('Provide a dictionary of assemblies and at least one item to build')

    def quantities(mapping, label):
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError(f'{label} must have at least one item')
        for name, count in mapping.items():
            if not isinstance(name, str) or not name.strip() or type(count) is not int or count < 1:
                raise ValueError('Use nonempty names and positive integer quantities')
        return mapping.items()

    children = {}
    for name, mapping in assemblies.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError('Assembly names must be nonempty')
        children[name] = quantities(mapping, name)
    build_items = quantities(build, 'Build')
    expanded = {}

    def parts(name):
        return expanded[name] if name in children else {name: 1}

    for root in children:
        if root in expanded:
            continue
        active = {root}
        stack = [(root, iter(children[root]))]
        while stack:
            name, pending = stack[-1]
            child = next(pending, None)
            if child is not None:
                child_name, _ = child
                if child_name in active:
                    raise ValueError(f'Circular assembly: {child_name}')
                if child_name in children and child_name not in expanded:
                    active.add(child_name)
                    stack.append((child_name, iter(children[child_name])))
                continue
            combined = Counter()
            for child_name, count in children[name]:
                for part, amount in parts(child_name).items():
                    combined[part] += amount * count
            expanded[name] = combined
            stack.pop()
            active.remove(name)

    material = Counter()
    breakdown = {}
    for name, count in build_items:
        required = {part: amount * count for part, amount in sorted(parts(name).items())}
        breakdown[name] = required
        material.update(required)
    return {'parts': dict(sorted(material.items())), 'distinctParts': len(material), 'byBuildItem': breakdown}

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
