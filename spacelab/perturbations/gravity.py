"""
Spinning celestial bodies are not perfect spheres. Because of the equatorial bulge caused by centrifugal effects, the
gravitational field varies with the latitude as well as radius. This more complex gravitational potential is dominated
by the familiar point mass contribution upon which is superimposed the perturbation due to the oblateness. This module
furnishes utilities to calculate the effect of **gravity**.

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
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

def perturbing_acceleration_gef(
    attractor: sl_bodies,
    spacecraft_position: u.Quantity) -> ty.Optional[u.Quantity]:
    """
    Calculates the perturbing acceleration due to drag based on *zonal harmonics* in the Geocentric Equatorial Frame.

    :param attractor: Main attractor
    :type attractor: sl_bodies
    :param spacecraft_position: Spacecraft position vector
    :type spacecraft_position: u.Quantity
    :return: Perturbing acceleration
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    The non-spherical shape of the central gravitational body generates absolute acceleration
    components of a satellite orbiting an oblate spheroid:
    
    .. math::
    
        \\mathbf{a}_{J_2} = \\frac{3}{2} J_2 \\frac{\\mu R_E^2}{r^4}
            \\begin{bmatrix}
                \\frac{x}{r} \\left(5 \\frac{z^2}{r^2} - 1\\right) \\
                \\frac{y}{r} \\left(5 \\frac{z^2}{r^2} - 1\\right) \\
                \\frac{z}{r} \\left(5 \\frac{z^2}{r^2} - 3\\right)
            \\end{bmatrix}
    
    The perturbing accelerations for higher zonal harmonics is also available in the literature. Irregularities in the
    earth's geometry and its mass distribution cause the gravitational field to vary not only with latitude but with
    longitude as well: we should include also *sectorial harmonics* and *tesseral harmonics*.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.5 *Gravitational perturbations*
    - :cite:`kluever`
        - Section 5.2 *Special Perturbation Methods*
        - Section 5.2.1 *Non-Spherical Central Body*
    - :cite:`walter`
        - Section 12.2 *Gravitational Perturbations*
        - Section 12.2.4 *Numerical Perturbation Methods*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_position
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_position", spacecraft_position, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    r_sc: np.ndarray = spacecraft_position.to_value(u.km)
    
    x: float = r_sc[0]
    y: float = r_sc[1]
    z: float = r_sc[2]
    r: float = np.linalg.vector_norm(r_sc)
    
    mu: float = sl_bodies.BODIES[attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    # * J_2 = - C_2_0 from GravitationalMultipoles
    J_2: float = sl_bodies.BODIES[attractor].zonal_harmonic_2.to_value(u.one)
    
    # TODO: add J3 effect from curtis PROBLEMS 12.8
    
    factor: float = 3 / 2 * J_2 * mu * R_E**2 / r**4
    
    # ? Acceleration

    p_gra_per: np.ndarray = factor * np.array(
        [x / r * (5 * z**2 / r**2 - 1),
         y / r * (5 * z**2 / r**2 - 1),
         z / r * (5 * z**2 / r**2 - 3)])
    
    return p_gra_per * u.km / u.s**2

def perturbing_acceleration_rsw(
    attractor: sl_bodies,
    spacecraft_position: u.Quantity,
    inclination: u.Quantity,
    argument_of_latitude: u.Quantity) -> ty.Optional[u.Quantity]:
    """
    Calculates the perturbing acceleration due to drag based on *zonal harmonics* in the LVLH frame (RSW).

    :param attractor: Main attractor
    :type attractor: sl_bodies
    :param spacecraft_position: Spacecraft position vector
    :type spacecraft_position: u.Quantity
    :param inclination: Inclination of the orbit
    :type inclination: u.Quantity
    :param argument_of_latitude: Argument of latitude of the orbit
    :type argument_of_latitude: u.Quantity
    :return: Perturbing acceleration
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    .. math::
    
        \\mathbf{a}_{J_2} = \\frac{3}{2} J_2 \\frac{\\mu R_E^2}{r^4}
            \\begin{bmatrix}
                \\frac{x}{r} \\left(5 \\frac{z^2}{r^2} - 1\\right) \\
                \\frac{y}{r} \\left(5 \\frac{z^2}{r^2} - 1\\right) \\
                \\frac{z}{r} \\left(5 \\frac{z^2}{r^2} - 3\\right)
            \\end{bmatrix}
    
    The perturbing accelerations for higher zonal harmonics is also available in the literature. Irregularities in the
    earth's geometry and its mass distribution cause the gravitational field to vary not only with latitude but with
    longitude as well: we should include also *sectorial harmonics* and *tesseral harmonics*.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.5 *Gravitational perturbations*
        - Section 12.7 *Gauss variational equations*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_position
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_position", spacecraft_position, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * inclination
    
    err_msg = sl_validator.validate_quantity_angle("inclination", inclination)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * argument_of_latitude
    
    err_msg = sl_validator.validate_quantity_angle("argument_of_latitude", argument_of_latitude)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    r_sc: np.ndarray = spacecraft_position.to_value(u.km)
    
    inc: float = inclination.to_value(u.rad)
    
    aol: float = argument_of_latitude.to_value(u.rad)
    
    r: float = np.linalg.vector_norm(r_sc)
    
    mu: float = sl_bodies.BODIES[attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    J_2: float = sl_bodies.BODIES[attractor].zonal_harmonic_2.to_value(u.one)
    
    factor: float = - 3 / 2 * J_2 * mu * R_E**2 / r**4
    
    # ? Acceleration
    
    p_r: float = factor * (1 - 3 * np.sin(inc)**2 * np.sin(aol)**2)
    p_s: float = factor * np.sin(inc)**2 * np.sin(2 * aol)
    p_w: float = factor * np.sin(2 * inc) * np.sin(aol)
    
    return [p_r, p_s, p_w] * u.km / u.s**2
