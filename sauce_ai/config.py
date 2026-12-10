'Local configuration. Credentials are read from environment variables.'
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path=None):
    path = Path(path or ROOT / '.env')
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            if line.strip() and not line.lstrip().startswith('#') and '=' in line:
                name, value = line.split('=', 1)
                os.environ.setdefault(name.strip(), value.strip().strip('\"').strip("'"))


load_env()
DATA = ROOT / 'data'
REPORTS = ROOT / 'reports'
SUITES = ('functional', 'cross_browser', 'responsive', 'performance')
LABELS = dict(zip(SUITES, ('Functional', 'Cross-browser', 'Responsive design', 'Performance and robustness')))
BASE_URL = 'https://www.saucedemo.com'
MODEL = os.getenv('GEMINI_MODEL', 'gemini-flash-latest')
