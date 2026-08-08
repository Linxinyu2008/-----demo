import math
from pathlib import Path
from typing import Any

import pandas as pd

from data_analyst_agent.domain.models import ColumnProfile, DatasetProfile

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".parquet"}
SENSITIVE_NAME_PARTS = {
    "password",
    "passwd",
    "secret",
    "token",
    "api_key",
    "apikey",
    "身份证",
    "手机号",
    "手机号码",
    "电话",
    "邮箱",
    "email",
}


class UnsupportedDataSourceError(ValueError):
    pass


def _read_dataframe(path: Path) -> tuple[pd.DataFrame, str | None]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path), None
    if suffix in {".xlsx", ".xls"}:
        book = pd.ExcelFile(path)
        sheet_name = book.sheet_names[0]
        return pd.read_excel(book, sheet_name=sheet_name), sheet_name
    if suffix == ".parquet":
        return pd.read_parquet(path), None
    raise UnsupportedDataSourceError(f"Unsupported file extension: {suffix}")


def _json_safe(value: Any) -> Any:
    if pd.isna(value):
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def _is_sensitive(column_name: str) -> bool:
    lowered = column_name.strip().lower()
    return any(part in lowered for part in SENSITIVE_NAME_PARTS)


def profile_dataset(path: Path) -> DatasetProfile:
    dataframe, sheet_name = _read_dataframe(path)
    row_count = int(len(dataframe))
    profiles: list[ColumnProfile] = []

    for name in dataframe.columns:
        series = dataframe[name]
        missing_count = int(series.isna().sum())
        sensitive = _is_sensitive(str(name))
        examples: list[Any] = []
        if not sensitive:
            examples = [_json_safe(value) for value in series.dropna().head(3).tolist()]
        profiles.append(
            ColumnProfile(
                name=str(name),
                dtype=str(series.dtype),
                missing_count=missing_count,
                missing_rate=(missing_count / row_count) if row_count else 0.0,
                unique_count=int(series.nunique(dropna=True)),
                sensitive_candidate=sensitive,
                examples=examples,
            )
        )

    return DatasetProfile(
        rows=row_count,
        columns=int(len(dataframe.columns)),
        duplicate_rows=int(dataframe.duplicated().sum()),
        sampled=False,
        sheet_name=sheet_name,
        column_profiles=profiles,
    )

