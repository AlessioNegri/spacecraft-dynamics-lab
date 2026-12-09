import astropy.units as u
import dataclasses as dc
import numpy as np
import typing as ty

from spacelab.enums import Attractor

@dc.dataclass(frozen=True)
class Body:
    """Physical and orbital properties associated with a celestial body.

    🧮 Attributes

    name : str
        Body name.

    gravitational_constant : u.Quantity
        Standard gravitational parameter :math:`\\mu`.

    equatorial_radius : u.Quantity
        Equatorial radius of the body.

    zonal_harmonic_2 : ty.Optional[u.Quantity]
        Second zonal gravitational harmonic :math:`J_2`, when available.

    flattening : ty.Optional[u.Quantity]
        Geometric flattening of the body, when available.

    rotation_rate : u.Quantity
        Angular rotation rate of the body.

    mass : u.Quantity
        Mass of the body.

    standard_gravity : u.Quantity
        Standard surface gravity near the body.

    sidereal_orbital_period : u.Quantity
        Sidereal orbital period used by the library; zero for the Sun.

    semi_major_axis : u.Quantity
        Semimajor axis of the body's orbit about its primary.
    """
    
    name                    : str = ""
    gravitational_constant  : u.Quantity = 0 * u.km**3 / u.s**2
    equatorial_radius       : u.Quantity = 0 * u.km
    zonal_harmonic_2        : ty.Optional[u.Quantity] = None
    flattening              : ty.Optional[u.Quantity] = None
    rotation_rate           : u.Quantity = 0 * u.rad / u.s
    mass                    : u.Quantity = 0 * u.kg
    standard_gravity        : u.Quantity = 0 * u.m / u.s**2 # ? Near sea level
    sidereal_orbital_period : u.Quantity = 0 * u.s # ? Terrestrial days
    semi_major_axis         : u.Quantity = 0 * u.km

BODIES: dict[Attractor, Body] = {}

BODIES[Attractor.SUN] = Body(
    name=Attractor.SUN,
    gravitational_constant=132_712_440_041.93938 * u.km**3 / u.s**2,
    equatorial_radius=695_700.0 * u.km,
    zonal_harmonic_2=None,
    flattening=None,
    rotation_rate=(2 * np.pi / (25.38 * 86400)) * u.rad / u.s,
    mass=1.98847e30 * u.kg,
    standard_gravity=274 * u.m / u.s**2,
    sidereal_orbital_period=0 * u.day,
    semi_major_axis=0 * u.AU
)

BODIES[Attractor.MERCURY] = Body(
    name=Attractor.MERCURY,
    gravitational_constant=22_031.86855 * u.km**3 / u.s**2,
    equatorial_radius=2_439.7 * u.km,
    zonal_harmonic_2=60e-6 * u.one,
    flattening=0 * u.one,
    rotation_rate=(2 * np.pi / (58.646 * 86400)) * u.rad / u.s,
    mass=3.3011e23 * u.kg,
    standard_gravity=3.7 * u.m / u.s**2,
    sidereal_orbital_period=87.969_100_000 * u.day,
    semi_major_axis=0.387_098 * u.AU
)

BODIES[Attractor.VENUS] = Body(
    name=Attractor.VENUS,
    gravitational_constant=324_858.592 * u.km**3 / u.s**2,
    equatorial_radius=6_051.8 * u.km,
    zonal_harmonic_2=4.458e-6 * u.one,
    flattening=0 * u.one,
    rotation_rate=(-2 * np.pi / (243.025 * 86400)) * u.rad / u.s,  # ? Retrograde
    mass=4.8675e24 * u.kg,
    standard_gravity=8.87 * u.m / u.s**2,
    sidereal_orbital_period=224.701_000_000 * u.day,
    semi_major_axis=0.723_332 * u.AU
)

# ? standard_gravity = 9.8066500 * u.m / u.s**2 => convention for internationally defined standard gravity
# ? standard_gravity = 9.7982876 * u.m / u.s**2 => average gravity over Earth's surface (oblateness, rotation, latitude distribution)

BODIES[Attractor.EARTH] = Body(
    name=Attractor.EARTH,
    gravitational_constant=398_600.4418 * u.km**3 / u.s**2,
    equatorial_radius=6_378.1363 * u.km,
    zonal_harmonic_2=1.08262668e-3 * u.one,
    flattening=1 / 298.257223563 * u.one,
    rotation_rate=7.2921150e-5 * u.rad / u.s,
    mass=5.972168e24 * u.kg,
    standard_gravity=9.80665 * u.m / u.s**2,
    sidereal_orbital_period=365.256_363_004 * u.day,
    semi_major_axis=1 * u.AU # * 149_597_870.7
)

BODIES[Attractor.MOON] = Body(
    name=Attractor.MOON,
    gravitational_constant=4_902.800066 * u.km**3 / u.s**2,
    equatorial_radius=1_737.4 * u.km,
    zonal_harmonic_2=2.03263e-4 * u.one,
    flattening=None,
    rotation_rate=(2 * np.pi / (27.321661 * 86400)) * u.rad / u.s,
    mass=7.34767309e22 * u.kg,
    standard_gravity=1.622 * u.m / u.s**2,
    sidereal_orbital_period=27.321_661_000 * u.day,
    semi_major_axis=0.002_570 * u.AU
)

BODIES[Attractor.MARS] = Body(
    name=Attractor.MARS,
    gravitational_constant=42_828.375214 * u.km**3 / u.s**2,
    equatorial_radius=3_396.19 * u.km,
    zonal_harmonic_2=1.96045e-3 * u.one,
    flattening=1 / 169.8 * u.one,
    rotation_rate=7.0882181e-5 * u.rad / u.s,
    mass=6.4171e23 * u.kg,
    standard_gravity=3.72076 * u.m / u.s**2,
    sidereal_orbital_period=686.980_000_000 * u.day,
    semi_major_axis=1.523_680_550 * u.AU
)

BODIES[Attractor.JUPITER] = Body(
    name=Attractor.JUPITER,
    gravitational_constant=126_686_511.0 * u.km**3 / u.s**2,
    equatorial_radius=71_492.0 * u.km,
    zonal_harmonic_2=1.4697e-2 * u.one,
    flattening=0.06487 * u.one,
    rotation_rate=1.75853e-4 * u.rad / u.s,
    mass=1.8982e27 * u.kg,
    standard_gravity=24.79 * u.m / u.s**2,
    sidereal_orbital_period=4_332.590_000_000 * u.day,
    semi_major_axis=5.203_800 * u.AU
)

BODIES[Attractor.SATURN] = Body(
    name=Attractor.SATURN,
    gravitational_constant=37_931_190.0 * u.km**3 / u.s**2,
    equatorial_radius=60_268.0 * u.km,
    zonal_harmonic_2=1.6298e-2 * u.one,
    flattening=0.09796 * u.one,
    rotation_rate=1.63788e-4 * u.rad / u.s,
    mass=5.6834e26 * u.kg,
    standard_gravity=10.44 * u.m / u.s**2,
    sidereal_orbital_period=10_755.700_000_000 * u.day,
    semi_major_axis=9.582_600 * u.AU
)

BODIES[Attractor.URANUS] = Body(
    name=Attractor.URANUS,
    gravitational_constant=5_793_940.0 * u.km**3 / u.s**2,
    equatorial_radius=25_559.0 * u.km,
    zonal_harmonic_2=3.34343e-3 * u.one,
    flattening=0.02293 * u.one,
    rotation_rate=(-1.01237e-4) * u.rad / u.s,  # ? Retrograde
    mass=8.6810e25 * u.kg,
    standard_gravity=8.69 * u.m / u.s**2,
    sidereal_orbital_period=30_688.500_000_000 * u.day,
    semi_major_axis=19.218_400 * u.AU
)

BODIES[Attractor.NEPTUNE] = Body(
    name=Attractor.NEPTUNE,
    gravitational_constant=6_836_529.0 * u.km**3 / u.s**2,
    equatorial_radius=24_764.0 * u.km,
    zonal_harmonic_2=3.411e-3 * u.one,
    flattening=0.01708 * u.one,
    rotation_rate=1.08339e-4 * u.rad / u.s,
    mass=1.02413e26 * u.kg,
    standard_gravity=11.15 * u.m / u.s**2,
    sidereal_orbital_period=60_195.000_000_000 * u.day,
    semi_major_axis=30.110 * u.AU
)

BODIES[Attractor.PLUTO] = Body(
    name=Attractor.PLUTO,
    gravitational_constant=871.9 * u.km**3 / u.s**2,
    equatorial_radius=1_151.0 * u.km,
    zonal_harmonic_2=None,
    flattening=None,
    rotation_rate=(-1.138e-5) * u.rad / u.s,
    mass=1.303e22 * u.kg,
    standard_gravity=0.62 * u.m / u.s**2,
    sidereal_orbital_period=90_560.000_000_000 * u.day,
    semi_major_axis=39.482 * u.AU
)
