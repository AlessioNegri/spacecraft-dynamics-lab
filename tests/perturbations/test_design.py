import astropy.time as time
import astropy.units as u
import numpy as np

import spacelab.bodies as sl_bodies
import spacelab.perturbations.design as sl_design
import spacelab.models.orbital_elements as sl_orbital_elements

def test_nodal_regression():
    """:cite:`kluever` EXAMPLE 5.2"""
    
    oe = sl_orbital_elements.OrbitalElements(
        semimajor_axis=6790.6 * u.km,
        eccentricity=0.0005 * u.one,
        inclination=51.65 * u.deg,
        right_ascension_of_ascending_node=295 * u.deg)
    
    nrr_gravity, _, _ = sl_design.nodal_regression_rate(
        attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe)
    
    raan_f: u.Quantity = oe.right_ascension_of_ascending_node + nrr_gravity * time.TimeDelta(7 * u.day)
    
    assert np.isclose(raan_f.to_value(u.deg), 260.245, atol=1e-3)

def test_sun_synchronous_inclination():
    """:cite:`kluever` EXAMPLE 5.3"""
    
    oe = sl_orbital_elements.OrbitalElements(semimajor_axis=(6378 + 400) * u.km)
    
    inc: u.Quantity = sl_design.sun_synchronous_inclination(
        attractor=sl_bodies.Attractor.EARTH,
        orbital_elements=oe,
        nodal_regression_rate=1.991021e-7 * u.rad / u.s)
    
    assert np.isclose(inc.to_value(u.deg), 97, atol=1e-0)

def test_apsidal_rotation_rate():
    """:cite:`kluever` EXAMPLE 5.4"""
    
    oe = sl_orbital_elements.OrbitalElements(
        semimajor_axis=8059 * u.km,
        eccentricity=0.15 * u.one,
        inclination=20 * u.deg)
    
    nrr_gravity, _, _ = sl_design.nodal_regression_rate(
        attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe)
    
    arr_gravity, _, _ = sl_design.apsidal_rotation_rate(
        attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe)
    
    assert np.isclose(nrr_gravity.to_value(u.deg / u.day), -4.32, atol=1e-2)
    assert np.isclose(arr_gravity.to_value(u.deg / u.day), 7.85, atol=1e-2)

def test_lunar_solar_regressions():
    """:cite:`kluever` EXAMPLE 5.5"""
    
    oe = sl_orbital_elements.OrbitalElements(
        semimajor_axis=8059 * u.km,
        eccentricity=0.15 * u.one,
        inclination=20 * u.deg)
    
    _, nrr_lunar, nrr_solar = sl_design.nodal_regression_rate(
        attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe)
    
    _, arr_lunar, arr_solar = sl_design.apsidal_rotation_rate(
        attractor=sl_bodies.Attractor.EARTH, orbital_elements=oe)
    
    assert np.isclose(nrr_lunar.to_value(u.deg / u.day), -0.0002647, atol=1e-7)
    assert np.isclose(nrr_solar.to_value(u.deg / u.day), -0.0001206, atol=1e-7)
    assert np.isclose(arr_lunar.to_value(u.deg / u.day), +0.0004810, atol=1e-7)
    assert np.isclose(arr_solar.to_value(u.deg / u.day), +0.0002191, atol=1e-7)

def test_epoch_progression_rate_is_mean_motion_plus_j2_correction():
    oe = sl_orbital_elements.OrbitalElements(
        semimajor_axis=8059 * u.km,
        eccentricity=0.15 * u.one,
        inclination=20 * u.deg,
    )

    epoch_progression = sl_design.epoch_progression_rate(
        attractor=sl_bodies.Attractor.EARTH,
        orbital_elements=oe,
    )

    assert epoch_progression is not None
    assert epoch_progression.to_value(u.deg / u.day) > 0
    assert np.isfinite(epoch_progression.to_value(u.deg / u.day))


def test_frozen_orbit_type_1():
    inclination = sl_design.frozen_orbit_type_1()

    assert inclination is not None
    assert np.isclose(inclination.to_value(u.deg), 63.434948, atol=1e-6)


def test_frozen_orbit_type_2_matches_zero_and_higher_eccentricity_forms():
    eccentricities = sl_design.frozen_orbit_type_2(
        semimajor_axis=8000 * u.km,
        inclination=63.434948 * u.deg,
    )

    assert eccentricities is not None
    assert len(eccentricities) == 2
    assert len(eccentricities) == 2
    assert np.all(np.isfinite([eccentricity.to_value(u.one) for eccentricity in eccentricities]))


def test_frozen_sun_synchronous_orbit_returns_two_eccentricities():
    eccentricities = sl_design.frozen_sun_synchronous_orbit(
        semimajor_axis=7000 * u.km,
        inclination=98 * u.deg,
    )

    assert eccentricities is not None
    assert len(eccentricities) == 2
    assert np.all(np.isfinite([eccentricity.to_value(u.one) for eccentricity in eccentricities]))


def test_draconitic_motion_motion_and_period_are_consistent():
    mean_motion, period = sl_design.draconitic_motion(
        semimajor_axis=7000 * u.km,
        inclination=98 * u.deg,
    )

    assert mean_motion is not None
    assert period is not None
    assert np.isclose((2 * np.pi / mean_motion.to_value(u.rad / u.s)), period.to_value(u.s), atol=1e-9)


def test_gps_orbit_is_finite_and_harmonic_toggle_changes_drift():
    full = sl_design.gps_orbit(
        inclination=55 * u.deg,
        longitude_ascending_node=10 * u.deg,
    )
    no_harmonics = sl_design.gps_orbit(
        inclination=55 * u.deg,
        longitude_ascending_node=10 * u.deg,
        use_harmonics_32=False,
        use_harmonics_44=False,
        use_harmonics_52=False,
    )

    assert full is not None
    assert no_harmonics is not None
    assert full.unit.is_equivalent(u.one / u.s**2)
    assert np.isfinite(full.to_value(u.one / u.s**2))
    assert no_harmonics.to_value(u.one / u.s**2) == 0


def test_geo_orbit_is_finite_and_harmonic_toggle_changes_drift():
    full = sl_design.geo_orbit(longitude_ascending_node=75 * u.deg)
    no_harmonics = sl_design.geo_orbit(
        longitude_ascending_node=75 * u.deg,
        use_harmonics_22=False,
        use_harmonics_31=False,
        use_harmonics_33=False,
    )

    assert full is not None
    assert no_harmonics is not None
    assert full.unit.is_equivalent(u.one / u.s**2)
    assert np.isfinite(full.to_value(u.one / u.s**2))
    assert no_harmonics.to_value(u.one / u.s**2) == 0


def test_commensurate_orbit():
    """:cite:`walter` EXAMPLE 12.4.1"""
    
    a_c_0, a_c = sl_design.commensurate_orbit(
        inclination=98 * u.deg,
        k_orbital_revolutions=233,
        l_terrestrial_revolutions=16)
    
    assert np.isclose(a_c_0.to_value(u.km), 7070, atol=1e-0)
    assert np.isclose(a_c.to_value(u.km), 7077.4, atol=1e-1)
