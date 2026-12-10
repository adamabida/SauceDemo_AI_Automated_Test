import pytest
from sauce_ai.scenarios import execute


@pytest.mark.responsive
def test_responsive(case,page,record_property):
    execute(case['automation_id'],page,record_property)
