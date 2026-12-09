import astropy.units as u
import numpy as np
import pytest

import spacelab.bodies as sl_bodies
import spacelab.perturbations.drag as sl_drag

@pytest.mark.parametrize(
    ("position", "velocity", "ballistic_coefficient"),
    [
        pytest.param(np.array([6700, 0]) * u.km, np.array([0, 7.5, 0]) * u.km / u.s, 0.015 * u.m**2 / u.kg, id="position-shape"),
        pytest.param(np.array([6700, 0, 0]) * u.km, np.array([0, 7.5]) * u.km / u.s, 0.015 * u.m**2 / u.kg, id="velocity-shape"),
        pytest.param(np.array([6700, 0, 0]) * u.km, np.array([0, 7.5, 0]) * u.km / u.s, 0.015 * u.kg / u.m**2, id="ballistic-unit"),
    ],
)
def test_drag_acceleration_invalid_inputs_return_none(position, velocity, ballistic_coefficient):
    assert sl_drag.perturbing_acceleration_gef(
        sl_bodies.Attractor.EARTH,
        position,
        velocity,
        ballistic_coefficient,
    ) is None


def test_drag_acceleration_gef_is_finite_and_opposes_relative_velocity():
    position = np.array([6700, 0, 0]) * u.km
    velocity = np.array([0, 7.5, 0]) * u.km / u.s

    acceleration = sl_drag.perturbing_acceleration_gef(
        sl_bodies.Attractor.EARTH,
        position,
        velocity,
        0.015 * u.m**2 / u.kg,
    )

    assert acceleration is not None
    assert acceleration.shape == (3,)
    assert acceleration.unit.is_equivalent(u.km / u.s**2)
    assert np.all(np.isfinite(acceleration.to_value(u.km / u.s**2)))
    assert acceleration[0].to_value(u.km / u.s**2) == 0
    assert acceleration[1].to_value(u.km / u.s**2) < 0


def test_drag_decay():
    """:cite:`walter` EXAMPLE 12.7.4"""
    
    periapsis_altitude: u.Quantity = 249.2 * u.km
    apoapsis_altitude: u.Quantity = 35_907 * u.km
    ballistic_coefficient: u.Quantity = 0.015 * u.m**2 / u.kg
    
    r_p: u.Quantity = periapsis_altitude + sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius
    r_a: u.Quantity = apoapsis_altitude + sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius
    
    t_c: u.Quantity = sl_drag.circularization_time(
        semimajor_axis=(r_p + r_a) / 2,
        eccentricity=(r_a - r_p) / (r_a + r_p) * u.one,
        ballistic_coefficient=ballistic_coefficient)
    
    t_l: u.Quantity = sl_drag.orbit_lifetime(
        semimajor_axis=r_p,
        ballistic_coefficient=ballistic_coefficient)
    
    assert np.isclose(t_c.to_value(u.year), 26.2, atol=1e-1)
    assert np.isclose(t_l.to_value(u.year), 0.02, atol=1e-2)
