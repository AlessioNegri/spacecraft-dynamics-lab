"""
The purpose of an interplanetary mission is for the spacecraft not only to intercept a planet's orbit but also to
rendezvous with the planet when it gets there. Phasing maneuvers are clearly not practical, especially for manned
missions, due to the large periods of the heliocentric orbits.

📖 **References**

- :cite:`curtis`
    - Chapter 8 *Interplanetary Trajectories*
- :cite:`kluever`
    - Chapter 10 *Interplanetary Trajectories*
- :cite:`walter`
    - Chapter 9 *Interplanetary Flight*
"""

import astropy.time as time
import astropy.units as u
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.ephemerides as sl_ephemerides
import spacelab.models.orbital_elements as sl_orbital_elements
import spacelab.orbit.position as sl_position
import spacelab.orbit.representation as sl_representation
import spacelab.orbit.time as sl_time
import spacelab.utils.angle as sl_angle
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

def synodic_period(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor) -> ty.Optional[u.Quantity]:
    """
    Calculates the **Synodic Period** for an interplanetary transfer.

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :return: Synodic period
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    The time required for the phase angle to return to its initial value is called the **synodic period**: it coincides
    with the orbital period of planet 2 relative to planet 1.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.3 *Rendezvous opportunities*
    - :cite:`kluever`
        - Section 10.3 *Phase Angle at Departure*
    - :cite:`walter`
        - Section 9.3 *Transfer Orbits*
        - Section 9.3.1 *Hohmann Transfers*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    departure_period: float = sl_bodies.BODIES[departure_planet].sidereal_orbital_period.to_value(u.s)
    
    arrival_period: float = sl_bodies.BODIES[arrival_planet].sidereal_orbital_period.to_value(u.s)
    
    # ? 1. Mean motions
    
    n_1: float = 2 * np.pi / departure_period
    n_2: float = 2 * np.pi / arrival_period
    
    # ? 2. Synodic period
    
    T_S: float = 2 * np.pi / np.abs(n_2 - n_1)
    
    return T_S * u.s

def wait_time(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculates the **wait time** for an interplanetary transfer.

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :return: [initial phase angle, final phase angle, wait time]
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    It is assumed that the planetary orbits are circular to simplify the calculations.
    
    During the time it takes the spacecraft to fly from orbit 1 to orbit 2, through an angle of :mat:`\\pi` radians,
    planet 2 must move around its circular orbit and end up at a point directly opposite planet 1's position when the
    spacecraft departed.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.3 *Rendezvous opportunities*
    - :cite:`kluever`
        - Section 10.3 *Phase Angle at Departure*
    - :cite:`walter`
        - Section 9.3 *Transfer Orbits*
        - Section 9.3.1 *Hohmann Transfers*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    T_1: float = sl_bodies.BODIES[departure_planet].sidereal_orbital_period.to_value(u.s)
    
    R_1: float = sl_bodies.BODIES[departure_planet].semi_major_axis.to_value(u.km)
    
    R_2: float = sl_bodies.BODIES[arrival_planet].semi_major_axis.to_value(u.km)
    
    departure_period: float = sl_bodies.BODIES[departure_planet].sidereal_orbital_period.to_value(u.s)
    
    arrival_period: float = sl_bodies.BODIES[arrival_planet].sidereal_orbital_period.to_value(u.s)
    
    mu_sun: float = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    # ? 1. Time Of Flight on transfer ellipse of Hohmann transfer between circular orbits
    
    n_1: float = 2 * np.pi / departure_period
    n_2: float = 2 * np.pi / arrival_period
    
    t_12: float = np.pi / np.sqrt(mu_sun) * ((R_1 + R_2) / 2)**(3/2)
    
    # ? 2. Initial phase angle bewteen planets (departure trip)
    
    phi_0: float = np.pi - n_2 * t_12
    
    # ? 3. Final phase angle at planet arrival (departure trip)
    
    phi_f: float = np.pi - n_1 * t_12
    
    # ? 4. Initial phase angle bewteen planets (return trip)
    
    # phi_0_p: float = - phi_f
    
    # ? 5. Wait time (increase N until the time becomes positive)
    
    t_wait: float = -1
    
    N: int = 0
    
    while t_wait < 0:
        
        if n_1 > n_2:
            
            t_wait = (-2 * phi_f - 2 * np.pi * N) / (n_2 - n_1)
        
        else:
            
            t_wait = (-2 * phi_f + 2 * np.pi * N) / (n_2 - n_1)
        
        N += 1
    
    # * Alternative formula (walter)
    
    t_wait_2: float = -1
    
    k: int = 0
    
    syn_period: ty.Optional[u.Quantity] =\
        synodic_period(departure_planet=departure_planet, arrival_planet=arrival_planet)
    
    if syn_period == None: return None
    
    while t_wait_2 < 0:
        
        t_wait_2 = syn_period.to_value(u.s) * (k - np.abs(1 - 2 * t_12 / T_1))
        
        k += 1
    
    return [phi_0 * u.rad, phi_f * u.rad, t_wait * u.s]

def sphere_of_influence(
    body: sl_bodies.Attractor,
    main_attractor: sl_bodies.Attractor,
    approximation: bool = True) -> ty.Optional[u.Quantity]:
    """
    Calculates the **Sphere Of Influence** (*SOI*) of the given body w.r.t. the main attractor.

    :param body: Planet / Moon
    :type body: sl_bodies.Attractor
    :param main_attractor: Main attractor
    :type main_attractor: sl_bodies.Attractor
    :param approximation: Use the approximated formula, defaults to True
    :type approximation: bool, optional
    :return: Sphere Of Influence
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    The *sphere of influence* (*SOI*) is a fictitious boundary for two-body motion about a planet. Within the planet's
    *sphere of influence*, the motion of the spacecraft is determined by its equations of motion relative to the planet.
    Outside of the sphere of influence, the path of the spacecraft is computed relative to the sun.
    
    Laplace defined the SOI boundary using the ratio of the perturbing acceleration and the central-body acceleration.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.4 *Sphere of influence*
    - :cite:`kluever`
        - Section 10.2 *Patched-Conic Method*
        - Section 10.2.1 *Sphere of Influence*
    - :cite:`walter`
        - Section 9.1 *Patched Conics*
        - Section 9.1.1 *Sphere of Influence*
    """
    
    # >>> Validation
    
    # * body
    
    err_msg: str | None = sl_validator.validate_attractor(body)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * main_attractor
    
    err_msg = sl_validator.validate_attractor(main_attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * approximation
    
    err_msg = sl_validator.validate_type("approximation", approximation, bool)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    R: float = sl_bodies.BODIES[body].semi_major_axis.to_value(u.km)
    
    m_body: float = sl_bodies.BODIES[body].mass.to_value(u.kg)
    
    m_main_attractor: float = sl_bodies.BODIES[main_attractor].mass.to_value(u.kg)
    
    if approximation:
        
        # * Consider two points near the edge of the SOI
        
        return R * (m_body / m_main_attractor)**(2/5) * u.km
    
    else:
        
        # * Consider the point on the SOI edge, which lies on the line connecting the planet and the Sun
        
        return R / ((m_body / m_main_attractor)**(-2/5) + 1) * u.km

def ephemeris(planet: sl_bodies.Attractor, timestamp: time.Time) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Evaluates the ephemeris for a given planet and timestamp.

    :param planet: Planet
    :type planet: sl_bodies.Attractor
    :param timestamp: Timestamp
    :type timestamp: time.Time
    :return: [position, velocity] state vector in the Heliocentric Ecliptic Frame (HEF)
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    Determine the state vector of a planet at a given date and time. All angular calculations must be adjusted so
    that they lie in the range 0° - 360° (except for inclination, which must be in the range -90° - 90°).
    
    In order to design realistic interplanetary missions we must be able to determine the state vector of a planet at
    any given time.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.10 *Planetary ephemeris*
    - :cite:`kluever`
        - Section 10.5 *Heliocentric Transfers Using an Accurate Ephemeris*
    """
    
    # >>> Validation
    
    # * planet
    
    err_msg: str | None = sl_validator.validate_attractor(planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * main_attractor
    
    err_msg = sl_validator.validate_time("timestamp", timestamp)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    mu_sun: float = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    # ? 1. Julian day number
    
    JD: ty.Optional[float] = sl_time.timestamp_2_julian_day(timestamp=timestamp)
    
    if JD == None: return None
    
    # ? 2. Number of Julian centuries between J2000 and the given timestamp
    
    T_0: u.Quantity = (JD - sl_time.J2000) / 36_525 * sl_ephemerides.julian_century
    
    # ? 3. Orbital elements
    
    poe, dpoe_dt = sl_ephemerides.EPHEMERIDES[planet]
    
    semi_major_axis: u.Quantity = (poe.semi_major_axis + dpoe_dt.semi_major_axis * T_0)
    
    eccentricity: u.Quantity = poe.eccentricity + dpoe_dt.eccentricity * T_0
    
    inclination: u.Quantity = sl_angle.wrap_angle(
        poe.inclination + dpoe_dt.inclination * T_0, low=-90 * u.deg, high=90 * u.deg)
    
    right_ascension_of_ascending_node: u.Quantity = sl_angle.wrap_angle(
        poe.right_ascension_of_ascending_node + dpoe_dt.right_ascension_of_ascending_node * T_0)
    
    longitude_of_perihelion: u.Quantity = sl_angle.wrap_angle(
        poe.longitude_of_perihelion + dpoe_dt.longitude_of_perihelion * T_0)
    
    mean_longitude: u.Quantity = sl_angle.wrap_angle(poe.mean_longitude + dpoe_dt.mean_longitude * T_0)
    
    # ? 4. Specific angular momentum
    
    h: u.Quantity = np.sqrt(mu_sun * semi_major_axis.to_value(u.km) * (1 - eccentricity.to_value(u.one)**2)) * u.km**2 / u.s
    
    # ? 5. Argument of Perihelion and Mean Anomaly
    
    argument_of_perihelion: u.Quantity = longitude_of_perihelion - right_ascension_of_ascending_node
    
    mean_anomaly: u.Quantity = mean_longitude - longitude_of_perihelion
    
    if mean_anomaly < 0 * u.rad:
        
        mean_anomaly += 2 * np.pi * u.rad
    
    # ? 6. True anomaly
    
    period: u.Quantity = 2 * np.pi * np.sqrt(semi_major_axis.to_value(u.km)**3 / mu_sun) * u.s
    
    t: u.Quantity = mean_anomaly.to(u.rad) * period / (2 * np.pi * u.rad)
    
    ta: u.Quantity = sl_position.elliptical_orbit_true_anomaly(
        time_of_flight=t, period=period, eccentricity=eccentricity)
    
    # ? 7. State vector
    
    oe = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=h,
        semimajor_axis=semi_major_axis,
        eccentricity=eccentricity,
        inclination=inclination,
        right_ascension_of_ascending_node=right_ascension_of_ascending_node,
        argument_of_periapsis=argument_of_perihelion,
        true_anomaly=ta)
    
    r_hef, v_hef = sl_representation.keplerian_to_cartesian(attractor=sl_bodies.Attractor.SUN, orbital_elements=oe) # * HEF
    
    return r_hef, v_hef
