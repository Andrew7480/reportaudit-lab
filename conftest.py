import sys
from pathlib import Path

# Añadir el directorio app a sys.path para importaciones directas
root_dir = Path(__file__).resolve().parent
app_dir = root_dir / "app"
if str(app_dir) not in sys.path:
    sys.path.insert(0, str(app_dir))
