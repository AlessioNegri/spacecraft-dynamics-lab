import astropy.time as time
import astropy.units as u
import numpy as np

import spacelab.bodies as sl_bodies
import spacelab.perturbations.third_body_gravity as sl_third_body


def test_lunar_acceleration_is_finite():
    acceleration = sl_third_body.perturbing_acceleration_rsw(
        attractor=sl_bodies.Attractor.MOON,
        spacecraft_position=np.array([7000, 0, 0]) * u.km,
        spacecraft_velocity=np.array([0, 7.5, 0]) * u.km / u.s,
        timestamp=time.Time("2013-07-25T08:00:00", scale="utc"),
    )

    assert acceleration is not None
    assert acceleration.shape == (3,)
    assert acceleration.unit.is_equivalent(u.km / u.s**2)
    assert np.all(np.isfinite(acceleration.to_value(u.km / u.s**2)))


def test_solar_acceleration_is_finite():
    acceleration = sl_third_body.perturbing_acceleration_rsw(
        attractor=sl_bodies.Attractor.SUN,
        spacecraft_position=np.array([7000, 0, 0]) * u.km,
        spacecraft_velocity=np.array([0, 7.5, 0]) * u.km / u.s,
        timestamp=time.Time("2013-07-25T08:00:00", scale="utc"),
    )

    assert acceleration is not None
    assert acceleration.shape == (3,)
    assert acceleration.unit.is_equivalent(u.km / u.s**2)
    assert np.all(np.isfinite(acceleration.to_value(u.km / u.s**2)))


def test_third_body_rejects_unsupported_attractor():
    acceleration = sl_third_body.perturbing_acceleration_rsw(
        attractor=sl_bodies.Attractor.MARS,
        spacecraft_position=np.array([7000, 0, 0]) * u.km,
        spacecraft_velocity=np.array([0, 7.5, 0]) * u.km / u.s,
        timestamp=time.Time("2013-07-25T08:00:00", scale="utc"),
    )

    assert acceleration is None
