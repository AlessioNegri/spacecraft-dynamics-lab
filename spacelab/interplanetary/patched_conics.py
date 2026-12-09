"""
With "Conics" we refer to the fact that two-body or Keplerian orbits are conic sections with the focus at the attracting
body. To study an interplanetary trajectory we assume that when the spacecraft is outside the sphere of influence of a
planet it follows an unperturbed Keplerian orbit around the sun. Because interplanetary distances are so
vast, for heliocentric orbits we may neglect the size of the spheres of influence and consider them, like the planets
they surround, to be just points in space coinciding with the planetary centers. Within each planetary sphere of
influence, the spacecraft travels an unperturbed Keplerian path about the planet. While the sphere of influence appears
as a mere speck on the scale of the solar system, from the point of view of the planet it is very large indeed and may
be considered to lie at infinity.

The **patched-conic method** is a sequential domain-by-domain method that breaks the entire interplanetary mission into
a sequence of distinct phases where each phase is a separate two-body problem:

1. *Earth-departure phase*: The spacecraft leaves the Earth's gravity field along a hyperbolic escape trajectory, which
is analyzed using two-body motion in an Earth-centered inertial frame. When the spacecraft crosses the Earth's SOI, it
has reached the first "patch point" where we must "turn off" Earth's gravity and "turn on" the sun's gravity.

2. *Heliocentric phase*: The spacecraft follows an elliptical transfer orbit where the sun is the primary gravitational
body. This "interplanetary cruise" is analyzed using two-body motion in the heliocentric-ecliptic coordinate frame.
Because the radius of each planet's SOI is small relative to the scale of the solar system, we can use the heliocentric
position vectors of the departure and arrival planets as the boundary conditions of the heliocentric phase.

3. *Planetary-arrival phase*: The spacecraft crosses the target planet's SOI (the second "patch point") where we
"turn off" the sun's gravity and "turn on" the planet's gravity. The arrival trajectory inside the planet's SOI is a
hyperbola analyzed in an inertial planet-centered frame.

📖 **References**

- :cite:`curtis`
    - Chapter 8 *Interplanetary Trajectories*
- :cite:`kluever`
    - Chapter 10 *Interplanetary Trajectories*
- :cite:`walter`
    - Chapter 9 *Interplanetary Flight*
"""

import astropy.units as u
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.enums as sl_enums
import spacelab.interplanetary.planning as sl_planning
import spacelab.models.orbit_parameters as sl_orbit_parameters
import spacelab.models.orbital_elements as sl_orbital_elements
import spacelab.orbit.position as sl_position
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

# * curtis

def departure(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor,
    periapsis_radius: u.Quantity) -> ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters]]:
    """
    Planetary departure hyperbola design.

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :param periapsis_radius: Circular Parking Orbit radius
    :type periapsis_radius: u.Quantity
    :return: [delta velocity, hyperbola parameters]
    :rtype: ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters]]
    
    📌 **Notes**
    
    In order to escape the gravitational pull of a planet, the spacecraft must travel a hyperbolic trajectory relative
    to the planet, arriving at its sphere of influence with a relative velocity (hyperbolic excess velocity) greater
    than zero.
    
    Planet orbits are assumed to be circular and coplanar to simplify the calculations.
    
    Rotating the hyperbola sweeps out a surface of revolution on which lie all possible departure hyperbolas. The
    periapse of the hyperbola traces out a circle which is the locus of all possible points of injection into a
    departure trajectory towards the target planet. This circle is the base of a cone with vertex at the center of the
    planet.
    
    Launch site safety considerations may place additional limits on the range of possible inclinations.
    
    There are two times per day that a spacecraft can be launched into a parking orbit. These times are closer together
    (the launch window is smaller) the lower the inclination of the parking orbit.
    
    Small errors, which are likely to occur in the launch phase of the mission, must be corrected by midcourse maneuvers
    during the coasting flight along the elliptical transfer trajectory.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.5 *Method of patched conics*
        - Section 8.6 *Planetary departure*
    - :cite:`kluever`
        - Section 10.2 *Patched-Conic Method*
        - Section 10.2.2 *Coplanar Heliocentric Transfers between Circular Orbits*
    - :cite:`walter`
        - Section 9.2 *Departure Orbits*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * periapsis_radius
    
    err_msg = sl_validator.validate_quantity("periapsis_radius", periapsis_radius, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if periapsis_radius <= sl_bodies.BODIES[departure_planet].equatorial_radius:
        
        sl_logger.logger.warning("'periapsis_radius' must be greater than planetary radius")
        
        return None
    
    # >>> Algorithm
    
    mu_sun: float = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    mu_1: float = sl_bodies.BODIES[departure_planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_1: float = sl_bodies.BODIES[departure_planet].semi_major_axis.to_value(u.km)
    
    R_2: float = sl_bodies.BODIES[arrival_planet].semi_major_axis.to_value(u.km)
    
    r_p: float = periapsis_radius.to_value(u.km)
    
    # ? 1. Hyperbolic excess speed of the departure hyperbola (ΔV_DEP = V_SC_DEP - V_PLANET_DEP)
    
    v_inf: float = np.sqrt(mu_sun / R_1) * np.abs((np.sqrt(2 * R_2 / (R_1 + R_2)) - 1))
    
    # ? 2. Hyperbolic trajectory
    
    e: float = 1 + r_p * v_inf**2 / mu_1 # * Eccentricity
    
    h: float = r_p * np.sqrt(v_inf**2 + 2 * mu_1 / r_p) # * Specific Angular Momentum
    
    v_p: float = h / r_p # * Periapse Velocity
    
    asymptote_angle: float = np.arccos(1 / e) # * Location of periapsis where executing the delta-v maneuver
    
    turn_angle: float = 2 * np.arcsin(1 / e)
    
    aiming_radius: float = h**2 / mu_1 * 1 / np.sqrt(e**2 - 1)
    
    p: float = h**2 / mu_1 # * Semi-latus rectum
    
    r_soi: ty.Optional[u.Quantity] =\
        sl_planning.sphere_of_influence(body=departure_planet, main_attractor=sl_bodies.Attractor.SUN)
    
    if r_soi == None: return None
    
    theta: float = np.arccos((p / r_soi.to_value(u.km) - 1) / e)
    
    tof: u.Quantity = sl_position.hyperbolic_orbit_time(
        true_anomaly=theta * u.rad,
        specific_angular_momentum=h * u.km**2 / u.s,
        eccentricity=e * u.one,
        attractor=departure_planet)
    
    # ? 3. Circular parking orbit
    
    v_c: float = np.sqrt(mu_1 / r_p)
    
    # ? 4. Maneuver
    
    dv: u.Quantity = np.abs(v_p - v_c) * u.km / u.s
    
    hyperbola_params = sl_orbit_parameters.HyperbolaParameters(
        specific_angular_momentum=h * u.km**2 / u.s,
        eccentricity=e * u.one,
        periapsis_radius=r_p * u.km,
        asymptote_angle=asymptote_angle * u.rad,
        turning_angle=turn_angle * u.rad,
        aiming_radius=aiming_radius * u.km,
        specific_energy=(v_inf * u.km / u.s)**2 / 2,
        hyperbolic_excess_speed=v_inf * u.km / u.s,
        characteristic_energy=(v_inf * u.km / u.s)**2,
        time_of_flight=tof)
    
    return dv, hyperbola_params

def rendezvous_with_optimal_periapsis_radius(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor,
    orbit_period: u.Quantity) ->\
        ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters, sl_orbital_elements.OrbitalElements]]:
    """
    Planetary arrival hyperbola design with optimal periapsis radius
    
    .. math::
    
        r_p^{opt} = (2 \\frac{\\mu_2}{v_{\\inf}^2}) \\frac{1 - e}{1 + e}

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :param orbit_period: Elliptical Capture Orbit period
    :type orbit_period: u.Quantity
    :return: [delta velocity, hyperbola parameters, orbital elements]
    :rtype: ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters, sl_orbital_elements.OrbitalElements]]
    
    📌 **Notes**
    
    A spacecraft arrives at the sphere of influence of the target planet with a hyperbolic excess velocity relative to
    the planet.
    
    What happens after crossing the sphere of influence depends on the nature of the mission:
    
    - If the goal is to impact the planet (or its atmosphere), the aiming radius of the approach hyperbola must be such
    that hyperbola's periapse equals essentially the radius of the planet.
    
    - If the intent is to go into orbit around the planet, then the aiming radius must be chosen so that the delta-v
    burn at periapse will occur at the correct altitude above the planet
    
    - If there is no impact with the planet and no drop into a capture orbit around the planet, then the spacecraft will
    simply continue past periapse on a flyby trajectory, exiting the sphere of influence with the same relative speed it
    entered, but with the velocity vector rotated through the turn angle.
    
    Just as we observed when discussing departure trajectories, the approach hyperbola does not lie in a unique plane.
    
    Note that the delta-v depends only indirectly (via the periapsis) on the semi-major axis of the capture orbit. Now,
    if we want to minimize the delta-v demand at a given eccentricity of the capture orbit, we can do this by
    determining the optimal periapsis distance.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.5 *Method of patched conics*
        - Section 8.7 *Planetary rendezvous*
    - :cite:`walter`
        - Section 9.4 *Arrival Orbit*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * orbit_period
    
    err_msg = sl_validator.validate_quantity("orbit_period", orbit_period, u.s)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if orbit_period <= 0 * u.s:
        
        sl_logger.logger.warning("'orbit_period' must be positive")
        
        return None
    
    # >>> Algorithm
    
    mu_sun: float = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    mu_2: float = sl_bodies.BODIES[arrival_planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_1: float = sl_bodies.BODIES[departure_planet].semi_major_axis.to_value(u.km)
    
    R_2: float = sl_bodies.BODIES[arrival_planet].semi_major_axis.to_value(u.km)
    
    R_E_2: float = sl_bodies.BODIES[arrival_planet].equatorial_radius.to_value(u.km)
    
    T: float = orbit_period.to_value(u.s)
    
    # ? 1. Hyperbolic excess speed of the arrival hyperbola (ΔV_ARR = V_PLANET_ARR - V_SC_ARR)
    
    v_inf: float = np.sqrt(mu_sun / R_2) * (1 - np.sqrt(2 * R_1 / (R_1 + R_2)))
    
    # ? 2. Capture orbit with optimal periapsis radius
    
    a: float = (T * np.sqrt(mu_2) / (2 * np.pi))**(2/3) # * Semi-major axis
    
    e: float = (2 * mu_2) / (a * v_inf**2) - 1 # * Eccentricity with optimal periapsis radius
    
    if e < 0 or e > 1:
        
        sl_logger.logger.warning(f"eccentricity = {e} is not valid!")
        
        return None
    
    r_p: float = (2 * mu_2 / v_inf**2) * (1 - e) / (1 + e) # * Optimal periapsis radius
    
    if r_p <= R_E_2:
        
        sl_logger.logger.warning(f"Periapsis radius = {r_p} <= planet radius = {R_E_2} is not valid!")
        
        return None
    
    oe_capture = sl_orbital_elements.OrbitalElements(semimajor_axis=a * u.km, eccentricity=e * u.one)
    
    # ? 3. Hyperbolic trajectory
    
    e_hyp: float = 1 + r_p * v_inf**2 / mu_2 # * Eccentricity
    
    h_hyp: float = r_p * np.sqrt(v_inf**2 + 2 * mu_2 / r_p) # * Specific angular momentum
    
    turn_angle: float = 2 * np.arcsin(1 / e_hyp)
    
    asymptote_angle: float = np.arccos(1 / e_hyp) # * Angle to periapsis
    
    aiming_radius: float = h_hyp**2 / mu_2 * 1 / np.sqrt(e_hyp**2 - 1)
    
    # aiming_radius: float = 2 * np.sqrt(2) * np.sqrt(1 - e) / (1 + e) * mu_2 / v_inf**2
    
    p: float = h_hyp**2 / mu_2 # * Semi-latus rectum
    
    r_soi: ty.Optional[u.Quantity] =\
        sl_planning.sphere_of_influence(body=arrival_planet, main_attractor=sl_bodies.Attractor.SUN)
    
    if r_soi == None: return None
    
    theta_hyp: float = np.arccos((p / r_soi.to_value(u.km) - 1) / e_hyp)
    
    tof: u.Quantity = sl_position.hyperbolic_orbit_time(
        true_anomaly=theta_hyp * u.rad,
        specific_angular_momentum=h_hyp * u.km**2 / u.s,
        eccentricity=e_hyp * u.one,
        attractor=arrival_planet)
    
    hyperbola_params = sl_orbit_parameters.HyperbolaParameters(
        specific_angular_momentum=h_hyp * u.km**2 / u.s,
        eccentricity=e_hyp * u.one,
        periapsis_radius=r_p * u.km,
        asymptote_angle=asymptote_angle * u.rad,
        turning_angle=turn_angle * u.rad,
        aiming_radius=aiming_radius * u.km,
        specific_energy=(v_inf * u.km / u.s)**2 / 2,
        hyperbolic_excess_speed=v_inf * u.km / u.s,
        characteristic_energy=(v_inf * u.km / u.s)**2,
        time_of_flight=tof)
    
    # ? 4. Maneuver
    
    dv: u.Quantity = v_inf * np.sqrt((1 - e) / 2) * u.km / u.s
    
    return dv, hyperbola_params, oe_capture

def flyby(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor,
    periapsis_radius: u.Quantity,
    true_anomaly_incoming: u.Quantity,
    side: sl_enums.FlybySide = sl_enums.FlybySide.DARK_SIDE)\
        -> ty.Optional[ty.Tuple[sl_orbital_elements.OrbitalElements,
                                sl_orbit_parameters.HyperbolaParameters,
                                sl_orbital_elements.OrbitalElements]]:
    """
    Planetary flyby hyperbola design.

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :param periapsis_radius: Hyperbola periapsis radius
    :type periapsis_radius: u.Quantity
    :param true_anomaly_incoming: True anomaly of the incoming trajectory
    :type true_anomaly_incoming: u.Quantity
    :param side: Side w.r.t. Sun, defaults to sl_enums.FlybySide.DARK_SIDE
    :type side: sl_enums.FlybySide, optional
    :return: [Pre-flyby Orbital Elements, Hyperbola Parameters, Post-flyby Orbital Elements]
    :rtype: ty.Optional[ty.Tuple[sl_orbital_elements.OrbitalElements, sl_orbit_parameters.HyperbolaParameters, sl_orbital_elements.OrbitalElements]]
    
    📌 **Notes**
    
    A spacecraft which enters a planet's sphere of influence and does not impact the planet or go into orbit around it
    will continue in its hyperbolic trajectory through periapse and exit the sphere of influence. In a
    **leading-side flyby** the periapse is on the side of the planet facing into the direction of motion; in a
    **trailing-side flyby** is the opposite.
    
    Notice that the flyby is considered to be an impulsive maneuver during which the heliocentric radius of the
    spacecraft, which is confined within the planet's sphere of influence, remains fixed.
    
    The `side` parameters allow to choose between a **dark side approach** and a **sunlit side approach**.
    
    Planet orbits are assumed to be circular and coplanar to simplify the calculations.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 8.5 *Method of patched conics*
        - Section 8.7 *Planetary flyby*
    - :cite:`kluever`
        - Section 10.6 *Gravity Assists*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * periapsis_radius
    
    err_msg = sl_validator.validate_quantity("periapsis_radius", periapsis_radius, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if periapsis_radius <= sl_bodies.BODIES[arrival_planet].equatorial_radius:
        
        sl_logger.logger.warning("'periapsis_radius' must be greater than planetary radius")
        
        return None
    
    # * true_anomaly_incoming
    
    err_msg = sl_validator.validate_quantity_angle("true_anomaly_incoming", true_anomaly_incoming)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * side
    
    err_msg = sl_validator.validate_type("side", side, sl_enums.FlybySide)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    mu_sun: float = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    mu_2: float = sl_bodies.BODIES[arrival_planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_1: float = sl_bodies.BODIES[departure_planet].semi_major_axis.to_value(u.km)
    
    R_2: float = sl_bodies.BODIES[arrival_planet].semi_major_axis.to_value(u.km)
    
    r_p: float = periapsis_radius.to_value(u.km)
    
    ta_1: float = true_anomaly_incoming.to_value(u.rad)
    
    # ? 1. Pre-flyby ellipse (orbit 1) - Heliocentric frame
    
    e_1: float = (R_1 - R_2) / (R_1 + R_2 * np.cos(ta_1)) # * Eccentricity
    
    h_1: float = np.sqrt(mu_sun * R_1 * (1 - e_1)) # * Specific angular momentum
    
    V_t_1: float = mu_sun / h_1 * (1 + e_1 * np.cos(ta_1)) # NOSONAR python:S117 # * Transverse velocity
    
    V_r_1: float = mu_sun / h_1 * e_1 * np.sin(ta_1) # NOSONAR python:S117 # * Radial velocity
    
    oe_1 = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=h_1 * u.km**2 / u.s, eccentricity=e_1 * u.one, true_anomaly=ta_1 * u.rad)
    
    # ? 2. Flyby hyperbola - Planetocentric frame (u_v, u_s)
    
    V_1_v: np.ndarray = np.array([V_t_1, -V_r_1]) # NOSONAR python:S117 # * Vehicle velocity in the heliocentric frame at flyby point
    
    V_planet: np.ndarray = np.array([np.sqrt(mu_sun / R_2), 0]) # NOSONAR python:S117 # * Planet velocity in the heliocentric frame
    
    v_inf_1: np.ndarray = V_1_v - V_planet # * Hyperbolic excess velocity of the spacecraft
    
    v_inf_1_norm: float = np.linalg.norm(v_inf_1)
    
    e_hyp: float = 1 + r_p * v_inf_1_norm**2 / mu_2 # * Eccentricity of the flyby hyperbola
    
    h_hyp: float = r_p * np.sqrt(v_inf_1_norm**2 + 2 * mu_2 / r_p) # * Specific angular momentum
    
    turn_angle: float = 2 * np.arcsin(1 / e_hyp)
    
    asymptote_angle: float = np.arccos(1 / e_hyp)
    
    aiming_radius: float = r_p * np.sqrt((e_hyp + 1) / (e_hyp - 1))
    
    phi_1: float = np.arctan(v_inf_1[1] / v_inf_1[0]) # * Angle between v_inf_1 and V_planet (inbound)
    
    p: float = h_hyp**2 / mu_2 # * Semi-latus rectum
    
    r_soi: ty.Optional[u.Quantity] =\
        sl_planning.sphere_of_influence(body=arrival_planet, main_attractor=sl_bodies.Attractor.SUN)
    
    if r_soi == None: return None
    
    theta: float = np.arccos((p / r_soi.to_value(u.km) - 1) / e_hyp)
    
    tof: u.Quantity = sl_position.hyperbolic_orbit_time(
        true_anomaly=theta * u.rad,
        specific_angular_momentum=h_hyp * u.km**2 / u.s,
        eccentricity=e_hyp * u.one,
        attractor=arrival_planet)
    
    hyperbola_params = sl_orbit_parameters.HyperbolaParameters(
        specific_angular_momentum=h_hyp * u.km**2 / u.s,
        eccentricity=e_hyp * u.one,
        periapsis_radius=r_p * u.km,
        asymptote_angle=asymptote_angle * u.rad,
        turning_angle=turn_angle * u.rad,
        aiming_radius=aiming_radius * u.km,
        specific_energy=(v_inf_1_norm * u.km / u.s)**2 / 2,
        hyperbolic_excess_speed=v_inf_1_norm * u.km / u.s,
        characteristic_energy=(v_inf_1_norm * u.km / u.s)**2,
        time_of_flight=tof)
    
    # ? 3. Approach
    
    phi_2: float = 0.0 # * Angle between v_inf_2 and V_planet (outbound)
    
    if side == sl_enums.FlybySide.DARK_SIDE:
        
        phi_2 = phi_1 + turn_angle
        
    else:
        
        phi_2 = phi_1 - turn_angle
    
    v_inf_2: np.ndarray = v_inf_1_norm * np.array([np.cos(phi_2), np.sin(phi_2)])
    
    V_2_v: np.ndarray = V_planet + v_inf_2 # NOSONAR python:S117 # * Vehicle velocity in the heliocentric frame after flyby
    
    V_t_2: float = V_2_v[0] # NOSONAR python:S117 # * Transverse velocity after flyby
    
    V_r_2: float = - V_2_v[1] # NOSONAR python:S117 # * Radial velocity after flyby (negative because of the reference frame)
    
    # ? 4. Postflyby ellipse (orbit 2) - Heliocentric frame
    
    h_2: float = R_2 * V_t_2
    
    e_cos: float = h_2**2 / (mu_sun * R_2) - 1 # ? e_2 * cos(nu_2)
    
    e_sin: float = V_r_2 * h_2 / mu_sun # ? e_2 * sin(nu_2)
    
    ta_2: float = np.arctan2(e_sin, e_cos)
    
    e_2: float = e_sin / np.sin(ta_2)
    
    oe_2 = sl_orbital_elements.OrbitalElements(
        specific_angular_momentum=h_2 * u.km**2 / u.s, eccentricity=e_2 * u.one, true_anomaly=ta_2 * u.rad)
    
    # ? 5. Maneuver
    
    return oe_1, hyperbola_params, oe_2

# * kluever

def rendezvous_with_circular_orbit(
    departure_planet: sl_bodies.Attractor,
    arrival_planet: sl_bodies.Attractor,
    radius: u.Quantity)\
        -> ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters, sl_orbital_elements.OrbitalElements]]:
    """
    Planetary arrival hyperbola design with circular orbit.

    :param departure_planet: Departure planet
    :type departure_planet: sl_bodies.Attractor
    :param arrival_planet: Arrival planet
    :type arrival_planet: sl_bodies.Attractor
    :param radius: Circular Orbit radius
    :type radius: u.Quantity
    :return: [delta velocity, hyperbola params, orbital elements]
    :rtype: ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters, sl_orbital_elements.OrbitalElements]]
    
    📌 **Notes**
    
    The *B-plane* is a reference plane for targeting the planetary arrival phase. By definition, the B-plane intersects
    the center of the target planet and is normal to the arrival asymptote. An orthogonal coordinate frame TRS is fixed
    to the center of the target body where the **+S** axis is parallel to the arrival asymptote in the direction of
    :math:`v_{\\infinity}^{-}`. Axes T and R lie in the B-plane where **+T** is in the target planet's ecliptic
    plane. The **+R** axis is normal to the T and S axes and points toward the target planet's South Pole.
    
    📖 **References**
    
    - :cite:`kluever`
        - Section 10.4 *Planetary Arrival*
    """
    
    # >>> Validation
    
    # * departure_planet
    
    err_msg: str | None = sl_validator.validate_attractor(departure_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_attractor(arrival_planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * radius
    
    err_msg = sl_validator.validate_quantity("radius", radius, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if radius <= sl_bodies.BODIES[arrival_planet].equatorial_radius:
        
        sl_logger.logger.warning("'radius' must be greater than planetary radius")
        
        return None
    
    # >>> Algorithm
    
    mu_sun: float = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    mu_2: float = sl_bodies.BODIES[arrival_planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_1: float = sl_bodies.BODIES[departure_planet].semi_major_axis.to_value(u.km)
    
    R_2: float = sl_bodies.BODIES[arrival_planet].semi_major_axis.to_value(u.km)
    
    r_p: float = radius.to_value(u.km)
    
    # ? 1. Hyperbolic excess speed of the arrival hyperbola (ΔV_ARR = V_PLANET_ARR - V_SC_ARR)
    
    v_inf: float = np.sqrt(mu_sun / R_2) * (1 - np.sqrt(2 * R_1 / (R_1 + R_2)))
    
    # ? 2. Capture circular orbit
    
    oe_capture = sl_orbital_elements.OrbitalElements(semimajor_axis=radius)
    
    # ? 3. Hyperbolic trajectory
    
    e_hyp: float = 1 + r_p * v_inf**2 / mu_2 # * Eccentricity
    
    h_hyp: float = r_p * np.sqrt(v_inf**2 + 2 * mu_2 / r_p) # * Specific angular momentum
    
    turn_angle: float = 2 * np.arcsin(1 / e_hyp)
    
    asymptote_angle: float = np.arccos(1 / e_hyp) # * Angle to periapsis
    
    aiming_radius: float = r_p / v_inf * np.sqrt(v_inf**2 + 2 * mu_2 / r_p)
    
    p: float = h_hyp**2 / mu_2
    
    r_soi: ty.Optional[u.Quantity] =\
        sl_planning.sphere_of_influence(body=arrival_planet, main_attractor=sl_bodies.Attractor.SUN)
    
    if r_soi == None: return None
    
    theta_hyp: float = np.arccos((p / r_soi.to_value(u.km) - 1) / e_hyp)
    
    tof: u.Quantity = sl_position.hyperbolic_orbit_time(
        true_anomaly=theta_hyp * u.rad,
        specific_angular_momentum=h_hyp * u.km**2 / u.s,
        eccentricity=e_hyp * u.one,
        attractor=arrival_planet)
    
    hyperbola_params = sl_orbit_parameters.HyperbolaParameters(
        specific_angular_momentum=h_hyp * u.km**2 / u.s,
        eccentricity=e_hyp * u.one,
        periapsis_radius=r_p * u.km,
        asymptote_angle=asymptote_angle * u.rad,
        turning_angle=turn_angle * u.rad,
        aiming_radius=aiming_radius * u.km,
        specific_energy=(v_inf * u.km / u.s)**2 / 2,
        hyperbolic_excess_speed=v_inf * u.km / u.s,
        characteristic_energy=(v_inf * u.km / u.s)**2,
        time_of_flight=tof)
    
    # ? 4. Maneuver
    
    v_p: float = np.sqrt(v_inf**2 + 2 * mu_2 / r_p)
    
    dv: float = v_p - np.sqrt(mu_2 / r_p)
    
    return dv * u.km / u.s, hyperbola_params, oe_capture

def rendezvous_with_entry_interface(
    planet: sl_bodies.Attractor,
    radius: u.Quantity,
    velocity: u.Quantity,
    flight_path_angle: u.Quantity)\
        -> ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters, sl_orbital_elements.OrbitalElements]]:
    """
    Planetary arrival hyperbola design with given entry interface (EI) conditions.

    :param departure_planet: Planet
    :type departure_planet: sl_bodies.Attractor
    :param radius: Entry interface radius
    :type radius: u.Quantity
    :param radius: Entry interface velocity
    :type radius: u.Quantity
    :param flight_path_angle: Entry interface flight path angle
    :type flight_path_angle: u.Quantity
    :return: [delta velocity, hyperbola params, orbital elements]
    :rtype: ty.Optional[ty.Tuple[u.Quantity, sl_orbit_parameters.HyperbolaParameters, sl_orbital_elements.OrbitalElements]]
    
    📌 **Notes**
    
    If a direct planetary landing is desired, then the hyperbolic trajectory must terminate at the proper conditions at
    the planet's atmosphere. The so-called "entry interface" (EI) is the altitude above a planet where atmospheric drag
    becomes appreciable.

    📖 **References**
    
    - :cite:`kluever`
        - Section 10.4 *Planetary Arrival*
    """
    
    # >>> Validation
    
    # * planet
    
    err_msg: str | None = sl_validator.validate_attractor(planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * velocity
    
    err_msg = sl_validator.validate_quantity("velocity", velocity, u.km / u.s)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * radius
    
    err_msg = sl_validator.validate_quantity("radius", radius, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if radius <= sl_bodies.BODIES[planet].equatorial_radius:
        
        sl_logger.logger.warning("'radius' must be greater than planetary radius")
        
        return None
    
    # * arrival_planet
    
    err_msg = sl_validator.validate_quantity_angle("flight_path_angle", flight_path_angle)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if flight_path_angle < -90 * u.deg or flight_path_angle > 0 * u.deg:
        
        sl_logger.logger.warning("'flight_path_angle' must be in the range [-90°; 0°]")
        
        return None
    
    # >>> Algorithm
    
    mu: float = sl_bodies.BODIES[planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    r_ei: float = radius.to_value(u.km) # * Entry Interface
    
    v_ei: float = velocity.to_value(u.km / u.s) # * Entry Interface
    
    fpa_ei: float = flight_path_angle.to_value(u.rad) # * Entry Interface
    
    # ? 1. Energy
    
    energy: float = 0.5 * v_ei**2 - mu / r_ei
    
    # ? 2. Hyperbolic excess speed of the arrival hyperbola
    
    v_inf: float = np.sqrt(2 * energy)
    
    # ? 3. Hyperbolic trajectory
    
    h_hyp: float = r_ei * v_ei * np.cos(fpa_ei) # * Specific angular momentum
    
    aiming_radius: float = (r_ei * np.cos(fpa_ei)) / v_inf * np.sqrt(v_inf**2 + 2 * mu / r_ei)
    
    hyperbola_params = sl_orbit_parameters.HyperbolaParameters(
        specific_angular_momentum=h_hyp * u.km**2 / u.s,
        aiming_radius=aiming_radius * u.km,
        specific_energy=(v_inf * u.km / u.s)**2 / 2,
        hyperbolic_excess_speed=v_inf * u.km / u.s,
        characteristic_energy=(v_inf * u.km / u.s)**2)
    
    # ? 4. Maneuver
    
    return 0 * u.km / u.s, hyperbola_params, sl_orbital_elements.OrbitalElements()

# * walter

def flyby_scheme(
    planet: sl_bodies.Attractor,
    planet_position_vector: u.Quantity,
    planet_velocity_vector: u.Quantity,
    spacecraft_position_vector: u.Quantity,
    spacecraft_velocity_vector: u.Quantity) -> ty.Optional[u.Quantity]:
    """
    Planetary flyby scheme with generalized calculations for output velocity to a flyby that does not take place in
    the planet's orbital plane.

    :param planet: Planet
    :type planet: sl_bodies.Attractor
    :param planet_position_vector: Position vector of the planet in the heliocentric frame
    :type planet_position_vector: u.Quantity
    :param planet_velocity_vector: Velocity vector of the planet in the heliocentric frame
    :type planet_velocity_vector: u.Quantity
    :param spacecraft_position_vector: Position vector of the spacecraft in the heliocentric frame
    :type spacecraft_position_vector: u.Quantity
    :param spacecraft_velocity_vector: Velocity vector of the spacecraft in the heliocentric frame
    :type spacecraft_velocity_vector: u.Quantity
    :return: Outgoing velocity vector of the spacecraft after the flyby maneuver in the heliocentric frame
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    The flyby takes place on a hyperbola in the flyby plane, which needs not to be coplanar with planet's orbital plane.
    This non-coplanarity complicates the mathematical description somewhat, which we will however neglect for the time
    being, by assuming that the flyby plane is coplanar with planet's orbital plane. This, of cause, implies that the
    incoming velocity incoming and the flyby trajectory are also in the planet's orbital plane.
    
    📖 **References**
    
    - :cite:`walter`
        - Section 9.5 *Flyby Maneuvers*
    """
    
    # >>> Validation
    
    # * planet
    
    err_msg: str | None = sl_validator.validate_attractor(planet)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * planet_position_vector
    
    err_msg = sl_validator.validate_quantity_vector("planet_position_vector", planet_position_vector, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * planet_velocity_vector
    
    err_msg = sl_validator.validate_quantity_vector("planet_velocity_vector", planet_velocity_vector, u.km / u.s, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_position_vector
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_position_vector", spacecraft_position_vector, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_velocity_vector
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_velocity_vector", spacecraft_velocity_vector, u.km / u.s, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    mu_p: float = sl_bodies.BODIES[planet].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    r_p: np.ndarray = planet_position_vector.to_value(u.km)
    v_p: np.ndarray = planet_velocity_vector.to_value(u.km / u.s)
    
    r_sc: np.ndarray = spacecraft_position_vector.to_value(u.km)
    v_in: np.ndarray = spacecraft_velocity_vector.to_value(u.km / u.s)
    
    # ? 1. Hyperbolic excess velocity (9.5.2 Flyby Framework)
    
    r_inf_minus: np.ndarray = r_sc - r_p
    v_inf_minus: np.ndarray = v_in - v_p
    
    v_inf_norm: float = np.linalg.vector_norm(v_inf_minus)
    
    v_inf_minus_hat: np.ndarray = v_inf_minus / v_inf_norm
    
    # ? 2. Impact parameter (9.5.3 Planetocentric Flyby Analysis)
    
    delta: np.ndarray = r_inf_minus - v_inf_minus_hat * np.dot(v_inf_minus_hat, r_inf_minus)
    
    delta_norm: float = np.linalg.vector_norm(delta)
    
    delta_hat: np.ndarray = delta / delta_norm
    
    # * Normal vector to the flyby plane
    n: np.ndarray = np.cross(v_inf_minus_hat, delta_hat) / np.linalg.vector_norm(np.cross(v_inf_minus_hat, delta_hat))
    
    delta_p: float = np.sign(np.dot(np.cross(r_inf_minus, delta), n)) *\
        np.dot(v_p, v_p) / mu_p * np.sqrt(np.dot(delta, delta))
    
    # ? 3. Rotation matrix (9.5.4 Heliocentric Flyby Analysis)
    
    csi: float = delta_p * v_inf_norm**2 / np.linalg.vector_norm(v_p)**2
    
    # * R_delta
    dcm_delta: np.ndarray = 1 / (1 + csi**2) * np.array([
        [ csi**2 - 1, -2 * csi, 0 ],
        [ 2 * csi, csi**2 - 1, 0 ],
        [ 0, 0, 1 + csi**2 ],
    ])
    
    # ? 4. Transformation matrix (planetocentric system -> flyby plane)

    T_P_F = np.vstack((v_inf_minus_hat, delta_hat, n))
    
    # ? 5. Outgoing velocity
    
    v_out: np.ndarray = T_P_F.T @ (dcm_delta @ (T_P_F @ (v_in - v_p))) + v_p
    
    return v_out * u.km / u.s
