import pytest

from xrd_practical.domain.bragg import d_cubic, ka2_position, lattice_parameter, offset_angle, two_theta
from xrd_practical.domain.naming import parse_hkl
from xrd_practical.domain.quant import rir_weight_percent


def test_lif_reflections_match_prelab_values() -> None:
    assert two_theta(d_cubic(4.03, (0, 0, 2))) == pytest.approx(44.95, abs=0.01)
    assert two_theta(d_cubic(4.03, (2, 0, 4))) == pytest.approx(117.47, abs=0.01)
    assert offset_angle((0, 0, 1), (2, 0, 4)) == pytest.approx(26.57, abs=0.01)


def test_lattice_parameter_inverts_bragg() -> None:
    assert lattice_parameter(two_theta(d_cubic(5.64, (2, 0, 0))), (2, 0, 0)) == pytest.approx(5.64)


def test_unreachable_reflection_raises() -> None:
    with pytest.raises(ValueError):
        two_theta(0.5)


def test_ka2_sits_above_ka1() -> None:
    t2 = ka2_position(80.0)
    assert t2 is not None and 0.2 < t2 - 80.0 < 0.3


def test_rir_matches_hand_calculation() -> None:
    # I/RIR: A = 100/2 = 50, B = 60/1 = 60 -> A = 50/110
    wt = rir_weight_percent({"A": 100, "B": 60}, {"A": 2.0, "B": 1.0})
    assert wt["A"] == pytest.approx(100 * 50 / 110)
    assert sum(wt.values()) == pytest.approx(100)


@pytest.mark.parametrize("heights,rir", [({"A": 1}, {}), ({"A": 1}, {"A": 0}), ({"A": 0}, {"A": 1})])
def test_rir_rejects_bad_input(heights: dict, rir: dict) -> None:
    with pytest.raises(ValueError):
        rir_weight_percent(heights, rir)


@pytest.mark.parametrize(
    "stem,hkl", [("LiF_002", (0, 0, 2)), ("sampleA-204", (2, 0, 4)), ("LiF (004)", (0, 0, 4)), ("mix_A", None)]
)
def test_parse_hkl(stem: str, hkl: tuple | None) -> None:
    assert parse_hkl(stem) == hkl
