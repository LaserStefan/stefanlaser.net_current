#!/usr/bin/env python3
"""Fail if the CMS configuration is not valid YAML or has a key twice.
Sveltia refuses such a file and nobody can log in; plain YAML loaders silently keep the last key."""
import sys
import yaml


class Strict(yaml.SafeLoader):
    pass


def mapping(loader, node, deep=False):
    keys = [loader.construct_object(k, deep=deep) for k, _ in node.value]
    twice = sorted({k for k in keys if keys.count(k) > 1})
    if twice:
        raise yaml.YAMLError(f"key used twice: {', '.join(map(str, twice))} (line {node.start_mark.line + 1})")
    return loader.construct_mapping(node, deep)


Strict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)

path = sys.argv[1] if len(sys.argv) > 1 else "static/admin/config.yml"
try:
    yaml.load(open(path, encoding="utf-8"), Loader=Strict)
except yaml.YAMLError as e:
    print(f"::error title=CMS configuration::{path}: {e}".replace("\n", " "))
    sys.exit(1)
print(f"{path}: ok")
