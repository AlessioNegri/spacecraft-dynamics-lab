"""
**Drag** affects the life of an orbiting spacecraft, and this module furnishes utilities to calculate its effect.

📖 **References**

- :cite:`curtis`
    - Chapter 12 *Introduction to Orbital Perturbations*
- :cite:`kluever`
    - Chapter 5 *Non-Keplerian Motion*
- :cite:`walter`
    - Chapter 12 *Orbit Perturbations*
"""

import astropy.units as u
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.enums as sl_enums
import spacelab.models.atmosphere as sl_atmosphere
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

# * curtis

def perturbing_acceleration_gef(
    attractor: sl_bodies,
    spacecraft_position: u.Quantity,
    spacecraft_velocity: u.Quantity,
    ballistic_coefficient: u.Quantity) -> ty.Optional[u.Quantity]:
    """
    Calculates the perturbing acceleration due to drag in the Geocentric Equatorial Frame.

    :param attractor: Main attractor
    :type attractor: sl_bodies
    :param spacecraft_position: Spacecraft position vector
    :type spacecraft_position: u.Quantity
    :param spacecraft_velocity: Spacecraft velocity vector
    :type spacecraft_velocity: u.Quantity
    :param ballistic_coefficient: Spacecraft ballistic coefficient for drag
    :type ballistic_coefficient: u.Quantity
    :return: Perturbing acceleration
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    Satellites in low orbits (or orbits with a low perigee) will encounter particles of the upper
    atmosphere. This interaction is manifested as an aerodynamic drag force that can be calculated
    from the same basic equation used for airplane drag.
    
    .. math::

        \\begin{aligned}
        
        v_{rel} &= v_{sc} - v_{atm}
        
        a_{drag} &= - \\frac{1}{2} \\rho ||v_{rel}|| B v_{rel}
        
        \\end{aligned}

    where:
    
    - :math:`\\rho` is the atmospheric density at altitude (:math:`r - R_E`)
    - :math:`B` is the drag ballistic coefficient
    - :math:`v_{atm} = \\mathbf{\\omega} \\times \\mathbf{r}_{sc}` (rigidly rotating atmosphere)
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.4 *Atmospheric drag*
    - :cite:`kluever`
        - Section 5.5 *Perturbation Accelerations for Earth Satellites*
        - Section 5.5.3 *Atmospheric Drag*
    - :cite:`walter`
        - Section 12.7 *Drag*
        - Section 12.7.1 *Drag Perturbations*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_position
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_position", spacecraft_position, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_velocity
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_velocity", spacecraft_velocity, u.km / u.s, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * ballistic_coefficient
    
    err_msg = sl_validator.validate_quantity("ballistic_coefficient", ballistic_coefficient, u.km**2 / u.kg)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    r_sc: np.ndarray = spacecraft_position.to_value(u.km)
    
    v_sc: np.ndarray = spacecraft_velocity.to_value(u.km / u.s)
    
    r: float = np.linalg.vector_norm(r_sc)
    
    omega: float = sl_bodies.BODIES[attractor].rotation_rate.to_value(u.rad / u.s)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    B: float = ballistic_coefficient.to_value(u.km**2 / u.kg)
    
    # ? Atmosphere
    
    # * Atmosphere velocity
    v_atm: np.ndarray = np.cross(np.array([0, 0, omega]), r_sc)
    
    # * Relative velocity w.r.t. atmosphere
    v_rel: np.ndarray = v_sc - v_atm
    
    atmosphere = sl_atmosphere.Atmosphere()
    
    rho, _ = atmosphere.density((r - R_E) * u.km)
    
    # ? Acceleration

    p_atm_drag: np.ndarray = - 0.5 * rho.to_value(u.kg / u.km**3) * np.linalg.norm(v_rel) * B * v_rel
    
    return p_atm_drag * u.km / u.s**2

def perturbing_acceleration_rsw(
    attractor: sl_bodies,
    spacecraft_position: u.Quantity,
    spacecraft_velocity: u.Quantity,
    ballistic_coefficient: u.Quantity,
    flight_path_angle: u.Quantity) -> ty.Optional[u.Quantity]:
    """
    Calculates the perturbing acceleration due to drag in the LVLH frame (RSW).

    :param attractor: Main attractor
    :type attractor: sl_bodies
    :param spacecraft_position: Spacecraft position vector
    :type spacecraft_position: u.Quantity
    :param spacecraft_velocity: Spacecraft velocity vector
    :type spacecraft_velocity: u.Quantity
    :param ballistic_coefficient: Spacecraft ballistic coefficient for drag
    :type ballistic_coefficient: u.Quantity
    :param flight_path_angle: Flight path angle
    :type flight_path_angle: u.Quantity
    :return: Perturbing acceleration
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    Satellites in low orbits (or orbits with a low perigee) will encounter particles of the upper
    atmosphere. This interaction is manifested as an aerodynamic drag force that can be calculated
    from the same basic equation used for airplane drag.
    
    In the RSW frame:
    
    - :math:`\\hat{\\mathbf{r}}` is directed radially from the central attractor to the orbiting body (Local Vertical)
    - :math:`\\hat{\\mathbf{w}}` is directed normally to the osculating orbital plane (:math:`\\hat{\\mathbf{h}}`)
    - :math:`\\hat{\\mathbf{s}} = \\hat{\\mathbf{w}} \\times \\hat{\\mathbf{r}}` (Local Horizontal)
    
    .. math::
        
        v_{rel} &= v_{sc} - v_{atm}
        
        a_{drag} &= - \\frac{1}{2} \\rho ||v_{rel}||^2 B (\\sin\\gamma, \\cos\\gamma)
        
        \\end{aligned}

    where:
    
    - :math:`\\rho` is the atmospheric density at altitude (:math:`r - R_E`)
    - :math:`B` is the drag ballistic coefficient
    - :math:`v_{atm} = \\mathbf{\\omega} \\times \\mathbf{r}_{sc}` (rigidly rotating atmosphere)
    - :math:`\\gamma` is the flight path angle used for the projection
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.4 *Atmospheric drag*
        - Section 12.7 *Gauss variational equations*
    - :cite:`kluever`
        - Section 5.5 *Perturbation Accelerations for Earth Satellites*
        - Section 5.5.3 *Atmospheric Drag*
    - :cite:`walter`
        - Section 12.7 *Drag*
        - Section 12.7.1 *Drag Perturbations*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_position
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_position", spacecraft_position, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_velocity
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_velocity", spacecraft_velocity, u.km / u.s, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * ballistic_coefficient
    
    err_msg = sl_validator.validate_quantity("ballistic_coefficient", ballistic_coefficient, u.km**2 / u.kg)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * flight_path_angle
    
    err_msg: str | None = sl_validator.validate_quantity_angle("flight_path_angle", flight_path_angle)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    r_sc: np.ndarray = spacecraft_position.to_value(u.km)
    
    v_sc: np.ndarray = spacecraft_velocity.to_value(u.km / u.s)
    
    r: float = np.linalg.vector_norm(r_sc)
    
    omega: float = sl_bodies.BODIES[attractor].rotation_rate.to_value(u.rad / u.s)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    B: float = ballistic_coefficient.to_value(u.km**2 / u.kg)
    
    gamma: float = flight_path_angle.to_value(u.rad)
    
    # ? Atmosphere
    
    # * Atmosphere velocity
    v_atm: np.ndarray = np.cross(np.array([0, 0, omega]), r_sc)
    
    # * Relative velocity w.r.t. atmosphere
    v_rel: np.ndarray = v_sc - v_atm
    
    atmosphere = sl_atmosphere.Atmosphere()
    
    rho, _ = atmosphere.density((r - R_E) * u.km)
    
    # ? Acceleration

    # * Projection of the drag acceleration from NTW frame to RSW frame
    p_r: float = - 0.5 * rho.to_value(u.kg / u.km**3) * np.linalg.norm(v_rel)**2 * B * np.sin(gamma)
    p_s: float = - 0.5 * rho.to_value(u.kg / u.km**3) * np.linalg.norm(v_rel)**2 * B * np.cos(gamma)
    p_w: float = 0.0
    
    return [p_r, p_s, p_w] * u.km / u.s**2

# * walter

def circularization_time(
    semimajor_axis: u.Quantity,
    eccentricity: u.Quantity,
    ballistic_coefficient: u.Quantity) -> u.Quantity:
    """
    King-Hele circularization time for a generic elliptical orbit due to atmospheric drag.

    :param semimajor_axis: Semimajor axis of the initial orbit
    :type semimajor_axis: u.Quantity
    :param eccentricity: Eccentricity of the initial orbit
    :type eccentricity: u.Quantity
    :param ballistic_coefficient: Ballistic coefficient of the spacecraft (:math:`A / m \\cdot C_d`)
    :type ballistic_coefficient: u.Quantity
    :return: Circularization time
    :rtype: u.Quantity
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.7 *Drag*
        - Section 12.7.2 *Orbit Circularization*
    """
    
    # >>> Validation
    
    # * semimajor_axis
    
    err_msg: str | None = sl_validator.validate_quantity("semimajor_axis", semimajor_axis, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * eccentricity
    
    err_msg = sl_validator.validate_quantity("eccentricity", eccentricity, u.one)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * ballistic_coefficient
    
    err_msg = sl_validator.validate_quantity("ballistic_coefficient", ballistic_coefficient, u.km**2 / u.kg)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    sma_0: u.Quantity = semimajor_axis.to(u.km)
    ecc_0: u.Quantity = eccentricity.to(u.one)
    B: u.Quantity = ballistic_coefficient.to(u.km**2 / u.kg)
    
    mu: u.Quantity = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].gravitational_constant
    R_E: u.Quantity = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius
    
    r_p: u.Quantity = sma_0 * (1 - ecc_0)
    
    atmosphere = sl_atmosphere.Atmosphere()
    
    rho_p, H_p = atmosphere.density(altitude=r_p - R_E, model=sl_enums.AtmosphereModel.CIRA72) # NOSONAR python:S117
    
    rho_p = rho_p.to(u.kg / u.km**3)
    
    t_circ: u.Quantity = r_p / (B * rho_p) * np.sqrt(2 * np.pi / (mu * H_p)) *\
        (np.arctan(np.sqrt(ecc_0.value)) - np.sqrt(ecc_0) / (1 + ecc_0))
    
    return t_circ

def orbit_lifetime(
    semimajor_axis: u.Quantity,
    ballistic_coefficient: u.Quantity) -> u.Quantity:
    """
    Calculates the lifetime of a generic circular orbit due to atmospheric drag.

    :param semimajor_axis: Semimajor axis of the orbit
    :type semimajor_axis: u.Quantity
    :param ballistic_coefficient: Ballistic coefficient of the spacecraft (:math:`A / m \\cdot C_d`)
    :type ballistic_coefficient: u.Quantity
    :return: Lifetime of the orbit
    :rtype: u.Quantity
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.7 *Drag*
        - Section 12.7.4 *Orbit Lifetime*
    """
    
    # >>> Validation
    
    # * semimajor_axis
    
    err_msg: str | None = sl_validator.validate_quantity("semimajor_axis", semimajor_axis, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * ballistic_coefficient
    
    err_msg = sl_validator.validate_quantity("ballistic_coefficient", ballistic_coefficient, u.km**2 / u.kg)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    sma_0: u.Quantity = semimajor_axis.to(u.km)
    B: u.Quantity = ballistic_coefficient.to(u.km**2 / u.kg)
    
    mu: u.Quantity = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].gravitational_constant
    R_E: u.Quantity = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius
    
    atmosphere = sl_atmosphere.Atmosphere()
    
    rho_0, H_0 = atmosphere.density(altitude=sma_0 - R_E, model=sl_enums.AtmosphereModel.CIRA72)
    
    rho_0 = rho_0.to(u.kg / u.km**3)
    
    t_l: u.Quantity = H_0 / (B * rho_0 * np.sqrt(mu * sma_0))
    
    return t_l
