import astropy.time as time
import astropy.units as u
import numpy as np

import spacelab.bodies as sl_bodies
import spacelab.interplanetary.transfers as sl_transfers

def test_optimal_transfer():
    """:cite:`curtis` EXAMPLE 8.8 - 8.9"""
    
    result = sl_transfers.optimal_transfer(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        departure_timestamp=time.Time('1996-11-07T00:00:00', format='isot', scale='utc'),
        arrival_timestamp=time.Time('1997-09-12T00:00:00', format='isot', scale='utc'),
        departure_parking_orbit_radius=(sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius + 180 * u.km),
        arrival_orbit_period=48 * u.hour,
        arrival_periapsis_radius=(sl_bodies.BODIES[sl_bodies.Attractor.MARS].equatorial_radius + 300 * u.km))
        
    assert np.isclose(result[0].to_value(u.km / u.s), 3.674, atol=1e-3)
    assert np.isclose(result[1].to_value(u.km / u.s), 0.9400, atol=1e-4)

def test_optimal_transfer_rejects_nonpositive_arrival_period():
    result = sl_transfers.optimal_transfer(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        departure_timestamp=time.Time("1996-11-07", scale="utc"),
        arrival_timestamp=time.Time("1997-09-12", scale="utc"),
        departure_parking_orbit_radius=7000 * u.km,
        arrival_periapsis_radius=4000 * u.km,
        arrival_orbit_period=0 * u.s,
    )

    assert result is None


def test_optimal_transfer_rejects_undersized_departure_orbit():
    earth_radius = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius
    result = sl_transfers.optimal_transfer(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        departure_timestamp=time.Time("1996-11-07", scale="utc"),
        arrival_timestamp=time.Time("1997-09-12", scale="utc"),
        departure_parking_orbit_radius=earth_radius,
        arrival_periapsis_radius=4000 * u.km,
        arrival_orbit_period=48 * u.hour,
    )

    assert result is None


def test_non_hohmann_transfer_rejects_nonpositive_excess_velocity():
    result = sl_transfers.non_hohmann_transfer(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        hyperbolic_excess_velocity=0 * u.km / u.s,
    )

    assert result is None


def test_non_hohmann_transfer():
    """:cite:`walter` EXAMPLE 9.3.2"""
    
    tof, ta, tof_approx, ta_approx = sl_transfers.non_hohmann_transfer(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS,
        hyperbolic_excess_velocity=2.944696 * u.km / u.s)
    
    assert np.isclose(tof.to_value(u.day), 258.8, atol=1e-1)
    assert np.isclose(ta.to_value(u.deg), 180.0, atol=1e-1)
    assert np.isclose(tof_approx.to_value(u.day), 258.8, atol=1e-1)
    assert np.isclose(ta_approx.to_value(u.deg), 180.0, atol=1e-1)
