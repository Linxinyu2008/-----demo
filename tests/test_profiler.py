from pathlib import Path

import pandas as pd

from data_analyst_agent.services.data_profiler import profile_dataset


def test_profile_uses_real_rows_and_hides_sensitive_examples(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    pd.DataFrame(
        {
            "group": ["A", "A", "B"],
            "value": [1.0, None, 3.0],
            "email": ["a@example.com", "b@example.com", "c@example.com"],
        }
    ).to_csv(path, index=False)

    profile = profile_dataset(path)

    assert profile.rows == 3
    assert profile.columns == 3
    value_profile = next(column for column in profile.column_profiles if column.name == "value")
    email_profile = next(column for column in profile.column_profiles if column.name == "email")
    assert value_profile.missing_count == 1
    assert email_profile.sensitive_candidate is True
    assert email_profile.examples == []

