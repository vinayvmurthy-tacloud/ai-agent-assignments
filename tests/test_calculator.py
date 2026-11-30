from src.calculator import calculate_error_rate

def test_error_rate_normal():
    assert round(calculate_error_rate(2, 20), 2) == 10.0

def test_error_rate_zero_total():
    assert calculate_error_rate(0, 0) == 0.0