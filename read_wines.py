import collections
import math
from pathlib import Path
from typing import Any, Dict, Iterable, List

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
DATA_DIR.mkdir(exist_ok=True)

CATEGORY_HEADERS = {'категория', 'category', 'categories'}


def find_category_key(headers: Iterable[str]) -> str:
    lower_headers = {header.lower(): header for header in headers}
    for candidate in CATEGORY_HEADERS:
        if candidate in lower_headers:
            return lower_headers[candidate]
    raise ValueError('Category column not found in Excel headers.')


def load_product_categories(path: Path) -> Dict[str, List[Dict[str, Any]]]:
    if not path.exists():
        raise FileNotFoundError(
            f'Excel file not found: {path}. '
            'Поместите файл данных в указанную папку и запустите проект снова.'
        )

    products = pd.read_excel(path, na_values=None, keep_default_na=False).to_dict(orient='records')
    grouped: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)

    if not products:
        return {}

    category_key = find_category_key(products[0].keys())
    for product in products:
        normalized = {
            key: (
                '' if (value is None or (isinstance(value, float) and math.isnan(value)))
                else int(value) if isinstance(value, float) and value.is_integer()
                else value
            )
            for key, value in product.items()
            if key
        }
        category = normalized.get(category_key, '') or 'Без категории'
        grouped[category].append(normalized)

    return grouped
