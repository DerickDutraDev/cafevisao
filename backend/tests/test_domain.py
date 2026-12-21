import numpy as np
import pytest
from fastapi import HTTPException

from inference import interpret
from src.analyses import MAX_BYTES, validate_image

LABELS = [{"name": "A", "recommendation": "Revisar A"}, {"name": "B", "recommendation": "Revisar B"}]


@pytest.mark.parametrize("scores,expected", [([0.25, 0.75], "completed"), ([0.3, 0.7], "inconclusive")])
def test_threshold(scores, expected):
    result = interpret(np.array([scores]), LABELS, .75)
    assert result[0] == expected
    assert result[1] == ("B" if expected == "completed" else None)
    if expected == "inconclusive":
        assert "B (70,0%)" in result[3]
        assert "limiar de 75%" in result[3]


@pytest.mark.parametrize("scores", [[[float("nan"), 0]], [[1, 1]], [[1]], [[-1, 2]]])
def test_reject_invalid_outputs(scores):
    with pytest.raises(ValueError):
        interpret(np.array(scores), LABELS, .75)


@pytest.mark.parametrize("content,code", [(b"abc", 422), (bytes(MAX_BYTES + 1), 413)])
def test_reject_invalid_upload(content, code):
    with pytest.raises(HTTPException) as error:
        validate_image(content)
    assert error.value.status_code == code
