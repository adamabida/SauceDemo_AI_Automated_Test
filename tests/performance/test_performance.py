import pytest
from sauce_ai.scenarios import execute


@pytest.mark.performance
def test_performance(case,page,record_property):
    execute(case['automation_id'],page,record_property)
