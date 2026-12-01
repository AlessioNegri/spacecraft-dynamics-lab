import astropy.time as time
import astropy.units as u
import numpy as np
import pytest

import spacelab.bodies as sl_bodies
import spacelab.interplanetary.planning as sl_planning

def test_synodic_period_1():
    """:cite:`curtis` EXAMPLE 8.1"""
    
    T_S: u.Quantity = sl_planning.synodic_period(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.MARS)
    
    assert np.isclose(T_S.to_value(u.day), 779.9, atol=1e-1)
    assert np.isclose(T_S.to_value(u.year), 2.135, atol=1e-1)

def test_synodic_period_2():
    """:cite:`kluever` EXAMPLE 10.2"""
    
    T_S: u.Quantity = sl_planning.synodic_period(
        departure_planet=sl_bodies.Attractor.EARTH,
        arrival_planet=sl_bodies.Attractor.VENUS)
    
    assert np.isclose(T_S.to_value(u.day), 583.9, atol=1e-1)

def test_wait_time_1():
    """:cite:`curtis` EXAMPLE 8.2"""
    
    phi_0, phi_f, t_wait = sl_planning.wait_time(
        departure_planet=sl_bodies.Attractor.EARTH,
                arrival_planet=sl_bodies.Attractor.MARS)
    
    assert np.isclose(phi_0.to_value(u.deg), 44.3, atol=1e-1)
    assert np.isclose(phi_f.to_value(u.rad), -1.3114, atol=1e-4)
    assert np.isclose(t_wait.to_value(u.day), 454.4, atol=1e-1)

def test_wait_time_2():
    """:cite:`kluever` EXAMPLE 10.2"""
    
    phi_0, phi_f, t_wait = sl_planning.wait_time(
        departure_planet=sl_bodies.Attractor.EARTH,
                arrival_planet=sl_bodies.Attractor.VENUS)
    
    assert np.isclose(phi_0.to_value(u.deg), -54.1, atol=1e-1)
    #assert np.isclose(t_wait.to_value(u.day), 454.4, atol=1e-1)

def test_sphere_of_influence():
    """:cite:`curtis` EXAMPLE 8.3"""
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.MERCURY, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 112_191, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.VENUS, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 612_789, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.EARTH, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 918_955, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.MOON, main_attractor=sl_bodies.Attractor.EARTH, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 56_476, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.MARS, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 575_769, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.JUPITER, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 45_402_278, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.SATURN, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 52_789_763, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.URANUS, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 50_921_585, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.NEPTUNE, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 85_130_292, atol=1e0)
    
    soi: u.Quantity = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.PLUTO, main_attractor=sl_bodies.Attractor.SUN, approximation=False)
    
    assert np.isclose(soi.to_value(u.km), 3_145_309, atol=1e0)

@pytest.mark.parametrize(
    ("departure_planet", "arrival_planet"),
    [
        pytest.param("Earth", sl_bodies.Attractor.MARS, id="invalid-departure"),
        pytest.param(sl_bodies.Attractor.EARTH, "Mars", id="invalid-arrival"),
    ],
)
def test_planning_invalid_attractor_returns_none(departure_planet, arrival_planet):
    assert sl_planning.synodic_period(departure_planet, arrival_planet) is None
    assert sl_planning.wait_time(departure_planet, arrival_planet) is None


def test_sphere_of_influence_approximation_and_exact_relation():
    approximate = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.EARTH,
        main_attractor=sl_bodies.Attractor.SUN,
        approximation=True,
    )
    exact = sl_planning.sphere_of_influence(
        body=sl_bodies.Attractor.EARTH,
        main_attractor=sl_bodies.Attractor.SUN,
        approximation=False,
    )

    assert approximate is not None
    assert exact is not None
    assert exact.to_value(u.km) < approximate.to_value(u.km)
    assert exact.to_value(u.km) > 0


def test_ephemeris_invalid_timestamp_returns_none():
    assert sl_planning.ephemeris(sl_bodies.Attractor.EARTH, "2003-08-27") is None


def test_ephemeris():
    """:cite:`curtis` EXAMPLE 8.7"""
    
    timestamp = time.Time('2003-08-27T12:00:00', format='isot', scale='utc')
    
    r_earth, v_earth = sl_planning.ephemeris(planet=sl_bodies.Attractor.EARTH, timestamp=timestamp)
    
    assert np.isclose(r_earth[0].to_value(u.km), 135.59e6, atol=1e4)
    assert np.isclose(r_earth[1].to_value(u.km), -66.803e6, atol=1e3)
    assert np.isclose(r_earth[2].to_value(u.km), +0.00056916e6, atol=1e-2)
    assert np.isclose(v_earth[0].to_value(u.km / u.s), 12.680, atol=1e-3)
    assert np.isclose(v_earth[1].to_value(u.km / u.s), 26.610, atol=1e-3)
    assert np.isclose(v_earth[2].to_value(u.km / u.s), -0.00022672, atol=1e-8)
    
    r_mars, v_mars = sl_planning.ephemeris(planet=sl_bodies.Attractor.MARS, timestamp=timestamp)
    
    assert np.isclose(r_mars[0].to_value(u.km), 185.95e6, atol=1e4)
    assert np.isclose(r_mars[1].to_value(u.km), -89.959e6, atol=1e3)
    assert np.isclose(r_mars[2].to_value(u.km), -6.4534e6, atol=1e-2)
    assert np.isclose(v_mars[0].to_value(u.km / u.s), 11.478, atol=1e-3)
    assert np.isclose(v_mars[1].to_value(u.km / u.s), 23.881, atol=1e-3)
    assert np.isclose(v_mars[2].to_value(u.km / u.s), 0.21828, atol=1e-5)
