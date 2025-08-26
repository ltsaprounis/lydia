"""Tests for main functions."""
from lydia.main import *

def test_square_index_coordinates_inverse():
    """Tests that get_square_index and get square_coordinates are inverses"""
    for i in [20, 25, 77, 80, 109]:
        assert get_square_index(*get_square_coordinates(i)) == i

