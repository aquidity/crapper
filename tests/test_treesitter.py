import pytest

from crapper.languages.treesitter import parse

_SAMPLES = [
    ("dart", "int place() { return 1; }\n", "program"),
    ("ruby", "def place\n  1\nend\n", "program"),
    ("python", "def place():\n    return 1\n", "module"),
]


@pytest.mark.parametrize(("language", "source", "root_type"), _SAMPLES)
def test_helper_parses_sample_without_errors(language, source, root_type):
    data, tree = parse(source, language)
    assert tree.root_node.type == root_type
    assert not tree.root_node.has_error
    assert data == source.encode("utf-8")
