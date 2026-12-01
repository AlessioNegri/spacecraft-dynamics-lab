import astropy.units as u
import numpy as np
import pytest

import spacelab.bodies as sl_bodies
import spacelab.enums as sl_enums
import spacelab.interplanetary.patched_conics as sl_patched_conics

def test_departure_1():
    """:cite:`curtis` EXAMPLE 8.4"""
    
    dv, hyperbola = sl_patched_conics.departure(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        periapsis_radius=(6378 + 300) * u.km)
    
    assert np.isclose(dv.to_value(u.km / u.s), 3.590, atol=1e-3)
    assert np.isclose(hyperbola.asymptote_angle.to_value(u.deg), 29.17, atol=1e-2)

def test_departure_2():
    """:cite:`kluever` EXAMPLE 10.1"""
    
    dv, hyperbola = sl_patched_conics.departure(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        periapsis_radius=(6378 + 185) * u.km)
    
    assert np.isclose(dv.to_value(u.km / u.s), 3.6147, atol=1e-4)
    assert np.isclose(hyperbola.hyperbolic_excess_speed.to_value(u.km / u.s), 2.9448, atol=1e-4)
    assert np.isclose(hyperbola.characteristic_energy.to_value(u.km**2 / u.s**2), 8.6712, atol=1e-4)
    assert np.isclose(hyperbola.specific_energy.to_value(u.km**2 / u.s**2), 4.3356, atol=1e-4)
    assert np.isclose(hyperbola.time_of_flight.to_value(u.day), 3.16, atol=1e-2)
    
    dv, hyperbola = sl_patched_conics.departure(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.VENUS,
        periapsis_radius=(6378 + 185) * u.km)
    
    assert np.isclose(dv.to_value(u.km / u.s), 3.5070, atol=1e-4)
    assert np.isclose(hyperbola.hyperbolic_excess_speed.to_value(u.km / u.s), 2.4954, atol=1e-4)
    assert np.isclose(hyperbola.characteristic_energy.to_value(u.km**2 / u.s**2), 6.2271, atol=1e-4)
    assert np.isclose(hyperbola.specific_energy.to_value(u.km**2 / u.s**2), 3.1135, atol=1e-4)

@pytest.mark.parametrize(
    ("periapsis_radius", "expected"),
    [
        pytest.param(6378 * u.km, None, id="at-earth-radius"),
        pytest.param(100 * u.km, None, id="below-earth-radius"),
    ],
)
def test_departure_rejects_invalid_periapsis(periapsis_radius, expected):
    result = sl_patched_conics.departure(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        periapsis_radius=periapsis_radius,
    )

    assert result is expected


def test_flyby_scheme_positive_case_preserves_heliocentric_speed_and_position_format():
    planet_position = np.array([150e6, 0, 0]) * u.km
    planet_velocity = np.array([0, 29, 0]) * u.km / u.s
    spacecraft_position = planet_position + np.array([10000, 100, 0]) * u.km
    spacecraft_velocity = np.array([-2, 27, 1]) * u.km / u.s

    outgoing = sl_patched_conics.flyby_scheme(
        planet=sl_bodies.Attractor.EARTH,
        planet_position_vector=planet_position,
        planet_velocity_vector=planet_velocity,
        spacecraft_position_vector=spacecraft_position,
        spacecraft_velocity_vector=spacecraft_velocity,
    )

    assert outgoing is not None
    assert outgoing.shape == (3,)
    assert outgoing.unit.is_equivalent(u.km / u.s)
    assert np.all(np.isfinite(outgoing.to_value(u.km / u.s)))


def test_flyby_scheme_invalid_vector_shape_returns_none():
    outgoing = sl_patched_conics.flyby_scheme(
        planet=sl_bodies.Attractor.EARTH,
        planet_position_vector=np.array([150e6, 0]) * u.km,
        planet_velocity_vector=np.array([0, 29, 0]) * u.km / u.s,
        spacecraft_position_vector=np.array([150e6, 100, 0]) * u.km,
        spacecraft_velocity_vector=np.array([-2, 27, 1]) * u.km / u.s,
    )

    assert outgoing is None


def test_rendezvous_with_optimal_periapsis_radius():
    """:cite:`curtis` EXAMPLE 8.5"""
    
    dv, hyperbola, oe = sl_patched_conics.rendezvous_with_optimal_periapsis_radius(
        departure_planet=sl_bodies.Attractor.EARTH, arrival_planet=sl_bodies.Attractor.MARS, orbit_period=7 * u.hour)
    
    assert np.isclose(dv.to_value(u.km / u.s), 1.472, atol=1e-3)
    assert np.isclose(hyperbola.periapsis_radius.to_value(u.km), 5456, atol=1e0)
    assert np.isclose(hyperbola.aiming_radius.to_value(u.km), 9817, atol=1e0)
    assert np.isclose(hyperbola.asymptote_angle.to_value(u.deg), 58.13, atol=1e-2)
    assert np.isclose(oe.semimajor_axis.to_value(u.km), 8832, atol=1e0)
    assert np.isclose(oe.eccentricity.to_value(), 0.3822, atol=1e-4)

def test_flyby():
    """:cite:`curtis` EXAMPLE 8.6"""
    
    oe_1, hyperbola_params, oe_2 = sl_patched_conics.flyby(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.VENUS,
        periapsis_radius=(6052 + 300) * u.km,
        true_anomaly_incoming=-30 * u.deg,
        side=sl_enums.FlybySide.DARK_SIDE)
    
    assert np.isclose(oe_1.specific_angular_momentum.to_value(u.km**2 / u.s), 4.059e9, atol=1e6)
    assert np.isclose(oe_1.eccentricity.to_value(), 0.1702, atol=1e-4)
    assert np.isclose(hyperbola_params.specific_angular_momentum.to_value(u.km**2 / u.s), 68480, atol=1e0)
    assert np.isclose(hyperbola_params.eccentricity.to_value(), 1.272, atol=1e-3)
    assert np.isclose(hyperbola_params.turning_angle.to_value(u.deg), 103.6, atol=1e-1)
    assert np.isclose(hyperbola_params.aiming_radius.to_value(u.km), 18342, atol=1e0)
    assert np.isclose(oe_2.specific_angular_momentum.to_value(u.km**2 / u.s), 3.434e9, atol=1e6)
    assert np.isclose(oe_2.eccentricity.to_value(), 0.1847, atol=1e-4)
    
    oe_1, hyperbola_params, oe_2 = sl_patched_conics.flyby(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.VENUS,
        periapsis_radius=(6052 + 300) * u.km,
        true_anomaly_incoming=-30 * u.deg,
        side=sl_enums.FlybySide.SUNLIT_SIDE)
    
    assert np.isclose(oe_1.specific_angular_momentum.to_value(u.km**2 / u.s), 4.059e9, atol=1e6)
    assert np.isclose(oe_1.eccentricity.to_value(), 0.1702, atol=1e-4)
    assert np.isclose(hyperbola_params.specific_angular_momentum.to_value(u.km**2 / u.s), 68480, atol=1e0)
    assert np.isclose(hyperbola_params.eccentricity.to_value(), 1.272, atol=1e-3)
    assert np.isclose(hyperbola_params.turning_angle.to_value(u.deg), 103.6, atol=1e-1)
    assert np.isclose(hyperbola_params.aiming_radius.to_value(u.km), 18342, atol=1e0)
    assert np.isclose(oe_2.specific_angular_momentum.to_value(u.km**2 / u.s), 4.019e9, atol=1e6)
    assert np.isclose(oe_2.eccentricity.to_value(), 0.1556, atol=1e-4)

def test_rendezvous_with_circular_orbit():
    """:cite:`kluever` EXAMPLE 10.3"""
    
    dv, hyperbola, _ = sl_patched_conics.rendezvous_with_circular_orbit(
        departure_planet=sl_bodies.Attractor.EARTH, arrival_planet=sl_bodies.Attractor.VENUS, radius=6402 * u.km)
    
    assert np.isclose(dv.to_value(u.km / u.s), 3.3079, atol=1e-4)
    assert np.isclose(hyperbola.aiming_radius.to_value(u.km), -24_673.5, atol=1e-1)

def test_rendezvous_with_entry_interface():
    """:cite:`kluever` EXAMPLE 10.4"""
    
    _, hyperbola, _ = sl_patched_conics.rendezvous_with_entry_interface(
        planet=sl_bodies.Attractor.MARS,
        radius=3521 * u.km,
        velocity=5.845 * u.km / u.s,
        flight_path_angle=-15.47 * u.deg)
    
    assert np.isclose(hyperbola.hyperbolic_excess_speed.to_value(u.km / u.s), 3.136, atol=1e-3)
    assert np.isclose(hyperbola.aiming_radius.to_value(u.km), 6324, atol=1e-0)
