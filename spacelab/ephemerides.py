import astropy.units as u
import dataclasses as dc
import typing as ty

from spacelab.enums import Attractor

@dc.dataclass(frozen=True)
class PlanetaryOrbitalElements:
    """Planetary orbital elements at the reference epoch.

    🧮 Attributes

    semi_major_axis : u.Quantity
        Semimajor axis :math:`a`.

    eccentricity : u.Quantity
        Orbital eccentricity :math:`e`.

    inclination : u.Quantity
        Orbital inclination :math:`i`.

    right_ascension_of_ascending_node : u.Quantity
        Right ascension of the ascending node :math:`\\Omega`.

    longitude_of_perihelion : u.Quantity
        Longitude of perihelion :math:`\\varpi`.

    mean_longitude : u.Quantity
        Mean longitude :math:`L`.
    """
    
    semi_major_axis: u.Quantity
    eccentricity: u.Quantity
    inclination: u.Quantity
    right_ascension_of_ascending_node: u.Quantity
    longitude_of_perihelion: u.Quantity # ? argument of perihelion + right ascension of ascending node
    mean_longitude: u.Quantity # ? longitude of perihelion + mean anomaly

@dc.dataclass(frozen=True)
class PlanetaryOrbitalElementsCentennialRates:
    """Secular rates of planetary orbital elements per Julian century.

    🧮 Attributes

    semi_major_axis : u.Quantity
        Rate of change of the semimajor axis :math:`\\dot{a}`.

    eccentricity : u.Quantity
        Rate of change of eccentricity :math:`\\dot{e}`.

    inclination : u.Quantity
        Rate of change of inclination :math:`\\dot{i}`.

    right_ascension_of_ascending_node : u.Quantity
        Rate of change of the right ascension of the ascending node :math:`\\dot{\\Omega}`.

    longitude_of_perihelion : u.Quantity
        Rate of change of the longitude of perihelion :math:`\\dot{\\varpi}`.

    mean_longitude : u.Quantity
        Rate of change of the mean longitude :math:`\\dot{L}`.
    """
    
    semi_major_axis: u.Quantity
    eccentricity: u.Quantity
    inclination: u.Quantity
    right_ascension_of_ascending_node: u.Quantity
    longitude_of_perihelion: u.Quantity # ? argument of perihelion + right ascension of ascending node
    mean_longitude: u.Quantity # ? longitude of perihelion + mean anomaly

julian_century: u.Unit = 36_525 * u.day

# ? Planetary ephemeris for the epoch January 1, 2000

EPHEMERIDES: ty.Dict[Attractor, ty.Tuple[PlanetaryOrbitalElements, PlanetaryOrbitalElementsCentennialRates]] = {}

EPHEMERIDES[Attractor.MERCURY] = (
    PlanetaryOrbitalElements(
        semi_major_axis=0.38709927 * u.AU,
        eccentricity=0.20563593 * u.one,
        inclination=7.00497902 * u.deg,
        right_ascension_of_ascending_node=48.33076593 * u.deg,
        longitude_of_perihelion=77.45779628 * u.deg,
        mean_longitude=252.25032350 * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=0.00000037 * u.AU / julian_century,
        eccentricity=0.00001906 * u.one / julian_century,
        inclination=-0.00594749 * u.deg / julian_century,
        right_ascension_of_ascending_node=-0.12534081 * u.deg / julian_century,
        longitude_of_perihelion=0.16047689 * u.deg / julian_century,
        mean_longitude=149472.67411175 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.VENUS] = (
    PlanetaryOrbitalElements(
        semi_major_axis=0.72333566 * u.AU,
        eccentricity=0.00677672 * u.one,
        inclination=3.39467605 * u.deg,
        right_ascension_of_ascending_node=76.67984255 * u.deg,
        longitude_of_perihelion=131.60246717 * u.deg,
        mean_longitude=181.97909950 * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=0.00000390 * u.AU / julian_century,
        eccentricity=-0.00004107 * u.one / julian_century,
        inclination=-0.00078890 * u.deg / julian_century,
        right_ascension_of_ascending_node=-0.27769418 * u.deg / julian_century,
        longitude_of_perihelion=0.00268329 * u.deg / julian_century,
        mean_longitude=58517.81538729 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.EARTH] = (
    PlanetaryOrbitalElements(
        semi_major_axis=1.00000261 * u.AU,
        eccentricity=0.01671123 * u.one,
        inclination=-0.00001531 * u.deg,
        right_ascension_of_ascending_node=0.0 * u.deg,
        longitude_of_perihelion=102.93768193 * u.deg,
        mean_longitude=100.46457166 * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=0.00000562 * u.AU / julian_century,
        eccentricity=-0.00004932 * u.one / julian_century,
        inclination=-0.01294668 * u.deg / julian_century,
        right_ascension_of_ascending_node=0.0 * u.deg / julian_century,
        longitude_of_perihelion=0.32327364 * u.deg / julian_century,
        mean_longitude=35999.37244981 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.MARS] = (
    PlanetaryOrbitalElements(
        semi_major_axis=1.52371034 * u.AU,
        eccentricity=0.09339410 * u.one,
        inclination=1.84969142 * u.deg,
        right_ascension_of_ascending_node=49.55953891 * u.deg,
        longitude_of_perihelion=(360 - 23.94362959) * u.deg,
        mean_longitude=(360 - 4.55343205) * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=0.0001847 * u.AU / julian_century,
        eccentricity=0.00007882 * u.one / julian_century,
        inclination=-0.00813131 * u.deg / julian_century,
        right_ascension_of_ascending_node=-0.29257343 * u.deg / julian_century,
        longitude_of_perihelion=0.44441088 * u.deg / julian_century,
        mean_longitude=19140.30268499 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.JUPITER] = (
    PlanetaryOrbitalElements(
        semi_major_axis=5.20288700 * u.AU,
        eccentricity=0.04838624 * u.one,
        inclination=1.30439695 * u.deg,
        right_ascension_of_ascending_node=100.47390909 * u.deg,
        longitude_of_perihelion=14.72847983 * u.deg,
        mean_longitude=34.39644501 * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=-0.00011607 * u.AU / julian_century,
        eccentricity=0.00013253 * u.one / julian_century,
        inclination=-0.00183714 * u.deg / julian_century,
        right_ascension_of_ascending_node=0.20469106 * u.deg / julian_century,
        longitude_of_perihelion=0.21252668 * u.deg / julian_century,
        mean_longitude=3034.74612775 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.SATURN] = (
    PlanetaryOrbitalElements(
        semi_major_axis=9.53667594 * u.AU,
        eccentricity=0.05386179 * u.one,
        inclination=2.48599187 * u.deg,
        right_ascension_of_ascending_node=113.66242448 * u.deg,
        longitude_of_perihelion=92.59887831 * u.deg,
        mean_longitude=49.95424423 * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=-0.00125060 * u.AU / julian_century,
        eccentricity=-0.00050991 * u.one / julian_century,
        inclination=0.00193609 * u.deg / julian_century,
        right_ascension_of_ascending_node=-0.28867794 * u.deg / julian_century,
        longitude_of_perihelion=-0.41897216 * u.deg / julian_century,
        mean_longitude=1222.49362201 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.URANUS] = (
    PlanetaryOrbitalElements(
        semi_major_axis=19.18916464 * u.AU,
        eccentricity=0.04725744 * u.one,
        inclination=0.77263783 * u.deg,
        right_ascension_of_ascending_node=74.01692503 * u.deg,
        longitude_of_perihelion=170.95427630 * u.deg,
        mean_longitude=313.23810451 * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=-0.00196176 * u.AU / julian_century,
        eccentricity=-0.00004397 * u.one / julian_century,
        inclination=-0.00242939 * u.deg / julian_century,
        right_ascension_of_ascending_node=0.04240589 * u.deg / julian_century,
        longitude_of_perihelion=0.40805281 * u.deg / julian_century,
        mean_longitude=424.48202785 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.NEPTUNE] = (
    PlanetaryOrbitalElements(
        semi_major_axis=30.06992276 * u.AU,
        eccentricity=0.00859048 * u.one,
        inclination=1.77004347 * u.deg,
        right_ascension_of_ascending_node=131.78422574 * u.deg,
        longitude_of_perihelion=44.96476227 * u.deg,
        mean_longitude=(360 - 55.12002969) * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=0.00026291 * u.AU / julian_century,
        eccentricity=0.00005105 * u.one / julian_century,
        inclination=0.00035372 * u.deg / julian_century,
        right_ascension_of_ascending_node=-0.00508664 * u.deg / julian_century,
        longitude_of_perihelion=-0.32241464 * u.deg / julian_century,
        mean_longitude=218.45945325 * u.deg / julian_century
    )
)

EPHEMERIDES[Attractor.PLUTO] = (
    PlanetaryOrbitalElements(
        semi_major_axis=39.48211675 * u.AU,
        eccentricity=0.24882730 * u.one,
        inclination=17.14001206 * u.deg,
        right_ascension_of_ascending_node=110.30393684 * u.deg,
        longitude_of_perihelion=224.06891629 * u.deg,
        mean_longitude=238.92903833 * u.deg
    ),
    PlanetaryOrbitalElementsCentennialRates(
        semi_major_axis=-0.00031596 * u.AU / julian_century,
        eccentricity=0.00005170 * u.one / julian_century,
        inclination=0.00004818 * u.deg / julian_century,
        right_ascension_of_ascending_node=-0.01183482 * u.deg / julian_century,
        longitude_of_perihelion=-0.04062942 * u.deg / julian_century,
        mean_longitude=145.20780515 * u.deg / julian_century
    )
)
