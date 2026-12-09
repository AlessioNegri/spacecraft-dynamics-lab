"""
In a realistic situation we should consider the effect of a third body as a perturbation of the motion in the two-body
sistem. This module contains the effect of the main third-bodies.

📖 **References**

- :cite:`curtis`
    - Chapter 12 *Introduction to Orbital Perturbations*
- :cite:`kluever`
    - Chapter 5 *Non-Keplerian Motion*
- :cite:`walter`
    - Chapter 12 *Orbit Perturbations*
"""

import astropy.time as time
import astropy.units as u
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.models.environment as sl_environment
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

def perturbing_acceleration_rsw(
    attractor: sl_bodies,
    spacecraft_position: u.Quantity,
    spacecraft_velocity: u.Quantity,
    timestamp: time.Time) -> ty.Optional[u.Quantity]:
    """
    Calculates the perturbing acceleration due to drag based on *zonal harmonics* in the LVLH frame (RSW).

    :param attractor: Main attractor
    :type attractor: sl_bodies
    :param spacecraft_position: Spacecraft position vector
    :type spacecraft_position: u.Quantity
    :param spacecraft_velocity: Spacecraft velocity vector
    :type spacecraft_velocity: u.Quantity
    :param timestamp: UTC timestamp
    :type timestamp: time.Time
    :return: Perturbing acceleration
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    The moon and sun are the two obvious gravitational bodies that perturb Earth-orbiting satellites.
    
    .. math::
    
        a_{3B} = \\mu_{3B} \\cdot \\left(\\frac{\\mathbf{r}_{3B/SC}}{r_{3B/SC}^3} - \\frac{\\mathbf{r}_{3B}}{r_{3B}^3})
    
    The effect of a third-body modifies the classical two-body solution creating a perturbation.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.10 *Lunar gravity*
        - Section 12.11 *Solar gravity*
    - :cite:`kluever`
        - Section 5.5 *Perturbation Accelerations for Earth Satellites*
        - Section 5.5.2 *Third-Body Gravity*
    - :cite:`walter`
        - Section 12.6 *Celestial Perturbations*
        - Section 12.6.1 *Lunisolar Perturbations*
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
    
    # * timestamp
    
    err_msg = sl_validator.validate_time("timestamp", timestamp)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    r_sc: np.ndarray = spacecraft_position.to_value(u.km)
    
    v_sc: np.ndarray = spacecraft_velocity.to_value(u.km / u.s)
    
    # ? Third body position
    
    r_body: np.ndarray
    
    mu_body: float = 0.0
    
    if attractor == sl_bodies.Attractor.MOON:
        
        r_moon: ty.Optional[u.Quantity] = sl_environment.moon_position(timestamp=timestamp)
        
        if r_moon is None: return None
        
        r_body = r_moon.to_value(u.km)
        
        mu_body = sl_bodies.BODIES[sl_bodies.Attractor.MOON].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    elif attractor == sl_bodies.Attractor.SUN:
    
        temp: ty.Optional[ty.List[u.Quantity]] = sl_environment.sun_position(timestamp=timestamp)
    
        if temp is None: return None
    
        r_sun, _, _ = temp
        
        r_body = r_sun.to_value(u.km)
        
        mu_body = sl_bodies.BODIES[sl_bodies.Attractor.SUN].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    else:
        
        sl_logger.logger.warning("Only MOON and SUN are accepted as third-body perturbation")
        
        return None
    
    # ? Third-body acceleration
    
    r_body_sc: np.ndarray = r_body - r_sc
    
    p_body: np.ndarray = mu_body * (r_body_sc / np.linalg.norm(r_body_sc)**3 - r_body / np.linalg.norm(r_body)**3)
    
    r_hat: np.ndarray = r_sc / np.linalg.norm(r_sc)
    w_hat: np.ndarray = np.cross(r_sc, v_sc) / np.linalg.norm(np.cross(r_sc, v_sc))
    s_hat: np.ndarray = np.cross(w_hat, r_hat)
    
    # ? Acceleration
    
    p_r: float = np.dot(p_body, r_hat)
    p_s: float = np.dot(p_body, s_hat)
    p_w: float = np.dot(p_body, w_hat)
    
    return [p_r, p_s, p_w] * u.km / u.s**2
