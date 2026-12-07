"""Experimental replaceable ephemeris adapter; no network calls."""
import math
from datetime import timedelta, timezone

BODIES = ("sun","moon","mercury","venus","mars","jupiter","saturn","uranus","neptune","pluto")

def normalize(x):
    if not math.isfinite(x):
        raise ValueError("nonfinite longitude")
    return x % 360

def signed_delta(a,b):
    return (a-b+180)%360-180

class AstronomyEngine:
    name = "astronomy-engine-experimental"

    def __init__(self):
        import astronomy
        self.a = astronomy

    def time(self, instant):
        if instant.utcoffset() is None:
            raise ValueError("timezone required")
        t = instant.astimezone(timezone.utc)
        return self.a.Time.Make(t.year,t.month,t.day,t.hour,t.minute,t.second+t.microsecond/1e6)

    def longitude(self, body, instant):
        if body not in BODIES:
            raise ValueError("unknown body")
        t = self.time(instant)
        return normalize(self.a.Ecliptic(self.a.GeoVector(getattr(self.a.Body,body.title()),t,True)).elon)

    def speed(self, body, instant):
        dt = timedelta(minutes=30)
        return signed_delta(self.longitude(body,instant+dt),self.longitude(body,instant-dt))*24

    def angles(self, instant, latitude, longitude):
        if not -66 <= latitude <= 66 or not -180 <= longitude <= 180:
            raise ValueError("experimental angles support latitudes within 66 degrees")
        t=self.time(instant)
        a=self.a
        theta=math.radians((a.SiderealTime(t)*15+longitude)%360)
        phi=math.radians(latitude)
        rot=a.Rotation_EQD_ECT(t)
        # Express local zenith, east and meridian normal in true ecliptic axes.
        def convert(x,y,z):
            v=a.RotateVector(rot,a.Vector(x,y,z,t))
            return v.x,v.y,v.z
        up=convert(math.cos(phi)*math.cos(theta),math.cos(phi)*math.sin(theta),math.sin(phi))
        east=convert(-math.sin(theta),math.cos(theta),0)
        def intersection(normal, toward):
            x,y=-normal[1],normal[0]
            if math.hypot(x,y)<1e-12:
                raise ValueError("degenerate intersection")
            if x*toward[0]+y*toward[1]<0:
                x,y=-x,-y
            return normalize(math.degrees(math.atan2(y,x)))
        return {"asc":intersection(up,east),"mc":intersection(east,up)}
