import numpy as np
import pandas as pd

from ml_assignment.problem2 import REPRESENTATIONS, build_representation, time_split


def small_frame():
    rows = []
    for hour in range(24):
        rows.append(
            {
                "instant": hour + 1,
                "dteday": "2011-01-01",
                "season": 1,
                "yr": 0,
                "mnth": 1,
                "hr": hour,
                "holiday": 0,
                "weekday": 6,
                "workingday": 0,
                "weathersit": 1,
                "temp": 0.3,
                "atemp": 0.3,
                "hum": 0.7,
                "windspeed": 0.1,
                "casual": hour,
                "registered": 2 * hour,
                "cnt": 3 * hour,
            }
        )
    return pd.DataFrame(rows)


def test_leakage_columns():
    frame = small_frame()
    forbidden = {"instant", "casual", "registered", "cnt"}
    for representation in REPRESENTATIONS:
        x, names = build_representation(frame, representation)
        assert x.shape == (len(frame), len(names))
        assert forbidden.isdisjoint(names)
        assert np.isfinite(x).all()


def test_fourier_cycle():
    frame = pd.concat([small_frame().iloc[[0]], small_frame().iloc[[0]]], ignore_index=True)
    frame.loc[1, "hr"] = 24
    x, names = build_representation(frame, "fourier_k6")
    hour_columns = [index for index, name in enumerate(names) if name.startswith("hour_")]
    np.testing.assert_allclose(x[0, hour_columns], x[1, hour_columns], atol=1e-12)


def test_ordered_split():
    frame = pd.concat([small_frame(), small_frame().assign(dteday="2011-01-02")])
    train, validation, test = time_split(frame.sample(frac=1.0, random_state=2))
    assert len(train) + len(validation) + len(test) == len(frame)
    assert (train[["dteday", "hr"]].iloc[-1].tolist() <= validation[["dteday", "hr"]].iloc[0].tolist())
    assert (validation[["dteday", "hr"]].iloc[-1].tolist() <= test[["dteday", "hr"]].iloc[0].tolist())
