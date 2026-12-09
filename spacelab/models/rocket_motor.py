import astropy.units as u
import dataclasses as dc
import numpy as np
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

@dc.dataclass
class RocketMotor:
    """
    This class implements a **Rocket Motor** model, which is used in orbital maneuvers calculations.

    🧮 **Attributes**

    specific_impulse : u.Quantity
        Engine specific impulse :math:`I_{sp}`

    thrust : u.Quantity
        Engine thrust :math:`T`

    spacecraft_mass : u.Quantity
        Total spacecraft mass, including propellant :math:`m_0`

    propellant_mass : u.Quantity
        Propellant mass required to accomplish the maneuver :math:`m_p`

    📖 **References**

    - :cite:`curtis`
        - Chapter 6 *Orbital Maneuvers*
        - Chapter 11 *Rocket Vehicle Dynamics*
    - :cite:`kluever`
        - Chapter 6 *Rocket Performance*
    - :cite:`sforza`
        - Chapter 7 *LAUNCH MECHANICS*
    - :cite:`walter`
        - Chapter 1 *Rocket Fundamentals*
        - Chapter 2 *Rocket Flight*
    """
    
    specific_impulse: u.Quantity
    thrust          : u.Quantity
    spacecraft_mass : u.Quantity
    propellant_mass : u.Quantity = 0 * u.kg
    
    def calc_propellant_mass(
        self,
        delta_velocity: u.Quantity,
        attractor: sl_bodies.Attractor = sl_bodies.Attractor.EARTH) -> ty.Optional[u.Quantity]:
        """
        Calculates the propellant mass required for a given delta velocity using the **ideal rocket equation**.

        :param delta_velocity: Delta velocity
        :type delta_velocity: u.Quantity
        :param attractor: Main attractor, defaults to Attractor.EARTH
        :type attractor: sl_bodies.Attractor, optional
        :return: Propellant mass
        :rtype: ty.Optional[u.Quantity]

        📌 **Notes**

        The ideal rocket equation is also known as the **Tsiolkovsky rocket equation**.

        📖 **References**

        - :cite:`curtis`
            - Section 6.2 *Impulsive maneuvers*
        - :cite:`kluever`
            - Section 6.3 *The Rocket Equation*
        - :cite:`walter`
            - Section 2.2 *Rocket in Free Space*
        """
        
        # >>> Validation
        
        # * delta_velocity
        
        error_msg: str | None = sl_validator.validate_quantity('delta_velocity', delta_velocity, u.km / u.s)
        
        if error_msg: sl_logger.logger.warning(error_msg); return None
        
        dv: float = delta_velocity.to_value(u.km / u.s)
        
        # * attractor
        
        error_msg = sl_validator.validate_attractor(attractor)
        
        if error_msg: sl_logger.logger.warning(error_msg); return None
        
        g_0: float = sl_bodies.BODIES[attractor].standard_gravity.to_value(u.km / u.s**2)
        
        # * specific_impulse
        
        i_sp: float = self.specific_impulse.to_value(u.s)
        
        if i_sp <= 0:
        
            error_msg = f"Specific impulse shall be greater than zero ({i_sp} s <= 0 s)"
            
            sl_logger.logger.warning(error_msg)
            
            return 0 * u.kg
        
        # >>> Algorithm
        
        m_sc: float = self.spacecraft_mass.to_value(u.kg)
        
        self.propellant_mass = m_sc * (1 - np.exp(-dv / (i_sp * g_0))) * u.kg
        
        return self.propellant_mass
    
    def calc_burn_time(
        self,
        propellant_mass: u.Quantity,
        attractor: sl_bodies.Attractor = sl_bodies.Attractor.EARTH) -> ty.Optional[u.Quantity]:
        """
        Calculates the burn time.

        :param propellant_mass: Propellant mass
        :type propellant_mass: u.Quantity
        :param attractor: Main attractor, defaults to sl_bodies.Attractor.EARTH
        :type attractor: sl_bodies.Attractor, optional
        :return: Burn time
        :rtype: ty.Optional[u.Quantity]

        📖 **References**

        - :cite:`curtis`
            - Section 11.4 *Rocket performance*
        - :cite:`kluever`
            - Section 6.3 *The Rocket Equation*
        - :cite:`sforza`
            - Section 7.2.1 *ROCKET ENGINE THRUST*

        """
        
        # >>> Validation
        
        # * propellant_mass
        
        error_msg: str | None = sl_validator.validate_quantity('propellant_mass', propellant_mass, u.kg)
        
        if error_msg: sl_logger.logger.warning(error_msg); return None
        
        m_prop: float = propellant_mass.to_value(u.kg)
        
        # * attractor
        
        error_msg = sl_validator.validate_attractor(attractor)
        
        if error_msg: sl_logger.logger.warning(error_msg); return None
        
        g_0: float = sl_bodies.BODIES[attractor].standard_gravity.to_value(u.m / u.s**2)
        
        # * specific_impulse
        
        i_sp: float = self.specific_impulse.to_value(u.s)
        
        if i_sp <= 0:
        
            error_msg = f"Specific impulse shall be greater than zero ({i_sp} s <= 0 s)"
            
            sl_logger.logger.warning(error_msg)
            
            return None
        
        # * thrust
        
        T: float = self.thrust.to_value(u.N)
        
        if T <= 0:
                
            error_msg = f"Thrust shall be greater than zero ({T} N <= 0 N)"
            
            sl_logger.logger.warning(error_msg)
            
            return None
        
        # >>> Algorithm
        
        # ? Engine mass-flow rate
        m_dot: float = T / (i_sp * g_0)
        
        burn_time: u.Quantity = m_prop / m_dot * u.s
        
        return burn_time
    
    def calc_effective_exhaust_velocity(
        self,
        attractor: sl_bodies.Attractor = sl_bodies.Attractor.EARTH) -> ty.Optional[u.Quantity]:
        """
        Calculates the effective exhaust velocity.

        :param attractor: Main attractor, defaults to sl_bodies.Attractor.EARTH
        :type attractor: sl_bodies.Attractor
        :return: Effective exhaust velocity
        :rtype: ty.Optional[u.Quantity]

        📖 **References**

        - :cite:`curtis`
            - Section 11.3 *The thrust equation*
        - :cite:`kluever`
            - Section 6.2 *Rocket Propulsion Fundamentals*
        - :cite:`sforza`
            - Section 7.2.1 *ROCKET ENGINE THRUST*
        - :cite:`walter`
            - Section 1.1.2 *Total Thrust*

        """
        
        # >>> Validation
        
        error_msg: str | None = sl_validator.validate_attractor(attractor)
        
        if error_msg: sl_logger.logger.warning(error_msg); return None
        
        g_0: u.Quantity = sl_bodies.BODIES[attractor].standard_gravity.to(u.m / u.s**2)
        
        # >>> Algorithm
        
        i_sp: u.Quantity = self.specific_impulse.to(u.s)
        
        c: u.Quantity = i_sp * g_0
        
        return c
    
    def calc_propellant_mass_flow_rate(
        self,
        attractor: sl_bodies.Attractor = sl_bodies.Attractor.EARTH) -> ty.Optional[u.Quantity]:
        """
        Calculates the propellant mass flow-rate.

        :param attractor: Main attractor, defaults to sl_bodies.Attractor.EARTH
        :type attractor: sl_bodies.Attractor
        :return: Propellant mass flow-rate
        :rtype: ty.Optional[u.Quantity]

        📖 **References**

        - :cite:`curtis`
            - Section 11.3 *The thrust equation*
        - :cite:`kluever`
            - Section 6.2 *Rocket Propulsion Fundamentals*
        - :cite:`sforza`
            - Section 7.2.1 *ROCKET ENGINE THRUST*
        - :cite:`walter`
            - Section 1.1.2 *Total Thrust*

        """
        
        # >>> Validation
                
        error_msg: str | None = sl_validator.validate_attractor(attractor)
        
        if error_msg: sl_logger.logger.warning(error_msg); return None
        
        # >>> Algorithm
        
        T: float = self.thrust.to(u.N)
        
        c: u.Quantity = self.calc_effective_exhaust_velocity(attractor=attractor)
        
        if c <= 0 * u.m / u.s:
            
            error_msg = f"Effective exhaust velocity shall be greater than zero ({c} m/s <= 0 m/s)"
            
            sl_logger.logger.warning(error_msg)
            
            return None
        
        m_dot: u.Quantity = T / c
        
        return m_dot
