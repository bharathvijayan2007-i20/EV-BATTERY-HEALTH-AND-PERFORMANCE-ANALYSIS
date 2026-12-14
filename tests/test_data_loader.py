
from io import StringIO
import pytest
from src.data_loader import load_battery_csv

def test_loader_sorts_by_cycle_and_time():
    csv = StringIO(
        "time_s,voltage_v,current_a,temperature_c,cycle\n"
        "2,3.7,1,25,1\n0,3.8,1,24,1\n"
    )
    df = load_battery_csv(csv)
    assert df["time_s"].tolist() == [0, 2]

def test_loader_rejects_missing_columns():
    with pytest.raises(ValueError):
        load_battery_csv(StringIO("time_s,voltage_v\n0,3.7\n"))
