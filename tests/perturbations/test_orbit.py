import astropy.time as time
import astropy.units as u
import numpy as np
import pytest

import spacelab.bodies as sl_bodies
import spacelab.perturbations.orbit as sl_orbit
import spacelab.models.orbital_elements as sl_orbital_elements
import spacelab.models.orbit_parameters as sl_orbit_parameters
import spacelab.models.results as sl_results
import spacelab.n_body_models.conversions as sl_conversions
import spacelab.orbit.representation as sl_representation
import spacelab.orbit.time as sl_time

@pytest.mark.slow
def test_cowell_method_atmospheric_drag():
    """:cite:`curtis` EXAMPLE 12.1"""
    
    drag_coefficient: u.Quantity = 2.2 * u.one
    
    diameter: u.Quantity = 1 * u.m
    
    mass: u.Quantity = 100 * u.kg
    
    ballistic_coefficient: u.Quantity = drag_coefficient * (np.pi * diameter**2 / 4) / mass
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=np.array([5873.40, -658.522, 3007.49]) * u.km,
        velocity=np.array([-2.89641, 4.09401, 6.14446]) * u.km / u.s,
        ballistic_coefficient_drag=ballistic_coefficient)
    
    orbit.choose_perturbations(atmospheric_drag=True)
    
    result: sl_results.ResultOP = orbit.propagate_cowell_for(delta=time.TimeDelta(24 * u.day)) # 108
    
    params: sl_orbit_parameters.OrbitParameters = sl_conversions.cartesian_to_orbit_parameters(
        attractor=sl_bodies.Attractor.EARTH,
        position=np.array([
            result.position_x[-1].to_value(u.km),
            result.position_y[-1].to_value(u.km),
            result.position_z[-1].to_value(u.km)]) * u.km,
        velocity=np.array([
            result.velocity_x[-1].to_value(u.km / u.s),
            result.velocity_y[-1].to_value(u.km / u.s),
            result.velocity_z[-1].to_value(u.km / u.s)]) * u.km / u.s)
    
    R_E: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius
    
    assert np.isclose((params.apoapsis_radius - R_E).to_value(u.km), 850, atol=1e-0)
    
    # altitude: u.Quantity =\
    #     np.sqrt(result.position_x[-1]**2 + result.position_y[-1]**2 + result.position_z[-1]**2) - R_E
    
    # assert np.isclose(altitude.to_value(u.km), 100, atol=1e-0)

def test_orbit_init_validation_and_perturbation_selection():
    orbit = sl_orbit.Orbit()

    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=np.array([7000, 0, 0]) * u.km,
        velocity=np.array([0, 7.5, 0]) * u.km / u.s,
        ballistic_coefficient_drag=0.015 * u.m**2 / u.kg,
        ballistic_coefficient_srp=0.01 * u.m**2 / u.kg,
    )

    assert orbit.ready
    assert orbit.position.shape == (3,)
    assert orbit.velocity.shape == (3,)

    orbit.choose_perturbations(
        atmospheric_drag=True,
        gravitational_perturbation=True,
        solar_radiation_pressure=True,
        lunar_gravity=True,
        solar_gravity=True,
    )

    assert orbit.use_atmospheric_drag
    assert orbit.use_gravitational_perturbation
    assert orbit.use_solar_radiation_pressure
    assert orbit.use_lunar_gravity
    assert orbit.use_solar_gravity


def test_orbit_invalid_initial_state_remains_not_ready():
    orbit = sl_orbit.Orbit()

    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=np.array([7000, 0]) * u.km,
        velocity=np.array([0, 7.5, 0]) * u.km / u.s,
    )

    assert not orbit.ready


def test_orbit_unready_propagations_return_unsuccessful_results():
    orbit = sl_orbit.Orbit()

    cowell = orbit.propagate_cowell_for(time.TimeDelta(60 * u.s))
    encke = orbit.propagate_encke_for(time.TimeDelta(60 * u.s), time.TimeDelta(10 * u.s))
    gauss = orbit.propagate_gauss_for(time.TimeDelta(60 * u.s))

    assert not cowell.success
    assert not encke.success
    assert not gauss.success


def test_cowell_method_gravitational_perturbation():
    """:cite:`kluever` EXAMPLE 5.1"""
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=np.array([-5134.41, 4405.01, 2420.05]) * u.km,
        velocity=np.array([-5.5265, -5.5142, 0.7385]) * u.km / u.s)
    
    orbit.choose_perturbations(gravitational_perturbation=True)
    
    result: sl_results.ResultOP = orbit.propagate_cowell_for(delta=time.TimeDelta(10 * u.hour))
    
    r_f: np.ndarray = np.array([
        result.position_x[-1].to_value(u.km),
        result.position_y[-1].to_value(u.km),
        result.position_z[-1].to_value(u.km)])
    
    v_f: np.ndarray = np.array([
        result.velocity_x[-1].to_value(u.km / u.s),
        result.velocity_y[-1].to_value(u.km / u.s),
        result.velocity_z[-1].to_value(u.km / u.s)])
    
    oe: sl_orbital_elements.OrbitalElements = sl_representation.cartesian_to_keplerian(
        attractor=sl_bodies.Attractor.EARTH, position=r_f * u.km, velocity=v_f * u.km / u.s)
    
    assert np.isclose(oe.semimajor_axis.to_value(u.km), 8059, atol=1e-0)
    assert np.isclose(oe.eccentricity.to_value(), 0.15, atol=1e-2)
    assert np.isclose(oe.inclination.to_value(u.deg), 20, atol=1e-0)
    assert np.isclose(oe.right_ascension_of_ascending_node.to_value(u.deg), 58.25, atol=1e-1)
    assert np.isclose(oe.argument_of_periapsis.to_value(u.deg), 33.25, atol=1e-1)

def test_encke_method_gravitational_perturbation():
    """:cite:`curtis` EXAMPLE 12.2"""
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=np.array([-2384.46, 5729.01, 3050.46]) * u.km,
        velocity=np.array([-7.36138, -2.98997, 1.64354]) * u.km / u.s)
    
    orbit.choose_perturbations(gravitational_perturbation=True)
    
    result: sl_results.ResultOP = orbit.propagate_encke_for(
        delta=time.TimeDelta(48 * u.hour),
        step=time.TimeDelta(((48 * u.hour).to_value(u.s) / 1000) * u.s))
    
    oe_i: sl_orbital_elements.OrbitalElements = result.orbital_elements[0]
    oe_f: sl_orbital_elements.OrbitalElements = result.orbital_elements[-1]
    
    delta_raan: float = (oe_f.right_ascension_of_ascending_node - oe_i.right_ascension_of_ascending_node).to_value(u.deg)
    delta_argp: float = (oe_f.argument_of_periapsis - oe_i.argument_of_periapsis).to_value(u.deg)
    
    draan_dhour: float = delta_raan / 48
    dargp_dhour: float = delta_argp / 48
    
    assert np.isclose(draan_dhour, -0.166, atol=1e-3)
    assert np.isclose(dargp_dhour, 0.263, atol=1e-3)

@pytest.mark.slow
def test_gauss_method_atmospheric_drag():
    """:cite:`kluever` EXAMPLE 5.6"""
    
    oe = sl_orbital_elements.OrbitalElements(
        semimajor_axis=(6378 + 300) * u.km,
        eccentricity=0.000001 * u.one,
        inclination=0.000001 * u.deg)
    
    r_0, v_0 = sl_representation.keplerian_to_cartesian(attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe)
    
    drag_coefficient: u.Quantity = 2 * u.one
    
    area: u.Quantity = 367 * u.m**2
    
    mass: u.Quantity = 90_000 * u.kg
    
    ballistic_coefficient: u.Quantity = drag_coefficient * area / mass
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=r_0,
        velocity=v_0,
        ballistic_coefficient_drag=ballistic_coefficient)
    
    orbit.choose_perturbations(atmospheric_drag=True)
    
    result: sl_results.ResultOP = orbit.propagate_gauss_for(delta=time.TimeDelta(45 * u.day))
    
    assert np.isclose(result.orbital_elements[-1].semimajor_axis.to_value(u.km), 6378 + 257, atol=1e-0)    

def test_gauss_method_gravitational_perturbation():
    """:cite:`curtis` EXAMPLE 12.6"""
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=np.array([-2384.46, 5729.01, 3050.46]) * u.km,
        velocity=np.array([-7.36138, -2.98997, 1.64354]) * u.km / u.s)
    
    orbit.choose_perturbations(gravitational_perturbation=True)
    
    result: sl_results.ResultOP = orbit.propagate_gauss_for(delta=time.TimeDelta(48 * u.hour))
    
    oe_i: sl_orbital_elements.OrbitalElements = result.orbital_elements[0]
    oe_f: sl_orbital_elements.OrbitalElements = result.orbital_elements[-1]
    
    delta_raan: float = (oe_f.right_ascension_of_ascending_node - oe_i.right_ascension_of_ascending_node).to_value(u.deg)
    delta_argp: float = (oe_f.argument_of_periapsis - oe_i.argument_of_periapsis).to_value(u.deg)
    
    draan_dhour: float = delta_raan / 48
    dargp_dhour: float = delta_argp / 48
    
    assert np.isclose(draan_dhour, -0.172, atol=1e-3)
    assert np.isclose(dargp_dhour, 0.282, atol=1e-3)

@pytest.mark.slow
def test_gauss_method_solar_radiation_pressure():
    """:cite:`curtis` EXAMPLE 12.9"""
    
    oe_0 = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=63383.4 * u.km**2 / u.s,
        eccentricity=0.025422 * u.one,
        inclination=88.3924 * u.deg,
        right_ascension_of_ascending_node=45.3812 * u.deg,
        argument_of_periapsis=227.493 * u.deg,
        true_anomaly=343.427 * u.deg)
    
    r_0, v_0 = sl_representation.keplerian_to_cartesian(attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe_0)
    
    radiation_pressure_coefficient: u.Quantity = 2 * u.one
    
    frontal_area: u.Quantity = 200 * u.m**2
    
    mass: u.Quantity = 100 * u.kg
    
    B: u.Quantity = radiation_pressure_coefficient * frontal_area / mass
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=r_0,
        velocity=v_0,
        timestamp=sl_time.julian_day_2_timestamp(julian_day=2_438_400.5),
        ballistic_coefficient_srp=B)
    
    orbit.choose_perturbations(solar_radiation_pressure=True)
    
    result: sl_results.ResultOP = orbit.propagate_gauss_for(delta=time.TimeDelta(200 * u.day))
    
    oe_i: sl_orbital_elements.OrbitalElements = result.orbital_elements[0]
    oe_f: sl_orbital_elements.OrbitalElements = result.orbital_elements[-1]
    
    delta_raan: float = (oe_f.right_ascension_of_ascending_node - oe_i.right_ascension_of_ascending_node).to_value(u.deg)
    delta_argp: float = (oe_f.argument_of_periapsis - oe_i.argument_of_periapsis).to_value(u.deg)
    
    assert np.isclose(delta_raan, -0.035, atol=1e-3)
    assert np.isclose(delta_argp, -84.25, atol=1e-2)

def test_gauss_method_lunar_gravity():
    """:cite:`curtis` EXAMPLE 12.11"""
    
    oe_0_LEO = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=51_591.1 * u.km**2 / u.s,
        semimajor_axis=6678.126 * u.km,
        eccentricity=0.01 * u.one,
        inclination=28.5 * u.deg)
    
    oe_0_HEO = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=69084.1 * u.km**2 / u.s,
        semimajor_axis=26553.4 * u.km,
        eccentricity=0.741 * u.one,
        inclination=63.4 * u.deg,
        argument_of_periapsis=270 * u.deg)
    
    oe_0_GEO = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=129_640 * u.km**2 / u.s,
        semimajor_axis=42_164 * u.km,
        eccentricity=0.0001 * u.one,
        inclination=1 * u.deg)
    
    r_0, v_0 =\
        sl_representation.keplerian_to_cartesian(attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe_0_LEO)
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=r_0,
        velocity=v_0,
        timestamp=sl_time.julian_day_2_timestamp(julian_day=2_454_283.0))
    
    orbit.choose_perturbations(lunar_gravity=True)
    
    result: sl_results.ResultOP = orbit.propagate_gauss_for(delta=time.TimeDelta(60 * u.day))
    
    oe_i: sl_orbital_elements.OrbitalElements = result.orbital_elements[0]
    oe_f: sl_orbital_elements.OrbitalElements = result.orbital_elements[-1]
    
    delta_raan: float = (oe_f.right_ascension_of_ascending_node - oe_i.right_ascension_of_ascending_node).to_value(u.deg)
    delta_argp: float = (oe_f.argument_of_periapsis - oe_i.argument_of_periapsis).to_value(u.deg)
    
    # * LEO
    assert np.isclose(delta_raan, -0.00022, atol=1e-5)
    assert np.isclose(delta_argp, 0.015, atol=1e-3)
    # * HEO
    # assert np.isclose(delta_raan, -0.045, atol=1e-3)
    # assert np.isclose(delta_argp, 0.15, atol=1e-2)
    # * GEO
    # assert np.isclose(delta_raan, 6.0, atol=1e-1)
    # assert np.isclose(delta_argp, 10.0, atol=1e-1)

@pytest.mark.slow
def test_gauss_method_solar_gravity():
    """:cite:`curtis` EXAMPLE 12.12"""
    
    oe_0_LEO = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=51_591.1 * u.km**2 / u.s,
        semimajor_axis=6678.126 * u.km,
        eccentricity=0.01 * u.one,
        inclination=28.5 * u.deg)
    
    oe_0_HEO = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=69084.1 * u.km**2 / u.s,
        semimajor_axis=26553.4 * u.km,
        eccentricity=0.741 * u.one,
        inclination=63.4 * u.deg,
        argument_of_periapsis=270 * u.deg)
    
    oe_0_GEO = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=129_640 * u.km**2 / u.s,
        semimajor_axis=42_164 * u.km,
        eccentricity=0.0001 * u.one,
        inclination=1 * u.deg)
    
    r_0, v_0 =\
        sl_representation.keplerian_to_cartesian(attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe_0_LEO)
    
    orbit = sl_orbit.Orbit()
    
    orbit.init(
        attractor=sl_bodies.Attractor.EARTH,
        position=r_0,
        velocity=v_0,
        timestamp=sl_time.julian_day_2_timestamp(julian_day=2_454_283.0))
    
    orbit.choose_perturbations(solar_gravity=True)
    
    result: sl_results.ResultOP = orbit.propagate_gauss_for(delta=time.TimeDelta(200 * u.day))
    
    oe_i: sl_orbital_elements.OrbitalElements = result.orbital_elements[0]
    oe_f: sl_orbital_elements.OrbitalElements = result.orbital_elements[-1]
    
    delta_raan: float = (oe_f.right_ascension_of_ascending_node - oe_i.right_ascension_of_ascending_node).to_value(u.deg)
    delta_argp: float = (oe_f.argument_of_periapsis - oe_i.argument_of_periapsis).to_value(u.deg)
    
    # * LEO
    assert np.isclose(delta_raan, -0.005, atol=1e-3)
    assert np.isclose(delta_argp, 0.025, atol=1e-3)
    # * HEO
    # assert np.isclose(delta_raan, -0.1, atol=1e-1)
    # assert np.isclose(delta_argp, 0.2, atol=1e-1)
    # * GEO
    # assert np.isclose(delta_raan, 9.0, atol=1e-1)
    # assert np.isclose(delta_argp, -7.0, atol=1e-1)
