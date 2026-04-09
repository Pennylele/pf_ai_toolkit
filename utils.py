from datetime import date, datetime
from typing import Any, Dict, List


def serialize_dates(data: Dict | List) -> Any:
    """
    Recursively finds date/datetime objects and converts them to ISO strings.
    This works for single dicts or lists of dicts.
    """
    if isinstance(data, list):
        return [serialize_dates(item) for item in data]

    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, (datetime, date)):
                data[key] = value.isoformat()
            elif isinstance(value, (dict, list)):
                data[key] = serialize_dates(value)
        return data

    return data
