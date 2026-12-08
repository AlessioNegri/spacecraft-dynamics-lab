"""
The **Solar Radiation Pressure** originates from the momentum taken by photon moving at the speed of light and impinging
on a surface. Here we consider the *cannonball model* for solar radiation, which assumes that the satellite is a sphere
of a given radius. Its influence is more pronounced at higher orbital altitudes where atmospheric drag is comparatively
negligible.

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
import spacelab.physical_constants as sl_physical_constants
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

def perturbing_acceleration_rsw(
    attractor: sl_bodies,
    spacecraft_position: u.Quantity,
    ballistic_coefficient: u.Quantity,
    inclination: u.Quantity,
    right_ascension_ascending_node: u.Quantity,
    argument_of_latitude: u.Quantity,
    timestamp: time.Time) -> ty.Optional[u.Quantity]:
    """
    Calculates the perturbing acceleration due to drag based on *zonal harmonics* in the LVLH frame (RSW).

    :param attractor: Main attractor
    :type attractor: sl_bodies
    :param spacecraft_position: Spacecraft position vector
    :type spacecraft_position: u.Quantity
    :param ballistic_coefficient: Spacecraft ballistic coefficient for SRP
    :type ballistic_coefficient: u.Quantity
    :param inclination: Inclination of the orbit
    :type inclination: u.Quantity
    :param right_ascension_ascending_node: Right Ascension of Ascending Node of the orbit
    :type right_ascension_ascending_node: u.Quantity
    :param argument_of_latitude: Argument of latitude of the orbit
    :type argument_of_latitude: u.Quantity
    :param timestamp: UTC timestamp
    :type timestamp: time.Time
    :return: Perturbing acceleration
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    Satellites in sunlight are perturbed by a force from solar radiation pressure (SRP). The
    magnitude of the SRP force depends on the intensity of the solar energy (i.e., distance from the
    sun and solar activity), the satellite's area exposed to the sun, and the satellite's
    reflectivity characteristics. Like drag, solar radiation pressure is a non-conservative
    perturbation.

    .. math::
    
        a_{SRP} = \\nu \\cdot \\frac{S}{c} \\cdot B
    
    The Solar Radiation Pressure is first obtained in the Geocentric Equatorial Frame, and then projected in the RSW
    frame using the direction cosine matrix.
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.5 *Gravitational perturbations*
        - Section 12.9 *Solar radiation pressure*
    - :cite:`kluever`
        - Section 5.5 *Perturbation Accelerations for Earth Satellites*
        - Section 5.5.4 *Solar Radiation Pressure*
    - :cite:`walter`
        - Section 12.5 *Solar Radiation Pressure*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * spacecraft_position
    
    err_msg = sl_validator.validate_quantity_vector("spacecraft_position", spacecraft_position, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * ballistic_coefficient
    
    err_msg = sl_validator.validate_quantity("ballistic_coefficient", ballistic_coefficient, u.km**2 / u.kg)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * inclination
    
    err_msg = sl_validator.validate_quantity_angle("inclination", inclination)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * right_ascension_ascending_node
    
    err_msg = sl_validator.validate_quantity_angle("right_ascension_ascending_node", right_ascension_ascending_node)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * argument_of_latitude
    
    err_msg = sl_validator.validate_quantity_angle("argument_of_latitude", argument_of_latitude)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * timestamp
    
    err_msg = sl_validator.validate_time("timestamp", timestamp)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    r_sc: np.ndarray = spacecraft_position.to_value(u.km)
    
    B: u.Quantity = ballistic_coefficient.to(u.m**2 / u.kg)
    
    temp: ty.Optional[ty.List[u.Quantity]] = sl_environment.sun_position(timestamp=timestamp)
    
    if temp == None: return None
    
    r_sun, lambda_, epsilon = temp
    
    inc: float = inclination.to_value(u.rad)
    
    raan: float = right_ascension_ascending_node.to_value(u.rad)
    
    aol: float = argument_of_latitude.to_value(u.rad)
    
    # ? Solar constant
    
    c: u.Quantity = sl_physical_constants.speed_of_light.to(u.m / u.s)
    
    S_0: u.Quantity = sl_physical_constants.radiated_power_intensity_photosphere
    
    R_0: u.Quantity = sl_physical_constants.photosphere_radius.to(u.m)
    
    S: u.Quantity = S_0 * (R_0 / np.linalg.norm(r_sun.to(u.m)))**2
    
    # ? Solar radiation pressure acceleration
    
    nu: ty.Optional[int] = sl_environment.earth_shadow(r_sc * u.km, r_sun)
    
    if nu == None: return None
    
    a_srp: float = (nu * S / c * B).to_value(u.km / u.s**2)
    
    # ? Direction cosine matrix from XYZ to RSW
    
    dcm_xyz_rsw = np.array(
        [
            [
                -np.sin(raan) * np.cos(inc) * np.sin(aol) + np.cos(raan) * np.cos(aol),
                +np.cos(raan) * np.cos(inc) * np.sin(aol) + np.sin(raan) * np.cos(aol),
                +np.sin(inc) * np.sin(aol)],
            
            [
                -np.sin(raan) * np.cos(inc) * np.cos(aol) - np.cos(raan) * np.sin(aol),
                +np.cos(raan) * np.cos(inc) * np.cos(aol) - np.sin(raan) * np.sin(aol),
                +np.sin(inc) * np.cos(aol)],
            
            [
                +np.sin(raan) * np.sin(inc),
                -np.cos(raan) * np.sin(inc),
                +np.cos(inc)]
        ])
    
    # ? Unit vector in RSW frame
    
    u_rsw = dcm_xyz_rsw @ np.array([np.cos(lambda_), np.sin(lambda_) * np.cos(epsilon), np.sin(lambda_) * np.sin(epsilon)])
    
    # ? Acceleration
    
    p_r: float = - a_srp * u_rsw[0]
    p_s: float = - a_srp * u_rsw[1]
    p_w: float = - a_srp * u_rsw[2]
    
    return [p_r, p_s, p_w] * u.km / u.s**2
