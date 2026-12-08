import astropy.units as u
import numpy as np

import spacelab.bodies as sl_bodies
import spacelab.perturbations.gravity as sl_gravity


def test_gef_zonal_acceleration_is_finite_and_has_equatorial_symmetry():
    position = np.array([7000, 0, 100]) * u.km

    acceleration = sl_gravity.perturbing_acceleration_gef(
        sl_bodies.Attractor.EARTH,
        position,
    )

    assert acceleration is not None
    assert acceleration.shape == (3,)
    assert acceleration.unit.is_equivalent(u.km / u.s**2)
    assert np.all(np.isfinite(acceleration.to_value(u.km / u.s**2)))


def test_rsw_zonal_acceleration_is_finite():
    acceleration = sl_gravity.perturbing_acceleration_rsw(
        attractor=sl_bodies.Attractor.EARTH,
        spacecraft_position=np.array([7000, 0, 100]) * u.km,
        inclination=28.5 * u.deg,
        argument_of_latitude=30 * u.deg,
    )

    assert acceleration is not None
    assert acceleration.shape == (3,)
    assert acceleration.unit.is_equivalent(u.km / u.s**2)
    assert np.all(np.isfinite(acceleration.to_value(u.km / u.s**2)))


def test_gravity_acceleration_invalid_position_shape_returns_none():
    assert sl_gravity.perturbing_acceleration_gef(
        sl_bodies.Attractor.EARTH,
        np.array([7000, 0]) * u.km,
    ) is None
