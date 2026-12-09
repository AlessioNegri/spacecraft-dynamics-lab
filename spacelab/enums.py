"""
Container for enums used in spacelab library
"""

import enum

class Attractor(enum.Enum):
    """List of attractors"""
    
    SUN         = "sun"
    MERCURY     = "mercury"
    VENUS       = "venus"
    EARTH       = "earth"
    MOON        = "moon"
    MARS        = "mars"
    JUPITER     = "jupiter"
    SATURN      = "saturn"
    URANUS      = "uranus"
    NEPTUNE     = "neptune"
    PLUTO       = "pluto"

class OrbitDirection(enum.IntEnum):
    """Orbit direction type"""
    
    PROGRADE = 0
    RETROGRADE = 1

class HohmannDirection(enum.IntEnum):
    """List of Hohmann transfer directions"""
    
    PERICENTER_APOCENTER = 0
    APOCENTER_PERICENTER = 1

class SpiralDirection(enum.IntEnum):
    """List of Spiral transfer directions"""
    
    OUTWARD = 0
    INWARD = 1

class ThrustDirection(enum.IntEnum):
    """List of Spiral transfer directions"""
    
    ALONG_VELOCITY = 0
    ALONG_ANGULAR_MOMENTUM = 1

class FlybySide(enum.IntEnum):
    """Type of fly-by"""
    
    DARK_SIDE = 0
    SUNLIT_SIDE = 1

class Hemisphere(enum.Enum):
    """Hemisphere region"""
    
    NORTH = "N"
    SOUTH = "S"
    EQUATOR = "EQ"
    EAST = "E"
    WEST = "W"

class ClosingApproachStrategy(enum.Enum):
    """Closing approach strategy"""
    
    R_BAR_POS = 0
    R_BAR_NEG = 1
    V_BAR_POS = 2
    V_BAR_NEG = 3

class ClosingApproachTrajectory(enum.Enum):
    """Closing approach trajectory"""
    
    ELLIPTIC    = 0
    CYCLOIDAL   = 1

class LibrationPoint(enum.Enum):
    """Libration point number"""
    
    L1 = 0
    L2 = 1
    L3 = 2
    L4 = 3
    L5 = 4

class AtmosphereModel(enum.Enum):
    """Atmosphere models"""
    
    USSA76 = "USSA76",
    CIRA72 = "CIRA72"

class AngleType(enum.Enum):
    """Type of angle"""
    
    TRUE_ANOMALY = 0
    ECCENTRIC_ANOMALY = 1

class LaunchPass(enum.IntEnum):
    """Direction of the launch pass"""
    
    ASCENDING = 0
    DESCENDING = 1
