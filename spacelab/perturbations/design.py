"""
This module contains the design of different orbits taking advantage of orbit perturbations.

📖 **References**

- :cite:`curtis`
    - Chapter 4 *Orbit in Three Dimensions*
- :cite:`kluever`
    - Chapter 5 *Non-Keplerian Motion*
- :cite:`walter`
    - Chapter 12 *Orbit Perturbations*
"""

import astropy.units as u
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.models.gravitational_multipoles as sl_gravitational_multipoles
import spacelab.models.orbital_elements as sl_orbital_elements
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

# * curtis

def nodal_regression_rate(
    attractor: sl_bodies.Attractor,
    orbital_elements: sl_orbital_elements.OrbitalElements) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculates the nodal regression rate (right ascension of the ascending node) due to:
    
    - Planet oblateness (J2)
    - Lunar gravity
    - Solar gravity

    :param attractor: Main attractor
    :type attractor: sl_bodies.Attractor
    :param orbital_elements: Orbital elements
    :type orbital_elements: sl_orbital_elements.OrbitalElements
    :return: Nodal regression rates for each perturbation source
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    The secular rate of change for longitude of the ascending node represents a linear “drift”. It 
    is sometimes called the **nodal regression** because the oblateness (J2) effect causes the
    ascending node vector to regress or rotate from east to west for a direct orbit.
    
    Lunar and solar gravity cause an additional secular drift rate.

    📖 **References**
    
    - :cite:`curtis`
        - Section 4.7 *Effects of the earth's oblateness*
    - :cite:`kluever`
        - Section 5.3 *General Perturbation Methods*
        - Section 5.3.2 *Secular Perturbations due to Oblateness (J2)*
        - Section 5.5 *Perturbation Accelerations for Earth Satellites*
        - Section 5.5.2 *Third-Body Gravity*
    - :cite:`walter`
        - Section 12.3 *Gravitational Perturbation Effects*
        - Section 12.3.3 *Oblateness Perturbation*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * orbital_elements
    
    err_msg = sl_validator.validate_orbital_elements(orbital_elements)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    # ? Parameters
    
    mu: float = sl_bodies.BODIES[attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    J_2: float = sl_bodies.BODIES[attractor].zonal_harmonic_2.to_value(u.one)
    
    a: float = orbital_elements.semimajor_axis.to_value(u.km)
    
    e: float = orbital_elements.eccentricity.to_value(u.dimensionless_unscaled)
    
    inc: float = orbital_elements.inclination.to_value(u.rad)
    
    period: float = orbital_elements.calc_orbital_period(attractor=attractor).to_value(u.hour)
    
    num_revolutions: float = 24 / period
    
    # ? Nodal regression rate - gravitational perturbation
    
    if sl_bodies.BODIES[attractor].zonal_harmonic_2 is None:
        
        nrr_gravity: u.Quantity = 0.0 * u.rad / u.s
    
    else:
    
        coefficient: float = - 3 / 2 * J_2 * np.sqrt(mu) * R_E**2 / (a**(7/2) * (1 - e**2)**2)
    
        nrr_gravity: u.Quantity = coefficient * np.cos(inc) * u.rad / u.s
    
    # ? Nodal regression rate - lunar gravity
    
    nrr_lunar: u.Quantity = -0.00338 / num_revolutions * np.cos(inc) * u.deg / u.day
    
    # ? Nodal regression rate - solar gravity
    
    nrr_solar: u.Quantity = -0.00154 / num_revolutions * np.cos(inc) * u.deg / u.day
    
    return [nrr_gravity.to(u.deg / u.day), nrr_lunar, nrr_solar]

def sun_synchronous_inclination(
    attractor: sl_bodies.Attractor,
    orbital_elements: sl_orbital_elements.OrbitalElements,
    nodal_regression_rate: u.Quantity) -> ty.Optional[u.Quantity]:
    """
    Calculates the sun-synchronous inclination for a given semimajor axis and eccentricity.

    :param attractor: Main attractor
    :type attractor: sl_bodies.Attractor
    :param orbital_elements: Orbital elements
    :type orbital_elements: sl_orbital_elements.OrbitalElements
    :param nodal_regression_rate: Nodal regression rate
    :type nodal_regression_rate: u.Quantity
    :return: Sun-synchronous inclination
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    The Earth-oblateness effect may be used advantageously to design a **sun-synchronous orbit**
    where the orbital plane rotates at the same rate as the Earth's rotation rate about the sun.

    📖 **References**
    
    - :cite:`curtis`
        - Section 4.7 *Effects of the earth's oblateness*
    - :cite:`kluever`
        - Section 5.3 *General Perturbation Methods*
        - Section 5.3.2 *Secular Perturbations due to Oblateness (J2)*
    - :cite:`walter`
        - Section 12.3 *Gravitational Perturbation Effects*
        - Section 12.3.5 *Sun-Synchronous Orbits*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * orbital_elements
    
    err_msg = sl_validator.validate_orbital_elements(orbital_elements)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * nodal_regression_rate
    
    err_msg = sl_validator.validate_quantity("nodal_regression_rate", nodal_regression_rate, u.rad / u.s)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if sl_bodies.BODIES[attractor].zonal_harmonic_2 is None: return 0.0 * u.deg
    
    # ? Parameters
    
    mu: float = sl_bodies.BODIES[attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    J_2: float = sl_bodies.BODIES[attractor].zonal_harmonic_2.to_value(u.one)
    
    a: float = orbital_elements.semimajor_axis.to_value(u.km)
    
    e: float = orbital_elements.eccentricity.to_value(u.dimensionless_unscaled)
    
    nrr: float = nodal_regression_rate.to_value(u.rad / u.s)
    
    # ? Sun-synchronous inclination
    
    inc: float = np.arccos(- 2 / 3 * nrr * (a**(7/2) * (1 - e**2)**2) / (J_2 * np.sqrt(mu) * R_E**2))
    
    return u.Quantity(inc, unit=u.rad).to(u.deg)

def apsidal_rotation_rate(
    attractor: sl_bodies.Attractor,
    orbital_elements: sl_orbital_elements.OrbitalElements) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculate the apsidal rotation rate (argument of periapsis) due to:
    
    - Planet oblateness (J2)
    - Lunar gravity
    - Solar gravity

    :param attractor: Main attractor
    :type attractor: sl_bodies.Attractor
    :param orbital_elements: Orbital elements
    :type orbital_elements: sl_orbital_elements.OrbitalElements
    :return: Apsidal rotation rates
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    The secular rate of change for argument of periapsis represents a linear “drift”. It is
    sometimes called the **apsidal rotation** (**progression of line of apsides**) because the
    oblateness (J2) effect causes the eccentricity vector to rotate in the orbital plane.
    
    Lunar and solar gravity cause an additional secular drift rate.

    📖 **References**
    
    - :cite:`curtis`
        - Section 4.7 *Effects of the earth's oblateness*
    - :cite:`kluever`
        - Section 5.3 *General Perturbation Methods*
        - Section 5.3.2 *Secular Perturbations due to Oblateness (J2)*
        - Section 5.5 *Perturbation Accelerations for Earth Satellites*
        - Section 5.5.2 *Third-Body Gravity*
    - :cite:`walter`
        - Section 12.3 *Gravitational Perturbation Effects*
        - Section 12.3.3 *Oblateness Perturbation*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * orbital_elements
    
    err_msg = sl_validator.validate_orbital_elements(orbital_elements)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    # ? Parameters
    
    mu: float = sl_bodies.BODIES[attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    J_2: float = sl_bodies.BODIES[attractor].zonal_harmonic_2.to_value(u.one)
    
    a: float = orbital_elements.semimajor_axis.to_value(u.km)
    
    e: float = orbital_elements.eccentricity.to_value(u.dimensionless_unscaled)
    
    inc: float = orbital_elements.inclination.to_value(u.rad)
    
    period: float = orbital_elements.calc_orbital_period(attractor=attractor).to_value(u.hour)
    
    num_revolutions: float = 24 / period
    
    # ? Apsidal rotation rate - gravitational perturbation
    
    if sl_bodies.BODIES[attractor].zonal_harmonic_2 is None:
        
        arr_gravity: u.Quantity = 0.0 * u.rad / u.s
    
    else:
        
        coefficient: float = - 3 / 2 * J_2 * np.sqrt(mu) * R_E**2 / (a**(7/2) * (1 - e**2)**2)
    
        arr_gravity: u.Quantity = coefficient * (5 / 2 * np.sin(inc)**2 - 2) * u.rad / u.s
    
    # ? Apsidal rotation rate - lunar gravity
    
    arr_lunar: u.Quantity = 0.00169 / num_revolutions * (4 - 5 * np.sin(inc)**2) * u.deg / u.day
    
    # ? Apsidal rotation rate - solar gravity
    
    arr_solar: u.Quantity = 0.00077 / num_revolutions * (4 - 5 * np.sin(inc)**2) * u.deg / u.day
    
    return [arr_gravity.to(u.deg / u.day), arr_lunar, arr_solar]

# * walter

def epoch_progression_rate(
    attractor: sl_bodies.Attractor,
    orbital_elements: sl_orbital_elements.OrbitalElements) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculate the progression of epoch (mean anomaly) due to:
    
    - Planet oblateness (J2)

    :param attractor: Main attractor
    :type attractor: sl_bodies.Attractor
    :param orbital_elements: Orbital elements
    :type orbital_elements: sl_orbital_elements.OrbitalElements
    :return: Apsidal rotation rates
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    The secular rate of change for the epoch (mean anomaly :math:`M`) represents a linear “drift”.
    It is sometimes called the **progression of epoch**.

    📖 **References**
    
    - :cite:`walter`
        - Section 12.3 *Gravitational Perturbation Effects*
        - Section 12.3.3 *Oblateness Perturbation*
    """
    
    # >>> Validation
    
    # * attractor
    
    err_msg: str | None = sl_validator.validate_attractor(attractor)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * orbital_elements
    
    err_msg = sl_validator.validate_orbital_elements(orbital_elements)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    # ? Parameters
    
    mu: float = sl_bodies.BODIES[attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    R_E: float = sl_bodies.BODIES[attractor].equatorial_radius.to_value(u.km)
    
    J_2: float = sl_bodies.BODIES[attractor].zonal_harmonic_2.to_value(u.one)
    
    a: float = orbital_elements.semimajor_axis.to_value(u.km)
    
    e: float = orbital_elements.eccentricity.to_value(u.dimensionless_unscaled)
    
    inc: float = orbital_elements.inclination.to_value(u.rad)
    
    # * Mean motion
    n: float = np.sqrt(mu / a**3)
    
    # ? Progression of epoch - gravitational perturbation
    
    if sl_bodies.BODIES[attractor].zonal_harmonic_2 is None:
        
        arr_gravity: u.Quantity = 0.0 * u.rad / u.s
    
    else:
        
        coefficient: float = n * 3 / 2 * J_2 * R_E**2 / (a**2 * (1 - e**2)**2) * np.sqrt(1 - e**2)
    
        arr_gravity: u.Quantity = (n + coefficient * (1 - 3 / 2 * np.sin(inc)**2)) * u.rad / u.s
    
    return arr_gravity.to(u.deg / u.day)

def frozen_orbit_type_1() -> ty.Optional[u.Quantity]:
    """
    Calculates the inclination of a Type-I frozen orbit.

    :return: Type-I frozen critical inclination
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    Orbits that aside from :math:`\\dot{a} \\approx 0` and :math:`\\dot{i} \\approx 0` also exhibit
    the properties :math:`\\dot{e} \\approx 0` and :math:`\\dot{\\omega} \\approx 0` are called
    *frozen orbits* because the rotation of the apse line is stopped.
    
    If the expression :math:`1 - 5 / 4 * \\sin(i)^2 = 0`, i.e. if an orbit maintains the critical
    inclination, the orbit is frozen. These are the called **Type I frozen orbits**.

    📖 **References**
    
    - :cite:`walter`
        - Section 12.3 *Gravitational Perturbation Effects*
        - Section 12.3.6 *Frozen Orbits*
    """
    
    inc_frozen: u.Quantity = np.arcsin(np.sqrt(4/5)) * u.rad # ? Also 180° - inc
    
    return inc_frozen

def frozen_orbit_type_2(
    semimajor_axis: u.Quantity,
    inclination: u.Quantity) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculates the eccentricity of a Type-II frozen orbit for a given semimajor axis and inclination.

    :param semimajor_axis: Semimajor axis
    :type semimajor_axis: u.Quantity
    :param inclination: Inclination
    :type inclination: u.Quantity
    :return: Eccentricity for vanishing argument of periapsis [zero order, higher order]
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    Orbits that aside from :math:`\\dot{a} \\approx 0` and :math:`\\dot{i} \\approx 0` also exhibit
    the properties :math:`\\dot{e} \\approx 0` and :math:`\\dot{\\omega} \\approx 0` are called
    *frozen orbits* because the rotation of the apse line is stopped.
    
    If we keep :math:`\\omega = 90° / 270°`, the orbit is frozen. Because of :math:`0 < e_f << 1` it
    is always possible to achieve, orbits with these conditions are called **Type II frozen orbits**.
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.3 *Gravitational Perturbation Effects*
        - Section 12.3.6 *Frozen Orbits*
    """
    
    # >>> Validation
    
    # * semimajor_axis
    
    err_msg: str | None = sl_validator.validate_quantity("semimajor_axis", semimajor_axis, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * inclination
    
    err_msg = sl_validator.validate_quantity_angle("inclination", inclination)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    R_E: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius.to_value(u.km)
    
    sma: float = semimajor_axis.to_value(u.km)
    inc: float = inclination.to_value(u.rad)
    
    # ? Eccentricity for vanishing argument of periapsis
    
    earth_harmonics = sl_gravitational_multipoles.GravitationalMultipoles()
    
    J_2: float = earth_harmonics.J[(2, 0)]
    J_3: float = earth_harmonics.J[(3, 0)]

    e_f_0: float = - 1 / 2 * (J_3 * R_E) / (J_2 * sma) * np.sin(inc)
    
    # ? Eccentricity for vanishing argument of periapsis (higher order terms)
    
    earth_harmonics.calc_earth_reduced_harmonic_coefficients(
        semimajor_axis=semimajor_axis,
        eccentricity=e_f_0 * u.one)
    
    j_2: float = earth_harmonics.j[(2, 0)]
    j_3: float = earth_harmonics.j[(3, 0)]
    j_5: float = earth_harmonics.j[(5, 0)]
    j_7: float = earth_harmonics.j[(7, 0)]
    j_9: float = earth_harmonics.j[(9, 0)]
    
    e_f: float =\
        np.sin(inc) / (2 * j_2 * ( 1 - 5/4 * np.sin(inc)**2 )) *\
        (\
            - j_3 * ( 1 - 5/4 * np.sin(inc)**2 ) +\
            5/2 * j_5 * ( 1 - 7/2 * np.sin(inc)**2 + 21/8 * np.sin(inc)**4 ) +\
            - 35/8 * j_7 * ( 1 - 27/4 * np.sin(inc)**2 + 99/8 * np.sin(inc)**4 - 429/64 * np.sin(inc)**6 ) +\
            105/16 * j_9 * ( 1 - 11 * np.sin(inc)**2 + 143/4 * np.sin(inc)**4 - 715 / 16 * np.sin(inc)**6 +\
                2431 / 128 * np.sin(inc)**8 )
        )
    
    return [e_f_0 * u.one, e_f * u.one]

def frozen_sun_synchronous_orbit(
    semimajor_axis: u.Quantity,
    inclination: u.Quantity) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculates the eccentricity of a Sun-Synchronous frozen orbit for a given semimajor axis and
    inclination.

    :param semimajor_axis: Semimajor axis
    :type semimajor_axis: u.Quantity
    :param inclination: Inclination
    :type inclination: u.Quantity
    :return: Eccentricity for vanishing argument of periapsis (higher order) and Sun-synchronous
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    Orbits that aside from :math:`\\dot{a} \\approx 0` and :math:`\\dot{i} \\approx 0` also exhibit
    the properties :math:`\\dot{e} \\approx 0` and :math:`\\dot{\\omega} \\approx 0` are called
    *frozen orbits* because the rotation of the apse line is stopped.
    
    If we keep :math:`\\omega = 90° / 270°`, the orbit is frozen. Imposing also the Sun-synchronous
    condition, we obtain the **Sun-synchronous frozen orbits**
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.3 *Gravitational Perturbation Effects*
        - Section 12.3.7 *Frozen Sun-Synchronous Orbits*
    """
    
    # >>> Validation
    
    # * semimajor_axis
    
    err_msg: str | None = sl_validator.validate_quantity("semimajor_axis", semimajor_axis, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * inclination
    
    err_msg = sl_validator.validate_quantity_angle("inclination", inclination)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    R_E: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius.to_value(u.km)
    
    sma: float = semimajor_axis.to_value(u.km)
    inc: float = inclination.to_value(u.rad)
    
    # ? Eccentricity for vanishing argument of periapsis (higher order terms)
    
    epsilon: float = 0.00978457 * (sma / R_E)**7
    
    earth_harmonics = sl_gravitational_multipoles.GravitationalMultipoles()
    
    earth_harmonics.calc_earth_reduced_harmonic_coefficients(
                semimajor_axis=semimajor_axis,
                eccentricity=0 * u.one)
    
    j_2: float = earth_harmonics.j[(2, 0)]
    j_3: float = earth_harmonics.j[(3, 0)]
    j_5: float = earth_harmonics.j[(5, 0)]
    j_7: float = earth_harmonics.j[(7, 0)]
    j_9: float = earth_harmonics.j[(9, 0)]
    
    e_f: float =\
        - np.sin(inc) / (2 * j_2) *\
        (\
            j_3 +\
            5/4 *\
                (\
                    ( j_5 + 35/32 * j_7 + 147/128 * j_9 ) -\
                    ( 9 * j_5 + 385/16 * j_7 + 5733/128 * j_9 ) * epsilon\
                )
        )
    
    # ? Eccentricity for Sun-synchronous orbit
    
    gamma: float = R_E / sma
    
    e_f_sso: float = 1.170e-3 * gamma * np.sqrt(1 - 0.00978457 * gamma**(-7)) *\
        (\
            1 + 1/8 *\
                (\
                    (0.8975 * gamma**2 + 1.5217 * gamma**4 + 0.5470 * gamma**6) -\
                    (0.00791 * gamma**(-5) + 0.328 * gamma**(-3) + 0.208 * gamma**(-1))\
                )\
        )
    
    return [e_f * u.one, e_f_sso * u.one]

def draconitic_motion(
    semimajor_axis: u.Quantity,
    inclination: u.Quantity) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculates the draconitic parameters a given semimajor axis and inclination.

    :param semimajor_axis: Semimajor axis
    :type semimajor_axis: u.Quantity
    :param inclination: Inclination
    :type inclination: u.Quantity
    :return: Mean draconitic motion and period [n_omega, t_omega]
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    As the reference point of recurrence one usually chooses the ascending node in the geocentric
    equatorial reference frame. The orbital period relative to this node is the so-called
    *draconitic period*.
    
    The **mean draconitic motion** is the mean motion on the orbit between two passes of the
    (drifting) ascending node, while the **draconitic period** is the time between the succeeding
    passes of the drifting ascending node.
    
    It is assumed a circular / near-circular resonant orbit.
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.4 *Resonant Orbits*
    """
    
    # >>> Validation
    
    # * semimajor_axis
    
    err_msg: str | None = sl_validator.validate_quantity("semimajor_axis", semimajor_axis, u.km)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * inclination
    
    err_msg = sl_validator.validate_quantity_angle("inclination", inclination)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    mu: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].gravitational_constant.to_value(u.km**3 / u.s**2)
    
    sma: float = semimajor_axis.to_value(u.km)
    inc: float = inclination.to_value(u.rad)
    
    # * Mean motion
    n: float = np.sqrt(mu / sma)
    
    earth_harmonics = sl_gravitational_multipoles.GravitationalMultipoles()
    
    earth_harmonics.calc_earth_reduced_harmonic_coefficients(
                semimajor_axis=semimajor_axis,
                eccentricity=0 * u.one)
    
    j_2: float = earth_harmonics.j[(2, 0)]
    
    # ? 1. Mean draconitic motion
    
    n_omega: float = n * (1 + j_2 * (3 - 4 * np.sin(inc)**2))
    
    # ? 2. Draconitic period
    
    t_omega: float = 2 * np.pi / n_omega
    
    return n_omega * u.rad / u.s, t_omega * u.s

def commensurate_orbit(
    inclination: u.Quantity,
    k_orbital_revolutions: int,
    l_terrestrial_revolutions: int) -> ty.Optional[ty.List[u.Quantity]]:
    """
    Calculates the semimajor axis of a k:l commensurate orbit given its inclination.

    :param inclination: Inclination
    :type inclination: u.Quantity
    :param k_orbital_revolutions: Number of orbital revolutions
    :type k_orbital_revolutions: int
    :param l_terrestrial_revolutions: Number of terrestrial revolutions of 360°
    :type l_terrestrial_revolutions: int
    :return: Commensurate semimajor axis [zeroth order, first order]
    :rtype: ty.Optional[ty.List[u.Quantity]]
    
    📌 **Notes**
    
    It provides the semi-major axis of a *k : l* **commensurate orbit** subject to gravitational
    perturbation, which is the key orbital element of a resonant orbit.
    
    It is assumed a circular / near-circular resonant orbit.
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.4 *Resonant Orbits*
        - Section 12.4.1 *Resonance Conditions*
    """
    
    # >>> Validation
    
    # * inclination
    
    err_msg: str | None = sl_validator.validate_quantity_angle("inclination", inclination)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * k_orbital_revolutions
    
    err_msg = sl_validator.validate_type("k_orbital_revolutions", k_orbital_revolutions, int)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if k_orbital_revolutions <= 0:
        
        sl_logger.logger.warning("'k_orbital_revolutions' must be positive")
        
        return None
    
    # * l_terrestrial_revolutions
    
    err_msg = sl_validator.validate_type("l_terrestrial_revolutions", l_terrestrial_revolutions, int)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    if l_terrestrial_revolutions <= 0:
        
        sl_logger.logger.warning("'l_terrestrial_revolutions' must be positive")
        
        return None
    
    # >>> Algorithm
    
    mu: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].gravitational_constant.to_value(u.km**3 / u.s**2)
    R_E: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius.to_value(u.km)
    omega: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].rotation_rate.to_value(u.rad / u.s)
    
    inc: float = inclination.to_value(u.rad)
    k: int = k_orbital_revolutions
    l: int = l_terrestrial_revolutions
    
    earth_harmonics = sl_gravitational_multipoles.GravitationalMultipoles()
    
    J_2: float = earth_harmonics.J[(2, 0)]
    
    factor_1: float = 3/2 * J_2 * R_E**2 / (mu / omega**2)**(2/3)
    
    factor_2: float = np.cbrt(mu / omega**2)
    
    a_c_0: float = factor_2 * (l/k)**(2/3) # ? factor_1 = 0
    
    delta: float = factor_1 * (k/l)**(4/3) * (3 - 4 * np.sin(inc)**2 - k/l * np.cos(inc))
    
    base: float = l/k * (1 + delta)
    
    if base <= 0:

        sl_logger.logger.warning(
            f"No physical commensurate orbit exists for [inclination {inclination}] [k {k}] [l {l}]")

        return 0 * u.km, 0 * u.km
    
    a_c: float = factor_2 * base**(2/3)
    
    return a_c_0 * u.km, a_c * u.km

def gps_orbit(
    inclination: u.Quantity,
    longitude_ascending_node: u.Quantity,
    use_harmonics_32: bool = True,
    use_harmonics_44: bool = True,
    use_harmonics_52: bool = True) -> ty.Optional[u.Quantity]:
    """
    Calculates the longitudinal drift rate for a GPS orbit.

    :param inclination: Inclination
    :type inclination: u.Quantity
    :param longitude_ascending_node: Longitude of the ascending node
    :type longitude_ascending_node: u.Quantity
    :param use_harmonics_32: Use 3/2 2/1 harmonics, defaults to True
    :type use_harmonics_32: bool, optional
    :param use_harmonics_44: Use 4/4 2/1 harmonics, defaults to True
    :type use_harmonics_44: bool, optional
    :param use_harmonics_52: Use 5/2 2/1 harmonics, defaults to True
    :type use_harmonics_52: bool, optional
    :return: Longitudinal drift rate
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    The **GPS** (*Global Positioning System*) is a US space-based global navigation satellite system
    where between 24 and 32 (usually 31) active satellites circle Earth equally spaced in six
    orbital planes (designated A through F) starting from a RAAN of 10° and euqally spaced of 60°.
    
    Their specific orbital elements are i = 55°, e = 0.001, and they exhibit a revolutionary period
    of exactly half a sidereal day, i.e., they are in a deep k : l = 2 : 1 resonance with Earth's
    rotation.
    
    For n < 5 the triples n/m/p = 321, 441, 522 need to be considered.
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.4 *Resonant Orbits*
        - Section 12.4.4 *GPS Orbits*
    """
    
    # >>> Validation
    
    # * inclination
    
    err_msg: str | None = sl_validator.validate_quantity_angle("inclination", inclination)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * longitude_ascending_node
    
    err_msg = sl_validator.validate_quantity_angle("longitude_ascending_node", longitude_ascending_node)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * use_harmonics_32
    
    err_msg = sl_validator.validate_type("use_harmonics_32", use_harmonics_32, bool)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * use_harmonics_44
    
    err_msg = sl_validator.validate_type("use_harmonics_44", use_harmonics_44, bool)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * use_harmonics_52
    
    err_msg = sl_validator.validate_type("use_harmonics_52", use_harmonics_52, bool)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
            
    inc: float = inclination.to_value(u.rad)
    lambda_omega: float = longitude_ascending_node.to_value(u.rad)
    
    mu: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].gravitational_constant.to_value(u.km**3 / u.s**2)
    R_E: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius.to_value(u.km)
    
    earth_harmonics = sl_gravitational_multipoles.GravitationalMultipoles()
    
    J_32: float = earth_harmonics.J[(3, 2)]
    J_44: float = earth_harmonics.J[(4, 4)]
    J_52: float = earth_harmonics.J[(5, 2)]
    
    L_32: float = earth_harmonics.L[(3, 2)]
    L_44: float = earth_harmonics.L[(4, 4)]
    L_52: float = earth_harmonics.L[(5, 2)]
    
    # ? GPS orbit data
    
    _, sma_gps = commensurate_orbit(
        inclination=55 * u.deg,
        k_orbital_revolutions=2,
        l_terrestrial_revolutions=1)
    
    # * Mean motion
    n_gps: u.Quantity = np.sqrt(mu / sma_gps.to_value(u.km)**3)
    
    ratio: float = R_E / sma_gps.to_value(u.km)
    
    # ? Triple 321 441 522
    
    F_321: float = 15/8 * np.sin(inc) * (1 - 2 * np.cos(inc) - 3 * np.cos(inc)**2)
    
    F_441: float = 105/4 * np.sin(inc)**2 * (1 + np.cos(inc))**2
    
    F_522: float =\
        -105/16 * np.sin(inc) * (1 - 2 * np.cos(inc) - 3 * np.cos(inc)**2) +\
        315/32 * np.sin(inc)**3 * (1 - 2 * np.cos(inc) - 5 * np.cos(inc)**2)
    
    # omega_lambda: float = n_gps * np.sqrt(3 * J_32 * np.abs(F_321) * ratio**3)
    
    # ? Longitudinal drift rate
    
    if not use_harmonics_32:
        
        J_32 = 0
        
    if not use_harmonics_44:
        
        J_44 = 0
        
    if not use_harmonics_52:
        
        J_52 = 0
    
    ldr: float = 3/4 * n_gps**2 *\
        (\
            - 2 * ratio**3 * J_32 * F_321 * np.cos(2 * (lambda_omega - L_32)) +\
            + 4 * ratio**4 * J_44 * F_441 * np.sin(4 * (lambda_omega - L_44)) +\
            - 2 * ratio**5 * J_52 * F_522 * np.cos(2 * (lambda_omega - L_52))
        )

    return ldr / u.s**2

def geo_orbit(
    longitude_ascending_node: u.Quantity,
    use_harmonics_22: bool = True,
    use_harmonics_31: bool = True,
    use_harmonics_33: bool = True) -> ty.Optional[u.Quantity]:
    """
    Calculates the longitudinal drift rate for a GEO orbit.

    :param longitude_ascending_node: Longitude of the ascending node
    :type longitude_ascending_node: u.Quantity
    :param use_harmonics_22: Use 2/2 harmonic, defaults to True
    :type use_harmonics_22: bool, optional
    :param use_harmonics_31: Use 3/1 harmonic, defaults to True
    :type use_harmonics_31: bool, optional
    :param use_harmonics_33: Use 3/3 harmonic, defaults to True
    :type use_harmonics_33: bool, optional
    :return: Longitudinal drift rate
    :rtype: ty.Optional[u.Quantity]
    
    📌 **Notes**
    
    A **GEO** (*GEostationary Orbit*) possesses e = i = 0 and is a prime example of a resonant orbit
    exhibiting k = l = 1, i.e., the orbit is in perfect pace with Earth's rotation. Hence a
    satellite in GEO seems to be at rest as seen from any position on Earth.
    
    The relevant harmonics are :math:`J_{22}`, :math:`J_{31}`, and :math:`J_{33}`.
    
    📖 **References**
    
    - :cite:`walter`
        - Section 12.4 *Resonant Orbits*
        - Section 12.4.4 *GPS Orbits*
    """
    
    # >>> Validation
    
    # * longitude_ascending_node
    
    err_msg: str | None = sl_validator.validate_quantity_angle("longitude_ascending_node", longitude_ascending_node)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * use_harmonics_22
    
    err_msg = sl_validator.validate_type("use_harmonics_22", use_harmonics_22, bool)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * use_harmonics_31
    
    err_msg = sl_validator.validate_type("use_harmonics_31", use_harmonics_31, bool)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # * use_harmonics_33
    
    err_msg = sl_validator.validate_type("use_harmonics_33", use_harmonics_33, bool)
    
    if err_msg: sl_logger.logger.warning(err_msg); return None
    
    # >>> Algorithm
    
    lambda_omega: float = longitude_ascending_node.to_value(u.rad)
    
    mu: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].gravitational_constant.to_value(u.km**3 / u.s**2)
    R_E: float = sl_bodies.BODIES[sl_bodies.Attractor.EARTH].equatorial_radius.to_value(u.km)
    
    earth_harmonics = sl_gravitational_multipoles.GravitationalMultipoles()
    
    J_22: float = earth_harmonics.J[(2, 2)]
    J_31: float = earth_harmonics.J[(3, 1)]
    J_33: float = earth_harmonics.J[(3, 3)]
    
    L_22: float = earth_harmonics.L[(2, 2)]
    L_31: float = earth_harmonics.L[(3, 1)]
    L_33: float = earth_harmonics.L[(3, 3)]
    
    # ? GEO orbit data
    
    _, sma_geo = commensurate_orbit(
        inclination=0 * u.deg,
        k_orbital_revolutions=1,
        l_terrestrial_revolutions=1)
    
    n_geo: u.Quantity = np.sqrt(mu / sma_geo.to_value(u.km)**3)
    
    ratio: float = R_E / sma_geo.to_value(u.km)
    
    # omega_lambda: float = 6 * ratio * n_geo * np.sqrt(J_22)
    
    # ? Longitudinal drift rate
    
    if not use_harmonics_22:
        
        J_22 = 0
        
    if not use_harmonics_31:
        
        J_31 = 0
        
    if not use_harmonics_33:
        
        J_33 = 0
    
    ldr: float = 3 * n_geo**2 *\
        (\
            + 6 * ratio**2 * J_22 * np.sin(2 * (lambda_omega - L_22)) +\
            + 3/2 * ratio**3 * J_31 * np.sin(lambda_omega - L_31) +\
            - 45 * ratio**3 * J_33 * np.sin(3 * (lambda_omega - L_33))\
        )

    return ldr / u.s**2
