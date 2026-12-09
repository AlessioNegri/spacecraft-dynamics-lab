import astropy.time as time
import astropy.units as u
import numpy as np
import scipy.integrate as ode
import typing as ty

import spacelab.bodies as sl_bodies
import spacelab.models.orbital_elements as sl_orbital_elements
import spacelab.models.results as sl_results
import spacelab.n_body_models.lagrange_coefficients as sl_lagrange_coefficients
import spacelab.orbit.representation as sl_representation
import spacelab.perturbations.drag as sl_drag
import spacelab.perturbations.gravity as sl_gravity
import spacelab.perturbations.solar_radiation_pressure as sl_solar_radiation_pressure
import spacelab.perturbations.third_body_gravity as sl_third_body_gravity
import spacelab.utils.angle as sl_angle
import spacelab.utils.logger as sl_logger
import spacelab.utils.validator as sl_validator

class Orbit():
    """
    This class implements a **Perturbed Orbit** model, which is based on the two-body problem.
    
    🧮 **Attributes**
        
        not_ready_message : str
            Message returned when the orbit object is not ready.

        ready : bool
            Orbit readiness flag.

        attractor : sl_bodies.Attractor
            Central attractor.

        timestamp : float
            Epoch expressed as a timestamp.

        position : np.ndarray
            Initial position vector.

        velocity : np.ndarray
            Initial velocity vector.

        ballistic_coefficient_drag : u.Quantity
            Drag ballistic coefficient :math:`C_D A / m`.

        ballistic_coefficient_srp : u.Quantity
            Solar radiation pressure ballistic coefficient :math:`C_R A_s / m`.

        use_atmospheric_drag : bool
            Enables atmospheric drag.

        use_gravitational_perturbation : bool
            Enables gravity field perturbations.

        use_solar_radiation_pressure : bool
            Enables solar radiation pressure.

        use_lunar_gravity : bool
            Enables Moon third-body gravity.

        use_solar_gravity : bool
            Enables Sun third-body gravity.
    
    📌 **Notes**
    
    *Special perturbation methods* numerically integrate the perturbed two-body equations of motion
    in order to determine the satellite's position and velocity at later times. However, the
    perturbed orbit obtained through numerical integration is a specific (or special) case that is
    only valid for the given initial conditions and parameters that model the perturbing
    acceleration. *Cowell's formulation* (or *Cowell's method*) is a special perturbation method and
    obtains the perturbed orbit by direct numerical integration. *General perturbation* methods
    reformulate the perturbed equations of motion using simplifying approximations so that they may
    be analytically integrated.
    
    📖 **References**
    
    - :cite:`curtis`
        - Chapter 12 *Introduction to Orbital Perturbations*
    - :cite:`kluever`
        - Chapter 5 *Non-Keplerian Motion*
    - :cite:`walter`
        - Chapter 12 *Orbit Perturbations*
    """
    
    def __init__(self):
        """Constructor"""
        
        self.not_ready_message: str = "'Orbit' object is not ready"
        
        self.ready: bool = False
        
        self.attractor: sl_bodies.Attractor = sl_bodies.Attractor.EARTH
        
        self.timestamp: time.Time = time.Time('1970-01-01T00:00:00', format='isot', scale='utc')
        
        self.position: np.ndarray = np.zeros(3)
        
        self.velocity: np.ndarray = np.zeros(3)
        
        self.ballistic_coefficient_drag: u.Quantity = 0 * u.m**2 / u.kg # * (C_D * A / m)
        
        self.ballistic_coefficient_srp: u.Quantity = 0 * u.m**2 / u.kg # * (C_R * A_s / m)
        
        self.use_atmospheric_drag: bool = False
        
        self.use_gravitational_perturbation: bool = False
        
        self.use_solar_radiation_pressure: bool = False
        
        self.use_lunar_gravity: bool = False
        
        self.use_solar_gravity: bool = False
    
    # --- PUBLIC ---
    
    def init(
        self,
        attractor: sl_bodies.Attractor,
        position: u.Quantity,
        velocity: u.Quantity,
        timestamp: time.Time = time.Time('1970-01-01T00:00:00', format='isot', scale='utc'),
        ballistic_coefficient_drag: u.Quantity = 0 * u.m**2 / u.kg,
        ballistic_coefficient_srp: u.Quantity = 0 * u.m**2 / u.kg) -> None:
        """
        Initializes the parameters for the propagation of the perturbed orbit.

        :param attractor: Main attractor
        :type attractor: sl_bodies.Attractor
        :param position: Position vector
        :type position: u.Quantity
        :param velocity: Velocity vector
        :type velocity: u.Quantity
        :param timestamp: Timestamp, defaults to 01/01/1970
        :type timestamp: float, optional
        :param ballistic_coefficient_drag: Ballistic coefficient for Drag, defaults to 0 * u.m**2 / u.kg
        :type ballistic_coefficient_drag: u.Quantity, optional
        :param ballistic_coefficient_srp: Ballistic coefficient for Solar Radiation Pressure, defaults to 0 * u.m**2 / u.kg
        :type ballistic_coefficient_srp: u.Quantity, optional
        """
        
        self.ready = False
        
        # >>> Validation
        
        # * attractor
        
        err_msg: str | None = sl_validator.validate_attractor(attractor)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * position
        
        err_msg = sl_validator.validate_quantity_vector("position", position, u.km, 3)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * velocity
        
        err_msg = sl_validator.validate_quantity_vector("velocity", velocity, u.km / u.s, 3)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * timestamp
        
        err_msg = sl_validator.validate_time("timestamp", timestamp)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * ballistic_coefficient_drag
        
        err_msg = sl_validator.validate_quantity("ballistic_coefficient_drag", ballistic_coefficient_drag, u.m**2 / u.kg)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * ballistic_coefficient_srp
        
        err_msg = sl_validator.validate_quantity("ballistic_coefficient_srp", ballistic_coefficient_srp, u.m**2 / u.kg)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # >>> Initialization
        
        self.ready = True
        
        self.attractor = attractor
        
        self.timestamp = timestamp
        
        self.position = position.to(u.km).to_value()
        
        self.velocity = velocity.to(u.km / u.s).to_value()
        
        self.ballistic_coefficient_drag = ballistic_coefficient_drag
        
        self.ballistic_coefficient_srp = ballistic_coefficient_srp
        
    def choose_perturbations(
        self,
        atmospheric_drag: bool = False,
        gravitational_perturbation: bool = False,
        solar_radiation_pressure: bool = False,
        lunar_gravity: bool = False,
        solar_gravity: bool = False) -> None:
        """
        Select the perturbations to use in the simulation

        :param atmospheric_drag: Activate atmospheric drag perturbation, defaults to False
        :type atmospheric_drag: bool, optional
        :param gravitational_perturbation: Activate gravitational perturbation, defaults to False
        :type gravitational_perturbation: bool, optional
        :param solar_radiation_pressure: Activate Solar Radiation Pressure (SRP) perturbation, defaults to False
        :type solar_radiation_pressure: bool, optional
        :param lunar_gravity: Activate lunar gravity perturbation, defaults to False
        :type lunar_gravity: bool, optional
        :param solar_gravity: Activate solar gravity perturbation, defaults to False
        :type solar_gravity: bool, optional
        """
        
        # >>> Validation
        
        # * atmospheric_drag
        
        err_msg: str | None = sl_validator.validate_type("atmospheric_drag", atmospheric_drag, bool)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * gravitational_perturbation
        
        err_msg = sl_validator.validate_type("gravitational_perturbation", gravitational_perturbation, bool)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * solar_radiation_pressure
        
        err_msg = sl_validator.validate_type("solar_radiation_pressure", solar_radiation_pressure, bool)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * lunar_gravity
        
        err_msg = sl_validator.validate_type("lunar_gravity", lunar_gravity, bool)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # * solar_gravity
        
        err_msg = sl_validator.validate_type("solar_gravity", solar_gravity, bool)
        
        if err_msg: sl_logger.logger.warning(err_msg); return
        
        # >>> Initialization

        self.use_atmospheric_drag = atmospheric_drag
        
        self.use_gravitational_perturbation = gravitational_perturbation
        
        self.use_solar_radiation_pressure = solar_radiation_pressure
        
        self.use_lunar_gravity = lunar_gravity
        
        self.use_solar_gravity = solar_gravity
    
    def propagate_cowell_for(self, delta: time.TimeDelta) -> sl_results.ResultOP:
        """
        Propagates the orbit with the selected perturbations using Cowell's method.

        :param delta: Delta time for propagation
        :type delta: time.TimeDelta
        :return: Integration result
        :rtype: sl_results.ResultOP
        """
        
        result = sl_results.ResultOP(success=False)
        
        # >>> Validation
        
        # * delta
        
        err_msg: str | None = sl_validator.validate_time_delta("delta", delta)
        
        if err_msg: sl_logger.logger.warning(err_msg); return result
        
        if not self.ready:
            
            sl_logger.logger.error(self.not_ready_message)
            
            return result
        
        # >>> Algorithm
        
        solution: dict = ode.solve_ivp(
            fun=self._equations_relative_motion_cowell,
            t_span=[0, delta.to_value(u.s)],
            y0=np.concat([self.position, self.velocity]),
            method='RK45',
            args=(),
            rtol=1e-10,
            atol=1e-12)
        
        result.success = solution['success']
        result.time = solution['t'] * u.s
        result.position_x = solution['y'][0, :] * u.km
        result.position_y = solution['y'][1, :] * u.km
        result.position_z = solution['y'][2, :] * u.km
        result.velocity_x = solution['y'][3, :] * u.km / u.s
        result.velocity_y = solution['y'][4, :] * u.km / u.s
        result.velocity_z = solution['y'][5, :] * u.km / u.s
        
        return result
    
    def propagate_encke_for(self, delta: time.TimeDelta, step: time.TimeDelta) -> sl_results.ResultOP:
        """
        Propagates the orbit with the selected perturbations using Encke's method.

        :param delta: Delta time for propagation
        :type delta: time.TimeDelta
        :param step: Time step between 0 and delta
        :type step: time.TimeDelta
        :return: Integration result
        :rtype: sl_results.ResultOP
        """
        
        result = sl_results.ResultOP(success=False)
        
        # >>> Validation
        
        # * delta
        
        err_msg: str | None = sl_validator.validate_time_delta("delta", delta)
        
        if err_msg: sl_logger.logger.warning(err_msg); return result
        
        # * step
        
        err_msg = sl_validator.validate_time_delta("step", step)
        
        if err_msg: sl_logger.logger.warning(err_msg); return result
        
        if not self.ready:
            
            sl_logger.logger.error(self.not_ready_message)
            
            return result
        
        if step >= delta:
            
            sl_logger.logger.error("'step' must be smaller than 'delta'")
        
            return result
        
        # >>> Algorithm
        
        # ? 1. Initial conditions
        
        r_0: np.ndarray = self.position
        v_0: np.ndarray = self.velocity
        
        dr_0: np.ndarray = np.zeros(shape=(3))
        dv_0: np.ndarray = np.zeros(shape=(3))
        
        oe_0: sl_orbital_elements.OrbitalElements = sl_representation.cartesian_to_keplerian(
            attractor=self.attractor, position=r_0 * u.km, velocity=v_0 * u.km / u.s)
        
        max_step: float = oe_0.calc_orbital_period(attractor=self.attractor).to_value(u.s) / 100.0
        
        times: np.ndarray = np.arange(start=step.to_value(u.s), stop=delta.to_value(u.s), step=step.to_value(u.s))
        
        # ? 2. Compute the first osculating state vector
        
        r_osc, v_osc = sl_lagrange_coefficients.propagate_position_velocity(
            attractor=self.attractor,
            initial_position=r_0 * u.km,
            initial_velocity=v_0 * u.km / u.s,
            delta_time=step)
        
        state_vector: ty.List[np.ndarray] = [np.concat([r_0, v_0])]
        
        orbital_elements: ty.List[sl_orbital_elements.OrbitalElements] = [oe_0]
        
        # ? 3. Cycle over the time array
        
        for t in times:
            
            # ? a. Integrate perturbed motion
            
            solution: dict = ode.solve_ivp(
                fun=self._equations_relative_motion_encke,
                t_span=[t, t + step.to_value(u.s)],
                y0=np.concat([dr_0, dv_0]),
                method='RK45',
                args=(r_osc.to_value(u.km), v_osc.to_value(u.km / u.s)),
                rtol=1e-8,
                atol=1e-8,
                max_step=max_step)
            
            if not solution['success']:
                
                sl_logger.logger.error(solution['message'])
                
                return result
            
            # ? b. Evaluate new osculating state vector
            
            r_osc, v_osc = sl_lagrange_coefficients.propagate_position_velocity(
                attractor=self.attractor,
                initial_position=r_0 * u.km,
                initial_velocity=v_0 * u.km / u.s,
                delta_time=step)
        
            r_0 = r_osc.to_value(u.km) + solution['y'][:3, -1]
            v_0 = v_osc.to_value(u.km / u.s) + solution['y'][3:, -1]
            
            state_vector.append(np.concat([r_0, v_0]))
            
            # ? c. Calculates osculating orbital elements
            
            oe: sl_orbital_elements.OrbitalElements = sl_representation.cartesian_to_keplerian(
                attractor=self.attractor, position=r_0 * u.km, velocity=v_0 * u.km / u.s)
            
            orbital_elements.append(oe)
        
        # ? Result
        
        result.success = solution['success']
        result.time = times * u.s
        result.position_x = np.array([sv[0] for sv in state_vector]) * u.km
        result.position_y = np.array([sv[1] for sv in state_vector]) * u.km
        result.position_z = np.array([sv[2] for sv in state_vector]) * u.km
        result.velocity_x = np.array([sv[3] for sv in state_vector]) * u.km / u.s
        result.velocity_y = np.array([sv[4] for sv in state_vector]) * u.km / u.s
        result.velocity_z = np.array([sv[5] for sv in state_vector]) * u.km / u.s
        result.orbital_elements = orbital_elements
        
        return result
    
    def propagate_gauss_for(self, delta: time.TimeDelta) -> sl_results.ResultOP:
        """
        Propagates the orbit with the selected perturbations using Gauss variational method.

        :param delta: Delta time for propagation
        :type delta: time.TimeDelta
        :return: Integration result
        :rtype: sl_results.ResultOP
        """
        result = sl_results.ResultOP(success=False)
        
        # >>> Validation
        
        # * delta
        
        err_msg: str | None = sl_validator.validate_time_delta("delta", delta)
        
        if err_msg: sl_logger.logger.warning(err_msg); return result
        
        if not self.ready:
            
            sl_logger.logger.error(self.not_ready_message)
            
            return result
        
        # >>> Algorithm
        
        oe_0: sl_orbital_elements.OrbitalElements = sl_representation.cartesian_to_keplerian(
            attractor=self.attractor, position=self.position * u.km, velocity=self.velocity * u.km / u.s)
        
        solution: dict = ode.solve_ivp(
            fun=self._equations_relative_motion_gauss_variational,
            t_span=[0, delta.to_value(u.s)],
            y0=np.array([
                oe_0.specific_angular_momentum.to_value(u.km**2 / u.s),
                oe_0.eccentricity.to_value(u.one),
                oe_0.true_anomaly.to_value(u.rad),
                oe_0.right_ascension_of_ascending_node.to_value(u.rad),
                oe_0.inclination.to_value(u.rad),
                oe_0.argument_of_periapsis.to_value(u.rad)]),
                method='RK45',
                args=(),
                rtol=1e-8,
                atol=1e-8)
        
        result.success = solution['success']
        result.time = solution['t'] * u.s
        result.orbital_elements = []
        
        for idx, _ in enumerate(solution['t']):
            
            solution_idx: np.ndarray = solution['y'][:, idx]
            
            oe_idx = sl_orbital_elements.OrbitalElements(
                specific_angular_momentum=solution_idx[0] * u.km**2 / u.s,
                eccentricity=solution_idx[1] * u.one,
                inclination=(solution_idx[4] * u.rad).to(u.deg),
                right_ascension_of_ascending_node=(solution_idx[3] * u.rad).to(u.deg),
                argument_of_periapsis=(solution_idx[5] * u.rad).to(u.deg),
                true_anomaly=(solution_idx[2] * u.rad).to(u.deg))
            
            oe_idx.calc_semimajor_axis(attractor=self.attractor)
            
            result.orbital_elements.append(oe_idx)
        
        return result
    
    # --- PRIVATE ---
    
    def _equations_relative_motion_cowell(self, t: float, X: np.ndarray) -> np.ndarray:
        """
        Equations of motion with perturbations using **Cowell's method**.
        
        :param t: Time (included for ODE solver compatibility)
        :type t: float
        :param X: State vector :math:`[\\vec{r} = (x, y, z), \\vec{v} = (v_x, v_y, v_z)]`
        :type X: np.ndarray
        :param orbit_parameters: Precomputed CR3BP parameters
        :type orbit_parameters: sl_orbit_parameters.OrbitParametersCR3BP
        :return: Time derivative :math:`\\dot{x}`
        :rtype: np.ndarray
        
        📌 **Notes**
        
        Philip H. Cowell was a British astronomer who derived the method of direct numerical integration of the
        perturbed two-body problem.
        
        This function integrates the full Cartesian equations of motion under a central gravitational field, augmented
        by optional perturbing accelerations:
        
        .. math::

            \\begin{aligned}
        
            \\frac{dx}{dt}   &= v_x
            
            \\frac{dy}{dt}   &= v_y
            
            \\frac{dz}{dt}   &= v_z

            \\frac{dv_x}{dt} &= - \\mu \\frac{x}{r^3} + p_x
                                                    
            \\frac{dv_y}{dt} &= - \\mu \\frac{y}{r^3} + p_y
            
            \\frac{dv_z}{dt} &= - \\mu \\frac{z}{r^3} + p_z
            
            \\end{aligned}

        where :math:`\\mu` is the gravitational parameter of the attractor, and :math:`\\mathbf{p}` is the acceleration
        vector of the sum of all perturbing forces.
        
        The orbital elements calculated from the state vector here derived describe the *osculating orbit*, not the
        perturbed orbit. The osculating orbit is the two-body trajectory that would be followed after time *t* if at
        that instant the perturbing acceleration were to suddenly vanish.

        When enabled, the following perturbations are added:

        1. Atmospheric drag
        2. Gravitational perturbation
        
        The total perturbing acceleration is :math:`\\mathbf{p} = \\mathbf{a}_{drag} + \\mathbf{a}_{J2}`
        
        📖 **References**
        
        - :cite:`curtis`
            - Section 12.2 *Cowell's method*
        - :cite:`walter`
            - Section 12.1 *Problem Setting*
            - Section 12.1.2 *Osculating Orbits*
            - Section 12.2.4 *Numerical Perturbation Methods*
        """
        
        # ? Data
        
        x, y, z, v_x, v_y, v_z = X
        
        r: float = np.sqrt(x**2 + y**2 + z**2)
        
        mu: float = sl_bodies.BODIES[self.attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
        
        # ? Perturbations
        
        p_atm_drag: np.ndarray = np.zeros(shape=(3))
        
        p_gra_per: np.ndarray = np.zeros(shape=(3))
        
        if self.use_atmospheric_drag:
            
            p_atm_drag = sl_drag.perturbing_acceleration_gef(
                attractor=self.attractor,
                spacecraft_position=X[:3] * u.km,
                spacecraft_velocity=X[3:] * u.km / u.s,
                ballistic_coefficient=self.ballistic_coefficient_drag).to_value(u.km / u.s**2)
            
        if self.use_gravitational_perturbation:
            
            p_gra_per = sl_gravity.perturbing_acceleration_gef(
                attractor=self.attractor,
                spacecraft_position=X[:3] * u.km).to_value(u.km / u.s**2)
        
        # * Perturbing acceleration
        p: np.ndarray = p_atm_drag + p_gra_per
        
        # ? ODE
        
        dx_dt = np.zeros(shape=(6))
        
        dx_dt[0] = v_x
        dx_dt[1] = v_y
        dx_dt[2] = v_z
        dx_dt[3] = - (mu / r**3) * x + p[0]
        dx_dt[4] = - (mu / r**3) * y + p[1]
        dx_dt[5] = - (mu / r**3) * z + p[2]
        
        return dx_dt
    
    def _equations_relative_motion_encke(
        self,
        t: float,
        X: np.ndarray,
        osculating_position: np.ndarray,
        osculating_velocity: np.ndarray) -> np.ndarray:
        """
        Equations of motion with perturbations using **Encke's method**.
        
        :param t: Time (included for ODE solver compatibility)
        :type t: float
        :param X: State vector :math:`[\\vec{dr} = (dx, dy, dz), \\vec{dv} = (dv_x, dv_y, dv_z)]` (deviation)
        :type X: np.ndarray
        :param osculating_position: Osculating (unperturbed) position vector
        :type osculating_position: np.ndarray
        :param osculating_velocity: Osculating (unperturbed) velocity vector
        :type osculating_velocity: np.ndarray
        :return: Time derivative :math:`\\dot{x}`
        :rtype: np.ndarray
        
        📌 **Notes**
        
        In the method developed originally by the German astronomer Johann Franz Encke, the two-body motion due solely
        to the primary attractor is treated separately from that due to the perturbation, through a method called
        *rectification*.
        
        Encke's formulation integrates the deviation between the true perturbed trajectory and a reference *osculating*
        two-body orbit. The true spacecraft state is reconstructed as the sum of the osculating part plus the deviation.

        The unperturbed two-body acceleration is evaluated at the *osculating* radius:

        .. math::
            
            \\mathbf{a}_{2-body} = - \\mu \\cdot \\frac{\\mathbf{r}_{osc}}{||\\mathbf{r}_{osc}||^3}

        Encke's method introduces a correction term to avoid subtracting nearly equal numbers when computing the
        perturbed acceleration.

        .. math::
        
            q = \\frac{dr \\cdot (2 \\mathbf{r}_{sc} - \\mathbf{dr}) }{r^2}

            F(q) = \\frac{q^2 - 3q + 3}{1 + (1 - q)^{3/2}} \\cdot q

        The corrected gravitational term becomes:

        .. math::
        
            \\mathbf{a}_{encke} = - \\frac{\\mu}{||\\mathbf{r}_{osc}||^3} \\cdot [ \\mathbf{dr} - F(q) \\cdot \\mathbf{r}_{sc} ]

        When enabled, the following perturbations are added:
        
        1. Atmospheric drag
        2. Gravitational perturbation
        
        The total perturbing acceleration is :math:`\\mathbf{p} = \\mathbf{a}_{drag} + \\mathbf{a}_{J2}`

        The complete Encke equations are:
        
        .. math::
        
            \\begin{aligned}
        
            \\frac{dx}{dt}   &= v_x
            
            \\frac{dy}{dt}   &= v_y
            
            \\frac{dz}{dt}   &= v_z

            \\frac{dv_x}{dt} &= - \\frac{\\mu}{r_{osc}^3} \\cdot (dr_x - F(q) \\cdot x_{sc}) + p_x
                                                    
            \\frac{dv_y}{dt} &= - \\frac{\\mu}{r_{osc}^3} \\cdot (dr_y - F(q) \\cdot y_{sc}) + p_y
            
            \\frac{dv_z}{dt} &= - \\frac{\\mu}{r_{osc}^3} \\cdot (dr_z - F(q) \\cdot z_{sc}) + p_z
            
            \\end{aligned}
        
        📖 **References**
        
        - :cite:`curtis`
            - Section 12.3 *Encke's method*
        - :cite:`walter`
            - Section 12.2 *Gravitational Perturbations*
            - Section 12.2.4 *Numerical Perturbation Methods*
        """
        
        # ? Data
        
        dr, dv = X[:3], X[3:]
        
        mu: float = sl_bodies.BODIES[self.attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
        
        # >>> Osculating state on the perturbed orbit
        
        # * Spacecraft position
        r_sc: np.ndarray = osculating_position + dr
        
        # * Spacecraft velocity
        v_sc: np.ndarray = osculating_velocity + dv
        
        r: float = np.linalg.norm(r_sc)
        
        # >>> Perturbations
        
        p_atm_drag: np.ndarray = np.zeros(shape=(3))
        
        p_gra_per: np.ndarray = np.zeros(shape=(3))
        
        if self.use_atmospheric_drag:
            
            p_atm_drag = sl_drag.perturbing_acceleration_gef(
                attractor=self.attractor,
                spacecraft_position=r_sc * u.km,
                spacecraft_velocity=v_sc * u.km / u.s,
                ballistic_coefficient=self.ballistic_coefficient_drag).to_value(u.km / u.s**2)
            
        if self.use_gravitational_perturbation:
            
            p_gra_per = sl_gravity.perturbing_acceleration_gef(
                attractor=self.attractor,
                spacecraft_position=r_sc * u.km).to_value(u.km / u.s**2)
        
        # * Perturbing acceleration
        p: np.ndarray = p_atm_drag + p_gra_per
        
        # ? Difference between nearly equal numbers
        
        F: callable = lambda q: float((q**2 - 3 * q + 3) / (1 + (1 - q)**(3/2)) * q)
        
        q: float = (np.dot(dr, (2 * r_sc - dr)) / r**2)
        
        # ? ODE
        
        dx_dt = np.zeros(shape=(6))
        
        dx_dt[0] = dv[0]
        dx_dt[1] = dv[1]
        dx_dt[2] = dv[2]
        dx_dt[3] = - (mu / np.linalg.norm(osculating_position)**3) * (dr[0] - F(q) * r_sc[0]) + p[0]
        dx_dt[4] = - (mu / np.linalg.norm(osculating_position)**3) * (dr[1] - F(q) * r_sc[1]) + p[1]
        dx_dt[5] = - (mu / np.linalg.norm(osculating_position)**3) * (dr[2] - F(q) * r_sc[2]) + p[2]
        
        return dx_dt
    
    def _equations_relative_motion_gauss_variational(self, t : float, X : np.ndarray) -> np.ndarray:
        """
        Equations of motion with perturbations using **Gauss variational equations** (**GVEs**).
        
        :param t: Time (included for ODE solver compatibility)
        :type t: float
        :param X: State vector :math:`[h, e, \\theta, \\Omega, i, \\omega]`
        :type X: np.ndarray
        :return: Time derivative :math:`\\dot{x}`
        :rtype: np.ndarray
        
        📌 **Notes**
        
        Gauss developed a form of the variation of parameters where the perturbing accelerations are
        expressed in a satellite-based coordinate frame that moves with the vehicle. Gauss'
        variation of parameters can handle conservative and non-conservative perturbations; the only
        constraint is that the perturbing accelerations must be expressed in terms of a
        satellite-fixed frame.
        
        This function integrates the time evolution of the classical orbital elements under the influence of perturbing
        accelerations expressed in the Local-Vertical/Local-Horizontal (LVLH) frame, also known as the RSW frame:

            :math:`\\hat{\\mathbf{r}}`: radial unit vector (LV)
            :math:`\\hat{\\mathbf{s}}`: along-track / transverse unit vector (LH)
            :math:`\\hat{\\mathbf{w}}`: orbit-normal unit vector

        The Gauss variational equations in the RSW frame are:

        .. math::
        
            \\begin{aligned}
        
            \\frac{dh}{dt}       &= r p_s

            \\frac{de}{dt}       &= \\frac{h}{\\mu} \\sin\\theta p_r + \\frac{1}{\\mu h} \\left[(h^2 + \\mu r) 
                \\cos\\theta + \\mu e r \\right] p_s

            \\frac{d\\theta}{dt} &= \\frac{h}{r^2} + \\frac{1}{eh} \\left[ \\frac{h^2}{\\mu}\\cos\\theta p_r - 
                \\left( r + \\frac{h^2}{\\mu} \\right) \\sin\\theta p_s \\right]

            \\frac{d\\Omega}{dt} &= \\frac{r}{h\\sin i} \\sin(\\omega + \\theta) p_w

            \\frac{di}{dt}       &= \\frac{r}{h} \\cos(\\omega + \\theta) p_w

            \\frac{d\\omega}{dt} &= - \\frac{1}{eh} \\left[\\frac{h^2}{\\mu}\\cos\\theta p_r - 
                \\left(r + \\frac{h^2}{\\mu}\\right) \\sin\\theta p_s \\right] - \\frac{r}{h\\tan i} \\sin(\\omega + \\theta) p_w
            
            \\end{aligned}

        where :math:`(p_r, p_s, p_w)` are the perturbing accelerations projected onto the RSW frame.

        When enabled, the following perturbations are added:

        1. Atmospheric drag
        2. Gravitational perturbation
        3. Solar radiation pressure
        4. Third-body gravity (Moon, Sun)

        All angles are wrapped into their canonical domains to avoid numerical drift.
        
        📖 **References**
        
        - :cite:`curtis`
            - Section 12.7 *Gauss variational equations*
        - :cite:`kluever`
            - Section 5.4 *Gauss' Variation of Parameters*
        - :cite:`walter`
            - Section 12.1 *Problem Setting*
            - Section 12.1.3 *Gaussian Variational Equations*
        """
        
        # ? Data
        
        h, ecc, ta, raan, inc, argp = X
        
        # print((raan * u.rad).to(u.deg), (argp * u.rad).to(u.deg))
        
        if ecc < 0: ecc = 0.0
        
        ecc = max(abs(ecc), 1e-8)
        
        if not np.isfinite(ta): ta = 0.0
        if not np.isfinite(raan): raan = 0.0
        if not np.isfinite(inc): inc = 0.0
        if not np.isfinite(argp): argp = 0.0
        
        ta = sl_angle.wrap_angle(angle=ta * u.rad, low=0 * u.rad, high=2 * np.pi * u.rad).to_value(u.rad)
        raan = sl_angle.wrap_angle(angle=raan * u.rad, low=0 * u.rad, high=2 * np.pi * u.rad).to_value(u.rad)
        inc = sl_angle.wrap_angle(angle=inc * u.rad, low=-0.5 * np.pi * u.rad, high=0.5 * np.pi * u.rad).to_value(u.rad)
        argp = sl_angle.wrap_angle(angle=argp * u.rad, low=0 * u.rad, high=2 * np.pi * u.rad).to_value(u.rad)
        
        # * Argument of latitude
        aol: float = sl_angle.wrap_angle(angle=(argp + ta) * u.rad, low=0 * u.rad, high=2 * np.pi * u.rad).to_value(u.rad)
        
        oe = sl_orbital_elements.OrbitalElements(
            specific_angular_momentum=h * u.km ** 2 / u.s,
            eccentricity=ecc * u.dimensionless_unscaled,
            inclination=inc * u.rad,
            right_ascension_of_ascending_node=raan * u.rad,
            argument_of_periapsis=argp * u.rad,
            true_anomaly=ta * u.rad)
        
        mu: float = sl_bodies.BODIES[self.attractor].gravitational_constant.to_value(u.km**3 / u.s**2)
        
        r: float = h**2 / (mu * (1 + ecc * np.cos(ta)))
        
        # ? Perturbations (R = radial, S = horizon, W = normal)
        
        p_r: float = 0.0
        p_s: float = 0.0
        p_w: float = 0.0
        
        # * Spacecraft
        r_sc, v_sc = sl_representation.keplerian_to_cartesian(attractor=self.attractor, orbital_elements=oe)
        
        if self.use_atmospheric_drag:
            
            p_drag: u.Quantity = sl_drag.perturbing_acceleration_rsw(
                attractor=self.attractor,
                spacecraft_position=r_sc,
                spacecraft_velocity=v_sc,
                ballistic_coefficient=self.ballistic_coefficient_drag,
                flight_path_angle=np.arctan(ecc * np.sin(ta) / ( 1 + ecc * np.cos(ta))) * u.rad
            )
            
            p_r += p_drag[0].to_value(u.km / u.s**2)
            p_s += p_drag[1].to_value(u.km / u.s**2)
            p_w += p_drag[2].to_value(u.km / u.s**2)
        
        if self.use_gravitational_perturbation:
            
            p_gra_per: u.Quantity = sl_gravity.perturbing_acceleration_rsw(
                attractor=self.attractor,
                spacecraft_position=r_sc,
                inclination=inc * u.rad,
                argument_of_latitude=aol * u.rad)
            
            p_r += p_gra_per[0].to_value(u.km / u.s**2)
            p_s += p_gra_per[1].to_value(u.km / u.s**2)
            p_w += p_gra_per[2].to_value(u.km / u.s**2)
        
        if self.use_solar_radiation_pressure:
            
            p_srp: u.Quantity = sl_solar_radiation_pressure.perturbing_acceleration_rsw(
                attractor=self.attractor,
                spacecraft_position=r_sc,
                ballistic_coefficient=self.ballistic_coefficient_srp,
                inclination=inc * u.rad,
                right_ascension_ascending_node=raan * u.rad,
                argument_of_latitude=aol * u.rad,
                timestamp=self.timestamp + t * u.s)
            
            p_r += p_srp[0].to_value(u.km / u.s**2)
            p_s += p_srp[1].to_value(u.km / u.s**2)
            p_w += p_srp[2].to_value(u.km / u.s**2)
        
        if self.use_lunar_gravity:
            
            p_moon: u.Quantity = sl_third_body_gravity.perturbing_acceleration_rsw(
                attractor=sl_bodies.Attractor.MOON,
                spacecraft_position=r_sc,
                spacecraft_velocity=v_sc,
                timestamp=self.timestamp + t * u.s)
            
            p_r += p_moon[0].to_value(u.km / u.s**2)
            p_s += p_moon[1].to_value(u.km / u.s**2)
            p_w += p_moon[2].to_value(u.km / u.s**2)
        
        if self.use_solar_gravity:
            
            p_sun: u.Quantity = sl_third_body_gravity.perturbing_acceleration_rsw(
                attractor=sl_bodies.Attractor.SUN,
                spacecraft_position=r_sc,
                spacecraft_velocity=v_sc,
                timestamp=self.timestamp + t * u.s)
            
            p_r += p_sun[0].to_value(u.km / u.s**2)
            p_s += p_sun[1].to_value(u.km / u.s**2)
            p_w += p_sun[2].to_value(u.km / u.s**2)
        
        # ? ODE
        
        dx_dt = np.zeros(shape=(6))
        
        # * Specific angular momentum
        dx_dt[0] = r * p_s
        # * Eccentricity
        dx_dt[1] = h / mu * np.sin(ta) * p_r + 1 / (mu * h) * ((h**2 + mu * r) * np.cos(ta) + mu * ecc * r) * p_s
        # * True anomaly
        dx_dt[2] = h / r**2 + 1 / (ecc * h) * (h**2 / mu * np.cos(ta) * p_r - (r + h**2 / mu) * np.sin(ta) * p_s)
        # * Right Ascension of Ascending Node
        dx_dt[3] = r / (h * np.sin(inc)) * np.sin(argp + ta) * p_w
        # * Inclination
        dx_dt[4] = r / h * np.cos(argp + ta) * p_w
        # * Argument of periapsis
        dx_dt[5] = -1 / (ecc * h) * (h**2 / mu * np.cos(ta) * p_r - (r + h**2 / mu) * np.sin(ta) * p_s) - \
            r * np.sin(argp + ta) / (h * np.tan(inc)) * p_w
        
        return dx_dt
