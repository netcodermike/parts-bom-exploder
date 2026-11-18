from collections import Counter
from functools import cache


def analyze(payload):
    assemblies, build = payload['assemblies'], payload['build']
    if not isinstance(assemblies, dict) or not isinstance(build, dict) or not build:
        raise ValueError('Provide a dictionary of assemblies and at least one item to build')

    def quantities(mapping):
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError('Each assembly must have at least one child')
        for name, count in mapping.items():
            if not name.strip() or type(count) is not int or count < 1:
                raise ValueError('Use nonempty names and positive integer quantities')
        return mapping.items()

    active = set()

    @cache
    def parts(name):
        if name in active:
            raise ValueError(f'Circular assembly: {name}')
        if name not in assemblies:
            return {name: 1}
        active.add(name)
        combined = combine(assemblies[name])
        active.remove(name)
        return combined

    def combine(mapping):
        total = Counter()
        for name, count in quantities(mapping):
            for part, amount in parts(name).items():
                total[part] += amount * count
        return dict(sorted(total.items()))

    for name in assemblies:
        if not name.strip():
            raise ValueError('Assembly names must be nonempty')
        parts(name)
    material = combine(build)
    return {'parts': material, 'distinctParts': len(material)}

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
