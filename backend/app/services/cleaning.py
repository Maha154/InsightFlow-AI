
import pandas as pd


def generate_cleaning_report(df: pd.DataFrame) -> dict:
    """Identify data-quality issues without modifying the dataset."""

    missing_values = {
        str(column): int(count)
        for column, count in df.isnull().sum().items()
        if count > 0
    }

    duplicate_count = int(df.duplicated().sum())

    constant_columns = [
        str(column)
        for column in df.columns
        if df[column].nunique(dropna=False) <= 1
    ]

    suggestions = []

    if missing_values:
        suggestions.append({
            "issue": "Missing values",
            "count": sum(missing_values.values()),
            "columns": missing_values,
            "suggestion": (
                "Review each affected column and choose "
                "an appropriate missing-value strategy."
            ),
        })

    if duplicate_count:
        suggestions.append({
            "issue": "Duplicate rows",
            "count": duplicate_count,
            "suggestion": (
                "Review duplicate records before removing them."
            ),
        })

    if constant_columns:
        suggestions.append({
            "issue": "Constant columns",
            "columns": constant_columns,
            "suggestion": (
                "Check whether these columns provide useful information."
            ),
        })

    return {
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "missing_values": missing_values,
        "duplicate_rows": duplicate_count,
        "constant_columns": constant_columns,
        "suggestions": suggestions,
    }
