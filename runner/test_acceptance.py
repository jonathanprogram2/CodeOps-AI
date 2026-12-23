"""Trust these requirements, not the model-generated test suite."""
from solution import normalize_model_name
import pytest

@pytest.mark.parametrize("original, expected", [
    ("MyModel", "mymodel"),
    ("  Qwen3:8B  ", "qwen3:8b"),
    ("\tMiXeD\n", "mixed"),
    ("  Two Words  ", "two words"),
])
def test_valid(original, expected):
    assert normalize_model_name(original) == expected

@pytest.mark.parametrize("original", ["", " ", "\t\n"])
def test_blank(original):
    with pytest.raises(ValueError):
        normalize_model_name(original)
