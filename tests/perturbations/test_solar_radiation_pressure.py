import astropy.time as time
import astropy.units as u
import numpy as np

import spacelab.bodies as sl_bodies
import spacelab.perturbations.solar_radiation_pressure as sl_srp


def test_srp_acceleration_is_finite():
    acceleration = sl_srp.perturbing_acceleration_rsw(
        attractor=sl_bodies.Attractor.EARTH,
        spacecraft_position=np.array([7000, 0, 0]) * u.km,
        ballistic_coefficient=0.01 * u.m**2 / u.kg,
        inclination=28.5 * u.deg,
        right_ascension_ascending_node=20 * u.deg,
        argument_of_latitude=30 * u.deg,
        timestamp=time.Time("2013-07-25T08:00:00", scale="utc"),
    )

    assert acceleration is not None
    assert acceleration.shape == (3,)
    assert acceleration.unit.is_equivalent(u.km / u.s**2)
    assert np.all(np.isfinite(acceleration.to_value(u.km / u.s**2)))


def test_srp_acceleration_invalid_timestamp_returns_none():
    acceleration = sl_srp.perturbing_acceleration_rsw(
        attractor=sl_bodies.Attractor.EARTH,
        spacecraft_position=np.array([7000, 0, 0]) * u.km,
        ballistic_coefficient=0.01 * u.m**2 / u.kg,
        inclination=28.5 * u.deg,
        right_ascension_ascending_node=20 * u.deg,
        argument_of_latitude=30 * u.deg,
        timestamp="2013-07-25",
    )

    assert acceleration is None
