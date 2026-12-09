import astropy.time as time
import astropy.units as u
import numpy as np

import spacelab.bodies as sl_bodies
import spacelab.models.environment as sl_environment

def test_sun_position():
    """:cite:`curtis` EXAMPLE 12.7"""
    
    r_sun, lambda_, epsilon =\
        sl_environment.sun_position(timestamp=time.Time('2013-07-25T08:00:00', format='isot', scale='utc'))
    
    assert np.isclose(lambda_.to_value(u.deg), 122.549, atol=1e-3)
    assert np.isclose(epsilon.to_value(u.deg), 23.4372, atol=1e-4)
    assert np.isclose(r_sun[0].to_value(u.km), -81_752_385, atol=1e-0)
    assert np.isclose(r_sun[1].to_value(u.km), 117_517_729, atol=1e-0)
    assert np.isclose(r_sun[2].to_value(u.km), 50_944_632, atol=1e-0)

def test_earth_shadow():
    """:cite:`curtis` EXAMPLE 12.8"""
    
    condition: int = sl_environment.earth_shadow(
        spacecraft_position=np.array([2817.899, -14110.473, -7502.672]) * u.km,
        sun_position=np.array([-11_747_041, 139_486_985, 60_472_278]) * u.km)
    
    assert condition == 0

def test_earth_shadow_percentage_boundaries():
    earth_radius = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius

    at_radius = sl_environment.earth_shadow_percentage(
        attractor=sl_bodies.Attractor.EARTH,
        radius=earth_radius,
    )
    high_altitude = sl_environment.earth_shadow_percentage(
        attractor=sl_bodies.Attractor.EARTH,
        radius=42164 * u.km,
    )

    assert at_radius is not None
    assert high_altitude is not None
    assert np.isclose(at_radius.to_value(u.one), 0.5, atol=1e-12)
    assert 0 <= high_altitude.to_value(u.one) <= 1
    assert high_altitude > at_radius


def test_moon_position():
    """:cite:`curtis` EXAMPLE 12.10"""
    
    r_moon: u.Quantity =\
        sl_environment.moon_position(timestamp=time.Time('2013-07-25T08:00:00', format='isot', scale='utc'))
    
    assert np.isclose(r_moon[0].to_value(u.km), 341_381, atol=1e-0)
    assert np.isclose(r_moon[1].to_value(u.km), -138_215, atol=1e-0)
    assert np.isclose(r_moon[2].to_value(u.km), -27_696, atol=1e-0)
