import pytest
from sauce_ai.scenarios import execute


@pytest.mark.cross_browser
def test_cross_browser(case,page,record_property):
    execute(case['automation_id'],page,record_property)
