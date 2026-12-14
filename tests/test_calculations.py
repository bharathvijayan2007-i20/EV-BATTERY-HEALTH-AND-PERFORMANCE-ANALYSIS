
import numpy as np
import pytest
from src.battery_calculations import (
    calculate_power, integrate_discharge_energy_wh,
    coulomb_count_soc, capacity_soh
)

def test_power():
    assert np.allclose(calculate_power([3, 4], [2, -1]), [6, -4])

def test_discharge_energy():
    # 10 W for 360 seconds = 1 Wh
    energy = integrate_discharge_energy_wh([0, 360], [10, 10], [1, 1])
    assert energy == pytest.approx(1.0)

def test_coulomb_counting():
    # 1 A for 1800 s removes 0.5 Ah from a 1 Ah cell: 50% SOC remains.
    soc = coulomb_count_soc([0, 1800], [1, 1], 1.0, 100.0)
    assert soc[-1] == pytest.approx(50.0)

def test_capacity_soh():
    assert capacity_soh(1.8, 2.0) == pytest.approx(90.0)

def test_invalid_capacity():
    with pytest.raises(ValueError):
        coulomb_count_soc([0, 1], [1, 1], 0)
