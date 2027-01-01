# Synthetic railway line every test runs on, built from the element definitions below. It is made up,
# so nothing about a real project is ever published with the tests.
import math

START_X = 1045000.0
START_Y = 740000.0
START_STATION_M = 10000.0
START_HEADING = 0.35

# (type, length [m], radius [m], rotation, True when a spiral leaves the curve)
ELEMENTS = [
    ("Line", 600.0, None, None, False),
    ("Spiral", 120.0, 500.0, "cw", False),
    ("Curve", 350.0, 500.0, "cw", False),
    ("Spiral", 120.0, 500.0, "cw", True),
    ("Line", 800.0, None, None, False),
    ("Spiral", 100.0, 800.0, "ccw", False),
    ("Curve", 400.0, 800.0, "ccw", False),
    ("Spiral", 100.0, 800.0, "ccw", True),
    ("Line", 900.0, None, None, False),
]
LENGTH_M = sum(element[1] for element in ELEMENTS)

# Cant in the file [m along the line, mm]
CANT_STATIONS = [(0.0, 0.0), (600.0, 0.0), (720.0, 100.0), (1070.0, 100.0), (1190.0, 0.0),
                 (1990.0, 0.0), (2090.0, 60.0), (2490.0, 60.0), (2590.0, 0.0)]

# Vertical profile [m along the line, elevation]
PROFILE_POINTS = [(0.0, 300.0), (1200.0, 306.0), (2400.0, 303.0), (LENGTH_M, 303.0)]


# Curvature of an element at a distance from its start, signed by rotation
def curvatureAt(element, distanceM):
    elementType, length, radius, rotation, isLeaving = element
    if elementType == "Line":
        return 0.0
    share = 1.0
    if elementType == "Spiral":
        share = distanceM / length
        share = 1.0 - share if isLeaving else share
    return (1.0 if rotation == "cw" else -1.0) * share / radius


# End point and heading after an element, integrated independently of the application
def advance(x, y, heading, element, steps=2000):
    stepM = element[1] / steps
    for index in range(steps):
        middleHeading = heading + curvatureAt(element, (index + 0.25) * stepM) * stepM / 2
        x += math.cos(middleHeading) * stepM
        y += math.sin(middleHeading) * stepM
        heading += curvatureAt(element, (index + 0.5) * stepM) * stepM
    return x, y, heading


# Intersection of the start and end tangents, the PI of a transition curve
def tangentIntersection(x1, y1, heading1, x2, y2, heading2):
    determinant = math.sin(heading2 - heading1)
    distance = ((x2 - x1) * math.sin(heading2) - (y2 - y1) * math.cos(heading2)) / determinant
    return x1 + distance * math.cos(heading1), y1 + distance * math.sin(heading1)


# The whole line as a LandXML text
def buildLandXml():
    rows = []
    x, y, heading, station = START_X, START_Y, START_HEADING, START_STATION_M
    for element in ELEMENTS:
        elementType, length, radius, rotation, isLeaving = element
        endX, endY, endHeading = advance(x, y, heading, element)
        attributes = f'staStart="{station:.6f}" length="{length:.6f}"'
        middle = ""
        if elementType == "Spiral":
            radiusStart, radiusEnd = (radius, "INF") if isLeaving else ("INF", radius)
            attributes += (f' radiusStart="{radiusStart}" radiusEnd="{radiusEnd}" rot="{rotation}"'
                           ' spiType="clothoid"')
            piX, piY = tangentIntersection(x, y, heading, endX, endY, endHeading)
            middle = f"<PI>{piX:.6f} {piY:.6f}</PI>"
        elif elementType == "Curve":
            side = heading + (math.pi / 2 if rotation == "cw" else -math.pi / 2)
            attributes += f' radius="{radius}" rot="{rotation}" crvType="arc"'
            middle = (f"<Center>{x + radius * math.cos(side):.6f} "
                      f"{y + radius * math.sin(side):.6f}</Center>")
        rows.append(f"<{elementType} {attributes}><Start>{x:.6f} {y:.6f}</Start>{middle}"
                    f"<End>{endX:.6f} {endY:.6f}</End></{elementType}>")
        x, y, heading, station = endX, endY, endHeading, station + length

    cantRows = "".join(f'<CantStation station="{START_STATION_M + distance}" appliedCant="{cant}"/>'
                       for distance, cant in CANT_STATIONS)
    profileRows = "".join(f"<PVI>{START_STATION_M + distance} {elevation}</PVI>"
                          for distance, elevation in PROFILE_POINTS)
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<LandXML xmlns="http://www.landxml.org/schema/LandXML-1.2" version="1.2"><Alignments>'
            f'<Alignment name="CI line" length="{LENGTH_M}" staStart="{START_STATION_M}">'
            f'<CoordGeom>{"".join(rows)}</CoordGeom>'
            f'<Profile><ProfAlign name="CI line">{profileRows}</ProfAlign></Profile>'
            f"<Cant>{cantRows}</Cant></Alignment></Alignments></LandXML>")


# Line speeds of the same line in the format of the Czech infrastructure registry
def buildTtpXml():
    signals = [("10,000", "100"), ("10,600", "80"), ("11,200", "100"), ("13,490", "100")]
    rows = "".join(f"<Tab6b><umisteni>{station}</umisteni><rychlostnikN>{speed}</rychlostnikN></Tab6b>"
                   for station, speed in signals)
    return f"<ArrayOfTab6b>{rows}</ArrayOfTab6b>"
