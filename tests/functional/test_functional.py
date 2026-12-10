import pytest
from sauce_ai.scenarios import execute


@pytest.mark.functional
def test_functional(case,page,record_property):
    execute(case['automation_id'],page,record_property)
