"""
Unit tests for GeometryCalculator pure-math methods.

Run with:
    .venv/Scripts/pytest tests/ -v
"""

import numpy as np
import pytest
from geometry_engine import GeometryCalculator


# ---------------------------------------------------------------------------
# Shared fixture — minimal dataStorage with default normative tables
# ---------------------------------------------------------------------------

SETTINGS = {
    "I": [
        [0,   80,  80, 100, 130],
        [80,  230, 80, 100, 150],
        [230, 250, 70, 100, 130],
        [250, 300, 70,  80, 100],
        [300, 360, 60,  65,  90],
    ],
    "dI": [
        [0,   100, 50, 85, 100],
        [100, 120, 40, 85,  85],
        [120, 170, 40, 50,  60],
        [170, 230, 25, 30,  40],
    ],
    "nLin": [
        [0,   80,  10,  500, 6,  500, 6,  400],
        [80,  120, 10,  800, 7,  560, 6,  480],
        [120, 160, 10, 1200, 8,  960, 7,  840],
        [160, 200, 10, 1600, 8, 1280, 7, 1120],
        [200, 360,  7, 2000, 6, 1200, 5, 1000],
    ],
    "nILin": [
        [0,   160, 10, 4, 4],
        [160, 200, 10, 8, 6],
        [200, 360, 10, 9, 6],
    ],
}


@pytest.fixture
def calc():
    data = {"settingsData": SETTINGS, "LandXML": {}}
    return GeometryCalculator(data)


# ---------------------------------------------------------------------------
# calculateCant  —  D = 11.8 * v^2 * kappa - I
# ---------------------------------------------------------------------------

class TestCalculateCant:

    def test_normal(self, calc):
        # D = 11.8 * 120^2 / 300 - 80 = 567.2 - 80 = 487.2
        assert calc.calculateCant(120, 80, 1/300) == pytest.approx(486.4, rel=1e-6)

    def test_zero_speed(self, calc):
        # D = 0 - I = -I
        assert calc.calculateCant(0, 80, 1/300) == pytest.approx(-80.0)

    def test_zero_cant_deficiency(self, calc):
        # Equilibrium cant: D = 11.8 * v^2 * kappa
        assert calc.calculateCant(120, 0, 1/300) == pytest.approx(11.8 * 120**2 / 300, rel=1e-9)

    def test_zero_kappa(self, calc):
        # No curvature — straight line
        assert calc.calculateCant(120, 80, 0) == pytest.approx(-80.0)

    def test_symmetry_with_cant_def(self, calc):
        # D + I must equal equilibrium value 11.8 * v^2 * kappa
        v, I, kappa = 100, 60, 1/400
        D = calc.calculateCant(v, I, kappa)
        assert D + I == pytest.approx(11.8 * v**2 * kappa, rel=1e-9)

    @pytest.mark.parametrize("v,I,kappa", [
        (80,  50, 1/300),
        (160, 130, 1/500),
        (40,  20, 1/200),
    ])
    def test_parametrized(self, calc, v, I, kappa):
        assert calc.calculateCant(v, I, kappa) == pytest.approx(11.8 * v**2 * kappa - I, rel=1e-9)


# ---------------------------------------------------------------------------
# calculateCantDef  —  I = 11.8 * v^2 * kappa - D
# ---------------------------------------------------------------------------

class TestCalculateCantDef:

    def test_normal(self, calc):
        # I = 11.8 * 120^2 / 300 - 100 = 466.4
        assert calc.calculateCantDef(120, 100, 1/300) == pytest.approx(466.4, rel=1e-6)

    def test_zero_speed(self, calc):
        assert calc.calculateCantDef(0, 100, 1/300) == pytest.approx(-100.0)

    def test_zero_cant(self, calc):
        assert calc.calculateCantDef(120, 0, 1/300) == pytest.approx(11.8 * 120**2 / 300, rel=1e-9)

    def test_zero_kappa(self, calc):
        assert calc.calculateCantDef(120, 100, 0) == pytest.approx(-100.0)

    def test_inverse_of_calculate_cant(self, calc):
        # calculateCantDef(v, calculateCant(v, I, k), k) must recover I
        v, I, kappa = 100, 60, 1/400
        D = calc.calculateCant(v, I, kappa)
        assert calc.calculateCantDef(v, D, kappa) == pytest.approx(I, rel=1e-9)

    @pytest.mark.parametrize("v,D,kappa", [
        (80,  100, 1/300),
        (120, 150, 1/500),
        (40,   50, 1/200),
    ])
    def test_parametrized(self, calc, v, D, kappa):
        assert calc.calculateCantDef(v, D, kappa) == pytest.approx(11.8 * v**2 * kappa - D, rel=1e-9)


# ---------------------------------------------------------------------------
# calculateSpeed  —  v = floor(sqrt((D+I) / (11.8*kappa)) / step) * step
# ---------------------------------------------------------------------------

class TestCalculateSpeed:

    def test_zero_kappa_returns_vInit(self, calc):
        assert calc.calculateSpeed(100, 80, 0, 5, 120) == 120

    def test_round_zero_returns_exact_value(self, calc):
        # sqrt((150+80)*300 / 11.8) ≈ 76.47
        expected = np.sqrt(230 * 300 / 11.8)
        assert calc.calculateSpeed(150, 80, 1/300, 0, 120) == pytest.approx(expected, rel=1e-9)

    def test_round_step_truncates_down(self, calc):
        # 76.47 → truncated to 75 with step=5
        assert calc.calculateSpeed(150, 80, 1/300, 5, 120) == 75

    def test_zero_d_plus_i_returns_zero(self, calc):
        assert calc.calculateSpeed(0, 0, 1/300, 5, 120) == 0

    def test_consistent_with_cant_def(self, calc):
        # If I = calculateCantDef(v, D, kappa), then calculateSpeed(D, I, kappa, 0) ≈ v
        v, D, kappa = 80, 100, 1/300
        I = calc.calculateCantDef(v, D, kappa)
        assert calc.calculateSpeed(D, I, kappa, 0, v) == pytest.approx(v, rel=1e-9)

    @pytest.mark.parametrize("D,I,kappa,step,expected", [
        # sqrt((100+80)*300/11.8) = 67.65 → 65
        (100,  80, 1/300, 5, 65),
        # sqrt((150+150)*300/11.8) = 87.33 → 85
        (150, 150, 1/300, 5, 85),
        # sqrt((80+40)*500/11.8) = 71.31 → 70
        ( 80,  40, 1/500, 5, 70),
        # sqrt((120+60)*400/11.8) = 78.15 → 75
        (120,  60, 1/400, 5, 75),
    ])
    def test_parametrized(self, calc, D, I, kappa, step, expected):
        assert calc.calculateSpeed(D, I, kappa, step, 120) == expected


# ---------------------------------------------------------------------------
# calculateCantN  —  dD_max = L[m]*1000 / max(n[0]*v, n[1])
# ---------------------------------------------------------------------------

class TestCalculateCantN:

    def test_zero_speed_returns_zero(self, calc):
        assert calc.calculateCantN(0, np.array([10, 800]), 100) == 0

    def test_zero_n_coeff_returns_zero(self, calc):
        assert calc.calculateCantN(120, np.array([0, 800]), 100) == 0

    def test_proportional_limit_governs(self, calc):
        # v=120: max(10*120, 800) = max(1200, 800) = 1200 → dD = 100 000/1200 ≈ 83.33
        assert calc.calculateCantN(120, np.array([10, 800]), 100) == pytest.approx(100_000 / 1200, rel=1e-9)

    def test_absolute_limit_governs(self, calc):
        # v=60: max(10*60, 800) = max(600, 800) = 800 → dD = 100 000/800 = 125
        assert calc.calculateCantN(60, np.array([10, 800]), 100) == pytest.approx(125.0, rel=1e-9)

    def test_boundary_equal_limits(self, calc):
        # v=80: max(10*80, 800) = 800 (both equal) → dD = 100 000/800 = 125
        assert calc.calculateCantN(80, np.array([10, 800]), 100) == pytest.approx(125.0, rel=1e-9)

    def test_scales_with_length(self, calc):
        # dD should be proportional to length
        dD_100 = calc.calculateCantN(120, np.array([10, 800]), 100)
        dD_200 = calc.calculateCantN(120, np.array([10, 800]), 200)
        assert dD_200 == pytest.approx(2 * dD_100, rel=1e-9)


# ---------------------------------------------------------------------------
# calculateCantDefNi  —  dI_max = L[m]*1000 / (nI[0] * v)
# ---------------------------------------------------------------------------

class TestCalculateCantDefNi:

    def test_zero_speed_returns_zero(self, calc):
        assert calc.calculateCantDefNi(0, np.array([4]), 100) == 0

    def test_zero_ni_coeff_scalar_returns_zero(self, calc):
        assert calc.calculateCantDefNi(120, 0, 100) == 0

    def test_zero_ni_coeff_array_returns_zero(self, calc):
        assert calc.calculateCantDefNi(120, np.array([0]), 100) == 0

    def test_normal(self, calc):
        # dI = 100*1000 / (4*120) = 100 000/480 ≈ 208.33
        assert calc.calculateCantDefNi(120, np.array([4]), 100) == pytest.approx(100_000 / 480, rel=1e-9)

    def test_stricter_ni_gives_smaller_di(self, calc):
        # Higher nI coefficient → less allowed change
        dI_strict = calc.calculateCantDefNi(120, np.array([10]), 100)
        dI_lenient = calc.calculateCantDefNi(120, np.array([4]),  100)
        assert dI_strict < dI_lenient

    def test_scales_with_length(self, calc):
        dI_50  = calc.calculateCantDefNi(120, np.array([4]), 50)
        dI_100 = calc.calculateCantDefNi(120, np.array([4]), 100)
        assert dI_100 == pytest.approx(2 * dI_50, rel=1e-9)


# ---------------------------------------------------------------------------
# calculateN  —  n = L[m]*1000 / (D[mm] * v[km/h])
# ---------------------------------------------------------------------------

class TestCalculateN:

    def test_zero_cant_returns_inf(self, calc):
        assert np.isinf(calc.calculateN(120, 100, 0))

    def test_zero_speed_returns_zero(self, calc):
        assert calc.calculateN(0, 100, 100) == 0

    def test_normal(self, calc):
        # n = 100*1000 / (100*120) = 8.333...
        assert calc.calculateN(120, 100, 100) == pytest.approx(100_000 / 12_000, rel=1e-9)

    def test_larger_cant_gives_smaller_n(self, calc):
        # Larger D (more cant change) with same length → smaller n (worse)
        # n = L*1000 / (D*v): D=50 → 100000/6000=16.67; D=100 → 100000/12000=8.33
        n_small_D = calc.calculateN(120, 100, 50)
        n_large_D = calc.calculateN(120, 100, 100)
        assert n_small_D > n_large_D

    def test_longer_spiral_gives_larger_n(self, calc):
        # Longer spiral with same D → larger n (better)
        # n = L*1000 / (D*v): L=50 → 50000/12000=4.17; L=200 → 200000/12000=16.67
        n_short = calc.calculateN(120, 50,  100)
        n_long  = calc.calculateN(120, 200, 100)
        assert n_long > n_short


# ---------------------------------------------------------------------------
# calculateNi  —  nI = L[m]*1000 / (I[mm] * v[km/h])
# ---------------------------------------------------------------------------

class TestCalculateNi:

    def test_zero_cant_def_returns_inf(self, calc):
        assert np.isinf(calc.calculateNi(120, 100, 0))

    def test_zero_speed_returns_zero(self, calc):
        assert calc.calculateNi(0, 100, 80) == 0

    def test_normal(self, calc):
        # nI = 100*1000 / (80*120) = 10.417
        assert calc.calculateNi(120, 100, 80) == pytest.approx(100_000 / 9_600, rel=1e-9)

    def test_larger_delta_i_gives_smaller_ni(self, calc):
        nI_small = calc.calculateNi(120, 100, 40)
        nI_large = calc.calculateNi(120, 100, 80)
        assert nI_small > nI_large

    def test_longer_spiral_gives_larger_ni(self, calc):
        nI_short = calc.calculateNi(120, 50,  80)
        nI_long  = calc.calculateNi(120, 200, 80)
        assert nI_long > nI_short


# ---------------------------------------------------------------------------
# calculateSpeedCant  —  v_max = L[m]*1000 / (dD[mm] * n)
# ---------------------------------------------------------------------------

class TestCalculateSpeedCant:

    def test_zero_n_coeff_returns_zero(self, calc):
        assert calc.calculateSpeedCant(100, 50, np.array([0, 800])) == 0

    def test_zero_dd_returns_inf(self, calc):
        assert np.isinf(calc.calculateSpeedCant(100, 0, np.array([10, 800])))

    def test_normal(self, calc):
        # v = 100*1000 / (50*10) = 200 km/h
        assert calc.calculateSpeedCant(100, 50, np.array([10, 800])) == pytest.approx(200.0, rel=1e-9)

    def test_shorter_spiral_gives_lower_cant_speed(self, calc):
        v_short = calc.calculateSpeedCant(50,  50, np.array([10, 800]))
        v_long  = calc.calculateSpeedCant(100, 50, np.array([10, 800]))
        assert v_short < v_long

    def test_larger_dd_gives_lower_cant_speed(self, calc):
        v_small_dd = calc.calculateSpeedCant(100, 25,  np.array([10, 800]))
        v_large_dd = calc.calculateSpeedCant(100, 125, np.array([10, 800]))
        assert v_large_dd < v_small_dd

    def test_inverse_of_calculate_cant_n(self, calc):
        # cantSpeed computed from dD_max should equal the vInit used to compute dD_max
        v, n, L = 120, np.array([10, 1200]), 100
        dD_max = calc.calculateCantN(v, n, L)
        cant_speed = calc.calculateSpeedCant(L, dD_max, n)
        # cantSpeed = L*1000 / (dD_max * n[0]) = L*1000 / ((L*1000/max(n[0]*v, n[1])) * n[0])
        # When proportional limit governs (n[0]*v >= n[1]): cantSpeed = v
        assert cant_speed == pytest.approx(v, rel=1e-9)


# ---------------------------------------------------------------------------
# geometryMaxD  —  maxD = floor((R - 50) / 1.5),  R = 1/|kappa|
# ---------------------------------------------------------------------------

class TestGeometryMaxD:

    def test_zero_kappa_returns_zero(self, calc):
        assert calc.geometryMaxD(0) == 0

    def test_r300(self, calc):
        # floor((300-50)/1.5) = floor(166.67) = 166
        assert calc.geometryMaxD(1/300) == 166

    def test_r500(self, calc):
        # floor((500-50)/1.5) = floor(300) = 300
        assert calc.geometryMaxD(1/500) == 300

    def test_r200(self, calc):
        # floor((200-50)/1.5) = floor(100) = 100
        assert calc.geometryMaxD(1/200) == 100

    def test_r1000(self, calc):
        # floor((1000-50)/1.5) = floor(633.33) = 633
        assert calc.geometryMaxD(1/1000) == 633

    def test_negative_kappa(self, calc):
        # Left-hand curve — uses |kappa|, same result
        assert calc.geometryMaxD(-1/300) == calc.geometryMaxD(1/300)

    def test_larger_radius_gives_larger_max_d(self, calc):
        assert calc.geometryMaxD(1/500) > calc.geometryMaxD(1/300)


class TestGeometryMaxDDisabled:

    def test_disabled_returns_inf_for_nonzero_kappa(self, calc):
        calc.isGeometryMaxDDisabled = True
        assert calc.geometryMaxD(1/300) == np.inf

    def test_disabled_zero_kappa_still_returns_zero(self, calc):
        calc.isGeometryMaxDDisabled = True
        assert calc.geometryMaxD(0) == 0

    def test_default_is_enabled(self, calc):
        # No isGeometryMaxDDisabled attribute set -> behaves as before (getattr guard)
        assert calc.geometryMaxD(1/300) == 166


# ---------------------------------------------------------------------------
# balanceInflectionCants — opt-in D1/D2 = L1/L2 ramp balancing at reverse-curve inflections
# ---------------------------------------------------------------------------

class TestBalanceInflectionCants:
    # Synthetic S-curve: Line, Spiral(L1=60,+), Curve1, Spiral(L1=60,+), Spiral(L2=40,-), Curve2, Spiral(L2=40,-), Line
    # Indices:            0-1   2-3           4-5     6-7           8-9           10-11   12-13         14-15

    def buildCalc(self):
        from geometry_engine import GeometryCalculator
        calcObj = GeometryCalculator({"settingsData": {}, "LandXML": {}})
        calcObj.stationsNew = np.array([0.0, 0.100, 0.100, 0.160, 0.160, 0.200, 0.200, 0.260,
                                         0.260, 0.300, 0.300, 0.340, 0.340, 0.380, 0.380, 0.480])
        calcObj.geometryType = np.array(["Line", "Line", "Spiral", "Spiral", "Curve", "Curve", "Spiral", "Spiral",
                                          "Spiral", "Spiral", "Curve", "Curve", "Spiral", "Spiral", "Line", "Line"])
        calcObj.curvSign = np.array([1, 1, 1, 1, 1, 1, 1, 1, -1, -1, -1, -1, -1, -1, 1, 1], dtype=float)
        calcObj.cantNew = np.array([0.0, 0.0, 0.0, 80.0, 120.0, 120.0, 120.0, 40.0,
                                     -40.0, -60.0, -60.0, -60.0, -80.0, 0.0, 0.0, 0.0])
        return calcObj

    def test_enforces_cant_ratio_matching_spiral_lengths(self):
        calcObj = self.buildCalc()
        calcObj.balanceInflectionCants()
        # L1=60 (idx6-7 span), L2=40 (idx8-9 span); D1*L2=120*40=4800 > D2*L1=60*60=3600 -> D1 reduced
        assert calcObj.cantNew[6] == pytest.approx(90.0)
        assert calcObj.cantNew[9] == pytest.approx(-60.0)

    def test_zero_cant_exactly_at_inflection(self):
        calcObj = self.buildCalc()
        calcObj.balanceInflectionCants()
        assert calcObj.cantNew[7] == 0.0
        assert calcObj.cantNew[8] == 0.0

    def test_cant_gradient_continuous_across_inflection(self):
        calcObj = self.buildCalc()
        calcObj.balanceInflectionCants()
        L1, L2 = 60.0, 40.0
        gradientEntry = abs(calcObj.cantNew[6]) / L1
        gradientExit = abs(calcObj.cantNew[9]) / L2
        assert gradientEntry == pytest.approx(gradientExit)

    def test_never_increases_the_steeper_ramp(self):
        calcObj = self.buildCalc()
        originalD1 = abs(calcObj.cantNew[6])
        calcObj.balanceInflectionCants()
        assert abs(calcObj.cantNew[6]) <= originalD1

    def test_propagates_into_adjacent_arcs(self):
        calcObj = self.buildCalc()
        calcObj.balanceInflectionCants()
        assert calcObj.cantNew[5] == pytest.approx(calcObj.cantNew[6])
        assert calcObj.cantNew[4] == pytest.approx(calcObj.cantNew[5])
        assert calcObj.cantNew[10] == pytest.approx(calcObj.cantNew[9])
        assert calcObj.cantNew[11] == pytest.approx(calcObj.cantNew[10])

    def test_never_changes_stations(self):
        calcObj = self.buildCalc()
        stationsBefore = calcObj.stationsNew.copy()
        calcObj.balanceInflectionCants()
        assert np.array_equal(calcObj.stationsNew, stationsBefore)

    def test_same_sign_spirals_are_left_untouched(self):
        calcObj = self.buildCalc()
        calcObj.curvSign[8:14] = 1.0  # no more sign flip -> not a reverse curve
        before = calcObj.cantNew.copy()
        calcObj.balanceInflectionCants()
        assert np.array_equal(calcObj.cantNew, before)


# ---------------------------------------------------------------------------
# getNormLimit
# ---------------------------------------------------------------------------

class TestGetNormLimitI:
    """Limit on cant deficiency I."""

    def test_standard_low_speed(self, calc):
        # Row [0,80,...] : 0 < 50 ≤ 80 → col 2 = 80
        assert calc.getNormLimit("I", 50, "standard")[0] == 80

    def test_standard_boundary_80(self, calc):
        # 0 < 80 ≤ 80 → first row matches → 80
        assert calc.getNormLimit("I", 80, "standard")[0] == 80

    def test_standard_mid_speed(self, calc):
        # Row [80,230,...] : 80 < 120 ≤ 230 → col 2 = 80
        assert calc.getNormLimit("I", 120, "standard")[0] == 80

    def test_standard_high_speed(self, calc):
        # Row [300,360,...] : 300 < 350 ≤ 360 → col 2 = 60
        assert calc.getNormLimit("I", 350, "standard")[0] == 60

    def test_limit_approach(self, calc):
        # Row [80,230,...] col 3 = 100
        assert calc.getNormLimit("I", 120, "limit")[0] == 100

    def test_minmax_approach(self, calc):
        # Row [80,230,...] col 4 = 150
        assert calc.getNormLimit("I", 120, "minmax")[0] == 150


class TestGetNormLimitNLin:
    """Cant ramp slope nLin (returns 2-element array)."""

    def test_standard_returns_two_values(self, calc):
        result = calc.getNormLimit("nLin", 100, "standard")
        assert len(result) == 2

    def test_standard_80_120_range(self, calc):
        # Row [80,120,...,10,800,...] → standard cols 2,3 = [10, 800]
        result = calc.getNormLimit("nLin", 100, "standard")
        assert result[0] == 10
        assert result[1] == 800

    def test_standard_120_160_range(self, calc):
        # Row [120,160,...,10,1200,...] → [10, 1200]
        result = calc.getNormLimit("nLin", 150, "standard")
        assert result[0] == 10
        assert result[1] == 1200

    def test_standard_high_speed_range(self, calc):
        # Row [200,360,...,7,2000,...] → [7, 2000]
        result = calc.getNormLimit("nLin", 250, "standard")
        assert result[0] == 7
        assert result[1] == 2000

    def test_limit_approach(self, calc):
        # Row [80,120,...] cols 4,5 = [7, 560]
        result = calc.getNormLimit("nLin", 100, "limit")
        assert result[0] == 7
        assert result[1] == 560

    def test_minmax_approach(self, calc):
        # Row [80,120,...] cols 6,7 = [6, 480]
        result = calc.getNormLimit("nLin", 100, "minmax")
        assert result[0] == 6
        assert result[1] == 480

    def test_standard_more_lenient_than_limit(self, calc):
        # Higher n coefficient (standard) is stricter than lower (limit)
        n_std   = calc.getNormLimit("nLin", 100, "standard")[0]
        n_limit = calc.getNormLimit("nLin", 100, "limit")[0]
        assert n_std >= n_limit


class TestGetNormLimitNILin:
    """Cant deficiency change nILin."""

    def test_standard_low_speed(self, calc):
        # Row [0,160,...,10,...] → col 2 = 10
        assert calc.getNormLimit("nILin", 100, "standard")[0] == 10

    def test_limit_approach(self, calc):
        # Row [0,160,...,4,...] → col 3 = 4
        assert calc.getNormLimit("nILin", 100, "limit")[0] == 4

    def test_high_speed_range(self, calc):
        # Row [200,360,...,10,...] → col 2 = 10
        assert calc.getNormLimit("nILin", 250, "standard")[0] == 10


class TestGetNormLimitDI:
    """Sudden cant deficiency change dI."""

    def test_standard_at_100(self, calc):
        # Row [0,100,...,50,...]: 0 < 100 ≤ 100 → col 2 = 50
        assert calc.getNormLimit("dI", 100, "standard")[0] == 50

    def test_standard_at_101(self, calc):
        # Row [100,120,...,40,...]: 100 < 101 ≤ 120 → col 2 = 40
        assert calc.getNormLimit("dI", 101, "standard")[0] == 40

    def test_limit_approach(self, calc):
        # Row [0,100,...,85,...] col 3 = 85
        assert calc.getNormLimit("dI", 100, "limit")[0] == 85

    def test_minmax_approach(self, calc):
        # Row [0,100,...,100,...] col 4 = 100
        assert calc.getNormLimit("dI", 100, "minmax")[0] == 100


# ---------------------------------------------------------------------------
# calculateBoundarySpeed  —  v = sqrt(deltaI_lim / (11.8 * dKappa))
# ---------------------------------------------------------------------------

class TestCalculateBoundarySpeed:
    """Speed limit from a sudden deltaI at an L=0 curve-curve boundary.

    Physical argument: cant D is continuous at the boundary (Stage 3),
    so D cancels in the deltaI formula and
        deltaI_physical = 11.8 * v^2 * |kappa2 - kappa1|  <=  deltaI_lim
    gives  v_lim = sqrt(deltaI_lim / (11.8 * dKappa)).
    """

    # Reference case the user asked about: R=270 m and R=470 m, deltaI_lim=50 mm
    #   kappa1 = 1/270 = 0.003704 m^-1
    #   kappa2 = 1/470 = 0.002128 m^-1
    #   dKappa = 0.001576 m^-1
    #   v_lim  = sqrt(50 / (11.8 * 0.001576)) = sqrt(2688.6) ≈ 51.85 km/h

    def test_r270_r470_deltaI50(self, calc):
        dKappa = abs(1/470 - 1/270)
        result = calc.calculateBoundarySpeed(50, dKappa)
        assert result == pytest.approx(np.sqrt(50 / (11.8 * dKappa)), rel=1e-9)
        assert result == pytest.approx(51.85, abs=0.01)

    def test_zero_dkappa_returns_inf(self, calc):
        # Identical radii on both sides - no curvature jump, no constraint
        assert np.isinf(calc.calculateBoundarySpeed(50, 0.0))

    def test_tiny_dkappa_returns_inf(self, calc):
        # Below numerical threshold (1e-10) treated as zero
        assert np.isinf(calc.calculateBoundarySpeed(50, 1e-11))

    def test_zero_deltaI_lim_returns_inf(self, calc):
        # Limit of 0 mm is not a real constraint (would mean v=0 always)
        assert np.isinf(calc.calculateBoundarySpeed(0, abs(1/270 - 1/470)))

    def test_larger_dkappa_gives_lower_speed(self, calc):
        # Sharper curvature change → lower permissible speed
        dKappa_small = abs(1/470 - 1/500)   # small change
        dKappa_large = abs(1/200 - 1/470)   # large change
        assert calc.calculateBoundarySpeed(50, dKappa_large) < calc.calculateBoundarySpeed(50, dKappa_small)

    def test_larger_deltaI_lim_gives_higher_speed(self, calc):
        # More lenient norm → higher permissible speed
        dKappa = abs(1/270 - 1/470)
        assert calc.calculateBoundarySpeed(100, dKappa) > calc.calculateBoundarySpeed(50, dKappa)

    def test_scales_with_sqrt_of_deltaI_lim(self, calc):
        # v ∝ sqrt(deltaI_lim); quadrupling the limit doubles the speed
        dKappa = abs(1/270 - 1/470)
        v50  = calc.calculateBoundarySpeed(50,  dKappa)
        v200 = calc.calculateBoundarySpeed(200, dKappa)
        assert v200 == pytest.approx(v50 * 2, rel=1e-9)

    def test_scales_with_inverse_sqrt_of_dkappa(self, calc):
        # v ∝ 1/sqrt(dKappa); quadrupling dKappa halves the speed
        dKappa = abs(1/270 - 1/470)
        v1 = calc.calculateBoundarySpeed(50, dKappa)
        v2 = calc.calculateBoundarySpeed(50, dKappa * 4)
        assert v2 == pytest.approx(v1 / 2, rel=1e-9)

    @pytest.mark.parametrize("r1,r2,deltaI_lim,approx_kmh", [
        # R1=270, R2=470, deltaI=50 → ≈51.85 km/h
        (270, 470,  50, 51.85),
        # R1=300, R2=500, deltaI=85 → dKappa=1/300-1/500=0.001333, v=sqrt(85/0.01573)=73.51
        (300, 500,  85, 73.51),
        # R1=200, R2=300, deltaI=40 → dKappa=1/200-1/300=0.001667, v=sqrt(40/0.01967)=45.09
        (200, 300,  40, 45.09),
    ])
    def test_parametrized(self, calc, r1, r2, deltaI_lim, approx_kmh):
        dKappa = abs(1/r2 - 1/r1)
        result = calc.calculateBoundarySpeed(deltaI_lim, dKappa)
        assert result == pytest.approx(np.sqrt(deltaI_lim / (11.8 * dKappa)), rel=1e-9)
        assert result == pytest.approx(approx_kmh, abs=0.02)


class TestCalculateCantDefSpeedNI:
    """Speed limit from the nI cant-deficiency change-rate constraint on a spiral.

    Formula: v_lim = length * 1000 / (nI_lim * dI_actual)  [km/h]
    where length is in metres and dI_actual is the physical change of cant deficiency [mm].
    Returns np.inf when nI_lim <= 0 or dI_actual <= 0 (no constraint).
    """

    # Reference: length=100 m, nI_lim=10, dI_actual=50 mm
    #   v = 100*1000 / (10*50) = 200 km/h
    def test_basic_case(self, calc):
        result = calc.calculateCantDefSpeedNI(100, 10, 50)
        assert result == pytest.approx(200.0, rel=1e-9)

    def test_zero_nI_lim_returns_inf(self, calc):
        # Limit of zero means norm is not applicable — no constraint
        assert np.isinf(calc.calculateCantDefSpeedNI(100, 0, 50))

    def test_negative_nI_lim_returns_inf(self, calc):
        assert np.isinf(calc.calculateCantDefSpeedNI(100, -5, 50))

    def test_zero_dI_actual_returns_inf(self, calc):
        # No cant-deficiency change across the spiral — no constraint
        assert np.isinf(calc.calculateCantDefSpeedNI(100, 10, 0))

    def test_proportional_to_length(self, calc):
        # v ∝ length; doubling the spiral length doubles the permissible speed
        v100 = calc.calculateCantDefSpeedNI(100, 10, 50)
        v200 = calc.calculateCantDefSpeedNI(200, 10, 50)
        assert v200 == pytest.approx(v100 * 2, rel=1e-9)

    def test_inverse_proportional_to_nI_lim(self, calc):
        # v ∝ 1/nI_lim; doubling the nI limit halves the permissible speed
        v10 = calc.calculateCantDefSpeedNI(100, 10, 50)
        v20 = calc.calculateCantDefSpeedNI(100, 20, 50)
        assert v20 == pytest.approx(v10 / 2, rel=1e-9)

    def test_inverse_proportional_to_dI_actual(self, calc):
        # v ∝ 1/dI_actual; doubling dI halves the permissible speed
        v50  = calc.calculateCantDefSpeedNI(100, 10, 50)
        v100 = calc.calculateCantDefSpeedNI(100, 10, 100)
        assert v100 == pytest.approx(v50 / 2, rel=1e-9)

    @pytest.mark.parametrize("length,nI_lim,dI_actual,expected_kmh", [
        # length=100 m, nI_lim=10, dI_actual=50 mm → 200 km/h
        (100,  10, 50,  200.0),
        # length=200 m, nI_lim=8,  dI_actual=40 mm → 200*1000/(8*40)=625 km/h
        (200,   8, 40,  625.0),
        # length=50  m, nI_lim=12, dI_actual=30 mm → 50*1000/(12*30)=138.89 km/h
        (50,   12, 30,  138.889),
    ])
    def test_parametrized(self, calc, length, nI_lim, dI_actual, expected_kmh):
        result = calc.calculateCantDefSpeedNI(length, nI_lim, dI_actual)
        assert result == pytest.approx(length * 1000 / (nI_lim * dI_actual), rel=1e-9)
        assert result == pytest.approx(expected_kmh, abs=0.01)


class TestCalculateCantDefSpeedDeltaI:
    """Speed limit from the virtual deltaI constraint on a spiral.

    Formula: v_deltaI = sqrt((dD_actual + deltaI_lim) / (11.8 * dKappa))  [km/h]
    Treats the spiral as an equivalent L=0 boundary where the cant change dD_actual
    acts as an additional tolerance on top of deltaI_lim.
    Returns np.inf when dKappa <= 1e-10 (straight spiral, no curvature change).
    """

    # Reference: dD=20 mm, deltaI_lim=50 mm, dKappa=|1/198 - 1/1200|
    #   numerator = 20+50 = 70 mm
    #   dKappa = 0.004209... m^-1
    #   v = sqrt(70 / (11.8 * 0.004209)) = sqrt(1411.1) ≈ 37.56 km/h
    def test_basic_case(self, calc):
        dKappa = abs(1/198 - 1/1200)
        result = calc.calculateCantDefSpeedDeltaI(20, 50, dKappa)
        expected = np.sqrt(70 / (11.8 * dKappa))
        assert result == pytest.approx(expected, rel=1e-9)

    def test_zero_dkappa_returns_inf(self, calc):
        # Zero curvature change — no constraint from the virtual-deltaI approach
        assert np.isinf(calc.calculateCantDefSpeedDeltaI(20, 50, 0.0))

    def test_tiny_dkappa_returns_inf(self, calc):
        # Below numerical threshold (1e-10) treated as zero
        assert np.isinf(calc.calculateCantDefSpeedDeltaI(20, 50, 1e-11))

    def test_zero_dD_uses_only_deltaI_lim(self, calc):
        # With dD=0 the formula reduces to sqrt(deltaI_lim / (11.8 * dKappa))
        dKappa = abs(1/270 - 1/470)
        result = calc.calculateCantDefSpeedDeltaI(0, 50, dKappa)
        expected = np.sqrt(50 / (11.8 * dKappa))
        assert result == pytest.approx(expected, rel=1e-9)

    def test_larger_deltaI_lim_gives_higher_speed(self, calc):
        dKappa = abs(1/270 - 1/470)
        assert calc.calculateCantDefSpeedDeltaI(20, 100, dKappa) > calc.calculateCantDefSpeedDeltaI(20, 50, dKappa)

    def test_larger_dD_gives_higher_speed(self, calc):
        # Greater cant change → numerator grows → higher permissible speed
        dKappa = abs(1/270 - 1/470)
        assert calc.calculateCantDefSpeedDeltaI(40, 50, dKappa) > calc.calculateCantDefSpeedDeltaI(20, 50, dKappa)

    def test_larger_dkappa_gives_lower_speed(self, calc):
        dKappa_small = abs(1/470 - 1/500)
        dKappa_large = abs(1/200 - 1/470)
        assert calc.calculateCantDefSpeedDeltaI(20, 50, dKappa_large) < calc.calculateCantDefSpeedDeltaI(20, 50, dKappa_small)

    def test_scales_with_sqrt_of_numerator(self, calc):
        # v ∝ sqrt(dD + deltaI_lim); quadrupling the numerator doubles the speed
        dKappa = abs(1/270 - 1/470)
        v1 = calc.calculateCantDefSpeedDeltaI(0,  50, dKappa)   # numerator=50
        v2 = calc.calculateCantDefSpeedDeltaI(150, 50, dKappa)  # numerator=200 = 4*50
        assert v2 == pytest.approx(v1 * 2, rel=1e-9)

    def test_scales_with_inverse_sqrt_of_dkappa(self, calc):
        # v ∝ 1/sqrt(dKappa); quadrupling dKappa halves the speed
        dKappa = abs(1/270 - 1/470)
        v1 = calc.calculateCantDefSpeedDeltaI(20, 50, dKappa)
        v2 = calc.calculateCantDefSpeedDeltaI(20, 50, dKappa * 4)
        assert v2 == pytest.approx(v1 / 2, rel=1e-9)

    @pytest.mark.parametrize("dD,deltaI_lim,r1,r2,approx_kmh", [
        # dD=20, deltaI=50, R=198→1200: num=70, dKappa=|1/198-1/1200|=0.004218, v≈37.51 km/h
        (20,  50, 198, 1200, 37.51),
        # dD=0,  deltaI=50, R=270→470: reduces to calculateBoundarySpeed → ≈51.85 km/h
        (0,   50, 270,  470, 51.85),
        # dD=30, deltaI=85, R=300→500: num=115, dKappa=1/300-1/500=0.001333, v≈85.49 km/h
        (30,  85, 300,  500, 85.49),
    ])
    def test_parametrized(self, calc, dD, deltaI_lim, r1, r2, approx_kmh):
        dKappa = abs(1/r1 - 1/r2)
        result = calc.calculateCantDefSpeedDeltaI(dD, deltaI_lim, dKappa)
        expected = np.sqrt((dD + deltaI_lim) / (11.8 * dKappa))
        assert result == pytest.approx(expected, rel=1e-9)
        assert result == pytest.approx(approx_kmh, abs=0.02)
