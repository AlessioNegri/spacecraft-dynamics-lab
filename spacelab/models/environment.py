"""
This module contains functions for computing the positions of the Sun and Moon, as well as the Earth-shadow function.
They are based on the **Astronomical Almanac**.

📖 **References**

- :cite:`curtis`
    - Chapter 12 *Introduction to Orbital Perturbations*
- :cite:`kluever`
    - Chapter 9 *Low-Thrust Transfers*
"""

import astropy.time as time
import astropy.units as u
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.orbit.time as sl_time
import spacelab.utils.angle as sl_angle
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

def sun_position(timestamp: time.Time) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Given the year, month, day, and universal time, calculate the obliquity of the ecliptic :math:`\\varepsilon`,
    ecliptic longitude of the Sun :math:`\\lambda`, and the geocentric position vector of the Sun
    :math:`\\mathbf{r}_{sun}` with respect to the Earth based on the Astronomical Almanac.

    :param timestamp: UTC timestamp
    :type timestamp: time.Time
    :return: [Sun position vector in GEF, apparent ecliptic longitude, obliquity]
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.9 *Solar radiation pressure*
    """
    
    # >>> Validation
    
    # * timestamp
    
    err_msg: str | None = sl_validator.validate_time("timestamp", timestamp)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    # ? 1. Julian day number
    
    JD: ty.Optional[float] = sl_time.timestamp_2_julian_day(timestamp=timestamp)
    
    if JD == None: return None
    
    # ? 2. Number of days since J2000
    
    n: float = JD - sl_time.J2000
    
    # ? 3. Mean anonaly of the Sun (deg)
    
    M: u.Quantity = sl_angle.wrap_angle((357.529 + 0.98560023 * n) * u.deg)
    
    # ? 4. Mean longitude of the Sun (deg)
    
    L: u.Quantity = sl_angle.wrap_angle((280.459 + 0.98564736 * n) * u.deg)
    
    # ? 5. Apparent Solar Ecliptic Longitude
    
    lambda_: u.Quantity = sl_angle.wrap_angle(
        (L.to_value(u.deg) + 1.915 * np.sin(M.to_value(u.rad)) + 0.0200 * np.sin(2 * M.to_value(u.rad))) * u.deg)
    
    # ? 6. Obliquity
    
    epsilon: u.Quantity = sl_angle.wrap_angle((23.439 - 3.56e-7 * n) * u.deg)
    
    # ? 7. Earth-Sun unit direction vector
    
    u_earth_sun: np.ndarray = np.array([
        np.cos(np.deg2rad(lambda_)),
        np.sin(np.deg2rad(lambda_)) * np.cos(np.deg2rad(epsilon)),
        np.sin(np.deg2rad(lambda_)) * np.sin(np.deg2rad(epsilon))])
    
    # ? 8. Earth-Sun distance
    
    r_earth_sun: float = (1.00014 - 0.01671 * np.cos(M.to_value(u.rad)) - 0.000140 * np.cos(2 * M.to_value(u.rad)))
    
    # ? 9. Sun Geocentric position vector
    
    r_sun: u.Quantity = r_earth_sun * u_earth_sun * u.au
    
    return [r_sun, lambda_, epsilon]

def earth_shadow(spacecraft_position: u.Quantity, sun_position: u.Quantity) -> ty.Optional[int]:
    """
    Given the position vector of a satellite and the apparent position vector of the sun, both in geocentric
    equatorial frame (GEF), determine the value of the shadow function (0 = shadow, 1 = light).

    :param spacecraft_position: Spacecraft position vector
    :type spacecraft_position: u.Quantity
    :param sun_position: Sun position vector
    :type sun_position: u.Quantity
    :return: Shadow function value (0 -> in shadow, 1 -> in light)
    :rtype: ty.Optional[int]
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.9 *Solar radiation pressure*
    """
    
    # >>> Validation
    
    # * spacecraft_position
    
    err_msg: str | None = sl_validator.validate_quantity_vector("spacecraft_position", spacecraft_position, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * sun_position
    
    err_msg: str | None = sl_validator.validate_quantity_vector("sun_position", sun_position, u.km, 3)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    r_sc: np.ndarray = spacecraft_position.to_value(u.km)
    
    r_sun: np.ndarray = sun_position.to_value(u.km)
    
    R_E: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius.to_value(u.km) # * Earth radius
    
    # ? 1. Magnitudes
    
    r_sc_norm: float = np.linalg.norm(r_sc)
    
    r_sun_norm: float = np.linalg.norm(r_sun)
    
    # ? 2. Angle between position vectors
    
    theta: float = np.arccos(np.dot(r_sun, r_sc) / (r_sun_norm * r_sc_norm))
    
    # ? 3. Inner angles
    
    theta_1: float = np.arccos(R_E / r_sun_norm)
    
    theta_2: float = np.arccos(R_E / r_sc_norm)
    
    # ? 4. Shadow condition
    
    return 0 if theta_1 + theta_2 <= theta else 1

def earth_shadow_percentage(attractor: sl_bodies.Attractor, radius: u.Quantity) -> ty.Optional[u.Quantity]:
    """
    Computes the percentage of time the spacecraft spends in sunlight over one orbital revolution.

    :param attractor: Main attractor
    :type attractor: sl_bodies.Attractor
    :param radius: Circular orbit radius
    :type radius: u.Quantity
    :return: Percentage of sunlight
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    Simple Earth-shadow model where the circular orbit (radius :math:`r = a`) is assumed to be in the ecliptic plane.
    Actual shadow conditions for a circular orbit will depend on the calendar date, inclination, and longitude of the
    ascending node.
    
    📖 **References**
        
    - :cite:`kluever`
        - Section 9.4 *Coplanar Transfer with Earth-Shadow Effects*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * radius
    
    err_msg: str | None = sl_validator.validate_quantity("radius", radius, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    r: float = radius.to_value(u.km)
    
    # ? 1. Earth-shadow angle
    
    phi: float = 2 * np.arcsin(R_E / r)
    
    # ? 2. Sunlight weighting function
    
    w: u.Quantity = 1 - phi / (2 * np.pi) * u.one
    
    return w

def moon_position(timestamp: time.Time) -> ty.Optional[u.Quantity]:
    """
    Given the year, month, day, and universal time, calculate the geocentric position vector of the Moon with
    respect to the Earth based on the Astronomical Almanac.

    :param timestamp: UTC timestamp
    :type timestamp: time.Time
    :return: Moon position vector in GEF
    :rtype: ty.Optional[u.Quantity]
    
    📖 **References**
    
    - :cite:`curtis`
        - Section 12.10 *Lunar gravity*
    """
    
    # >>> Validation
    
    # * timestamp
    
    err_msg: str | None = sl_validator.validate_time("timestamp", timestamp)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    # ? 0. Coefficients for computing lunar position
    
    # * Longitude, lambda_
    
    b_0: float = 218.32
    c_0: float = 481_267.881
    
    a: ty.List[float] = [ 6.29, -1.27, 0.66, 0.21, -0.19, -0.11 ]
    b: ty.List[float] = [ 135.0, 259.3, 235.7, 269.9, 357.5, 106.5 ]
    c: ty.List[float] = [ 477_198.87, -413_335.36, 890_534.22, 954_397.74, 35_999.05, 966_404.03 ]
    
    # * Latitude, delta
    
    d: ty.List[float] = [ 5.13, 0.28, -0.28, -0.17 ]
    e: ty.List[float] = [ 93.3, 220.2, 318.3, 217.6 ]
    f: ty.List[float] = [ 483_202.03, 960_400.89, 6_003.15, -407_332.21 ]
    
    # * Horizontal Parallax, HP
    
    g_0: float = 0.9508
    
    g: ty.List[float] = [ 0.0518, 0.0095, 0.0078, 0.0028 ]
    h: ty.List[float] = [ 135.0, 259.3, 253.7, 269.9 ]
    k: ty.List[float] = [ 477_198.87, -413_335.38, 890_534.22, 954_397.70 ]
    
    # ? 1. Julian day number
    
    JD: float = sl_time.timestamp_2_julian_day(timestamp=timestamp)
    
    # ? 2. Number of Julian centuries since J2000
    
    T_0: float = (JD - sl_time.J2000) / 36_525
    
    # ? 3. Obliquity
    
    epsilon: u.Quantity = sl_angle.wrap_angle((23.439 - 0.0130042 * T_0) * u.deg)
    
    # ? 4. Lunar ecliptic longitude
    
    lambda_: u.Quantity = sl_angle.wrap_angle(
        (b_0 + c_0 * T_0 + sum([a[i] * np.sin(np.deg2rad(b[i] + c[i] * T_0)) for i in range(0, 6)])) * u.deg)
    
    # ? 5. Lunar ecliptic latitude
    
    delta: u.Quantity = sl_angle.wrap_angle(
        (sum([d[i] * np.sin(np.deg2rad(e[i] + f[i] * T_0)) for i in range(0, 4)])) * u.deg)
    
    # ? 6. Lunar horizontal parallax
    
    HP: u.Quantity = sl_angle.wrap_angle(
        (g_0 + sum([g[i] * np.cos(np.deg2rad(h[i] + k[i] * T_0)) for i in range(0, 4)])) * u.deg, high=180 * u.deg)
    
    # ? 7. Earth-Moon distance
    
    r_earth_moon: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius.to_value(u.km) / np.sin(HP.to_value(u.rad))
    
    # ? 8. Earth-Moon unit direction vector
    
    epsilon_rad: float = epsilon.to_value(u.rad)
    
    delta_rad: float = delta.to_value(u.rad)
    
    lambda_rad: float = lambda_.to_value(u.rad)
    
    u_earth_moon: np.ndarray = np.array([
        np.cos(delta_rad) * np.cos(lambda_rad),
        np.cos(epsilon_rad) * np.cos(delta_rad) * np.sin(lambda_rad) - np.sin(epsilon_rad) * np.sin(delta_rad),
        np.sin(epsilon_rad) * np.cos(delta_rad) * np.sin(lambda_rad) + np.cos(epsilon_rad) * np.sin(delta_rad)])
    
    # ? 9. Moon Geocentric position vector
    
    r_moon: u.Quantity = r_earth_moon * u_earth_moon * u.km
    
    return r_moon
