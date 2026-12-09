"""
This module contains typical transfer maneuvers for interplanetary trips.

📖 **References**

- :cite:`curtis`
    - Chapter 8 *Interplanetary Trajectories*
- :cite:`walter`
    - Chapter 
"""

import astropy.time as time
import astropy.units as u
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.interplanetary.planning as sl_planning
import spacelab.orbit.determination as sl_determination
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

# * curtis

def optimal_transfer(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor,
    departure_timestamp: time.Time,
    arrival_timestamp: time.Time,
    departure_parking_orbit_radius: u.Quantity,
    arrival_periapsis_radius: u.Quantity,
    arrival_orbit_period: u.Quantity) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Optimal transfer with Lambert arc.

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :param departure_timestamp: Departure timestamp
    :type departure_timestamp: time.Time
    :param arrival_timestamp: Arrival timestamp
    :type arrival_timestamp: time.Time
    :param departure_parking_orbit_radius: Departure parking orbit radius
    :type departure_parking_orbit_radius: u.Quantity
    :param arrival_periapsis_radius: Arrival periapse radius
    :type arrival_periapsis_radius: u.Quantity
    :param arrival_orbit_period: Arrival orbit period
    :type arrival_orbit_period: u.Quantity
    :return: [departure delta v, arrival delta v, departure infinite velocity, arrival infinite velocity]
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    Given the departure and arrival dates (and, therefore, the time of flight), determine the trajectory for a
    mission from planet 1 to planet 2.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.11 *Non-Hohmann interplanetary trajectories*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * departure_timestamp
    
    err_msg = sl_validator.validate_time("departure_timestamp", departure_timestamp)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_timestamp
    
    err_msg = sl_validator.validate_time("arrival_timestamp", arrival_timestamp)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * departure_parking_orbit_radius
    
    err_msg = sl_validator.validate_quantity("departure_parking_orbit_radius", departure_parking_orbit_radius, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if departure_parking_orbit_radius <= sl_bodies.BODIES[departure_planet].equatorial_radius:
        
        sl_logger.logger.warning("'departure_parking_orbit_radius' must be greater than planetary radius")
        
        return None
    
    # * arrival_periapsis_radius
    
    err_msg = sl_validator.validate_quantity("arrival_periapsis_radius", arrival_periapsis_radius, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if arrival_periapsis_radius < sl_bodies.BODIES[arrival_planet].equatorial_radius:
        
        sl_logger.logger.warning("'arrival_periapsis_radius' must be greater or equal than planetary radius")
        
        return None
    
    # * arrival_orbit_period
    
    err_msg = sl_validator.validate_quantity("arrival_orbit_period", arrival_orbit_period, u.s)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if arrival_orbit_period <= 0 * u.s:
        
        sl_logger.logger.warning("'arrival_orbit_period' must be positive")
        
        return None
    
    # >>> Algorithm
    
    time_of_flight: time.TimeDelta = (arrival_timestamp - departure_timestamp)
    
    r_p_departure: float = departure_parking_orbit_radius.to_value(u.km)
    
    period_arrival: float = arrival_orbit_period.to_value(u.s)
    
    r_p_arrival: float = arrival_periapsis_radius.to_value(u.km)
    
    mu_departure: float = sl_bodies.BODIES[departure_planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    mu_arrival: float = sl_bodies.BODIES[arrival_planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    # ? 1. Planetary ephemeris
    
    temp_1: ty.Optional[ty.List] = sl_planning.ephemeris(planet=departure_planet, timestamp=departure_timestamp)
    
    if temp_1 == None: return None
    
    R_1, V_1 = temp_1
    
    temp_2 = sl_planning.ephemeris(planet=arrival_planet, timestamp=arrival_timestamp)
    
    if temp_2 == None: return None
    
    R_2, V_2 = temp_2
    
    # ? 2. Lambert problem
    
    V_D_v, V_A_v, _, _ = sl_determination.lambert( # NOSONAR python:S117
        attractor=sl_bodies.Attractor.SUN, departure_position=R_1, arrival_position=R_2, delta_time=time_of_flight)
    
    # >>> 3. Hyperbolic excess velocities
    
    v_inf_D: np.ndarray = (V_D_v - V_1).to_value(u.km / u.s) # NOSONAR python:S117
    v_inf_A: np.ndarray = (V_A_v - V_2).to_value(u.km / u.s) # NOSONAR python:S117
    
    # ? 4. Departure hyperbola
    
    v_p_D: float = np.sqrt(np.linalg.norm(v_inf_D)**2 + 2 * mu_departure / r_p_departure) # NOSONAR python:S117
    
    v_c_D: float = np.sqrt(mu_departure / r_p_departure) # NOSONAR python:S117
    
    dv_departure: u.Quantity = np.abs(v_p_D - v_c_D) * u.km / u.s
    
    # ? 5. Arrival hyperbola and parking orbit
    
    # ? a. Rendezvous orbit from period

    a_A: float = (period_arrival * np.sqrt(mu_arrival) / (2 * np.pi))**(2/3) # NOSONAR python:S117
    
    e_A: float = 1 - r_p_arrival / a_A # NOSONAR python:S117
    
    v_p_A: float = np.sqrt(mu_arrival * (1 + e_A) / r_p_arrival) # NOSONAR python:S117
    
    # ? b. Hyperbola trajectory
    
    v_p_hyp: float = np.sqrt(np.linalg.norm(v_inf_A)**2 + 2 * mu_arrival / r_p_arrival)
    
    # ? c. Maneuver
    
    dv_arrival: u.Quantity = np.abs(v_p_hyp - v_p_A) * u.km / u.s
    
    return dv_departure, dv_arrival, v_inf_D * u.km / u.s, v_inf_A * u.km / u.s

# * walter

def non_hohmann_transfer(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor,
    hyperbolic_excess_velocity: u.Quantity) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculates the time of flight and true anomaly at arrival for a non-Hohmann transfer.

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :param hyperbolic_excess_velocity: Hyperbolic excess velocity
    :type hyperbolic_excess_velocity: u.Quantity
    :return: [time of flight, true anomaly at arrival, approximate time of flight, approximate true anomaly at arrival]
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    Hohmann orbits may be the most favorable transfer orbits from an energetic point o view, but they are very
    sensitive to initial thrust errors, and take the longest time. So just a little more thrust would make sure that,
    with small thrust errors, the transfer orbit still intersects the target orbit, while transition time drastically
    decreases.
    
    But how does the crossing point and with it the transition time change with some transfer excess velocity in the
    initial parking orbit? This function answers that question.
    
    📖 **References**
    
    - :cite:`walter`
        - Section 9.3 *Transfer Orbits*
        - Section 9.3.2 *Non-Hohmann Transfers*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * hyperbolic_excess_velocity
    
    err_msg = sl_validator.validate_quantity("hyperbolic_excess_velocity", hyperbolic_excess_velocity, u.km / u.s)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if hyperbolic_excess_velocity <= 0 * u.km / u.s:
        
        sl_logger.logger.warning("'hyperbolic_excess_velocity' must be positive")
        
        return None
    
    # >>> Algorithm
    
    mu_sun: float = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_1: float = sl_bodies.BODIES[departure_planet].semi_major_axis.to_value(u.km)
    
    R_2: float = sl_bodies.BODIES[arrival_planet].semi_major_axis.to_value(u.km)
    
    v_inf: float = hyperbolic_excess_velocity.to_value(u.km / u.s)
    
    # ? 1. Parking orbit velocity
    
    v_planet: float = np.sqrt(mu_sun / R_1)
    
    # ? 2. Hyperbolic excess velocity and TOF for an Hohmann transfer
    
    v_inf_hohmann: float = np.sqrt(mu_sun / R_1) * np.abs((np.sqrt(2 * R_2 / (R_1 + R_2)) - 1))
    
    tof_hohmann: float = np.pi / np.sqrt(mu_sun) * ((R_1 + R_2) / 2)**(3/2)
    
    # ? 3. Alpha parameter (inner / outer)
    
    alpha: float = R_1 / R_2 if R_1 <= R_2 else R_2 / R_1
    
    # ? 4. Time of flight (always first intersection point of the transfer ellipse => -)
    
    sign: float = +1 if R_1 <= R_2 else -1
    
    tof_approx: float = (tof_hohmann * u.s).to_value(u.day) * ( 1 -\
        4 * np.sqrt(2) / (np.pi * np.sqrt(alpha * (1 - alpha**2))) *\
        np.sqrt(np.abs(v_inf_hohmann - v_inf) / (v_planet + sign * v_inf)) )
    
    # ? 5. True anomaly (always first intersection point of the transfer ellipse => -)
    
    ta_approx: float = 180 * ( 1 -\
        2 * np.sqrt(2) / np.pi * np.sqrt((1 + alpha) / (1 - alpha)) *\
        np.sqrt(np.abs(v_inf_hohmann - v_inf) / (v_planet + sign * v_inf)) )
    
    # ? 6. Exact solution
    
    v_inf_prime: float = v_planet + v_inf
    
    e: float = R_1 * v_inf_prime**2 / mu_sun - 1 # * Eccentricity
    
    if e < 0 or e > 1:
        
        sl_logger.logger.warning(f"eccentricity = {e} is not valid!")
        
        return None
    
    a: float = R_1 / (1 - e) # * Semimajor axis
    
    factor: float = 1 / e * (alpha * (1 + e) - 1)
    
    factor = np.min([np.max([-1, factor]), 1])
    
    ta_exact: float = np.arccos(factor)
    
    # * Eccentric anomaly for elliptical orbit
    E: float = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(ta_exact / 2), np.sqrt(1 + e) * np.cos(ta_exact / 2))
    
    tof_exact: float = np.sqrt(a**3 / mu_sun) * (E - e * np.sin(E))
    
    return tof_exact * u.s, ta_exact * u.rad, tof_approx * u.day, ta_approx * u.deg
