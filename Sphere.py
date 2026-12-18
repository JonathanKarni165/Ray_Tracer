from __future__ import annotations
import numpy as np
from Material import Material
from Surface import Surface
from Ray import Ray, Hit
from Scene import normalize

class Sphere(Surface):
    '''
    sphere defined by its center position and its radius
    '''
    def __init__(self,
                 center:    np.ndarray,
                 radius:    float,
                 material:  Material):
        super().__init__(material)
        self.center = center
        self.radius = radius

    def intersect(self, ray: Ray, epsilon=1e-5) -> Hit | None:
        '''
        denote 
        o- the origin position of the ray
        t- how uch the ray steps forward
        d- direction of ray
        c- sphere center
        oc- o-c

        we want to find t 
        s.t ||(o+td) - c||^2 = r^2
        namely ray intersect with sphere

        solve for t- we get
        t^2(d@d) + 2(oc@d)t + (oc@oc -r^2) = 0

        denote:
        A = d@d
        B = 2(oc@d)
        C = oc@oc -r^2
        D = B^2-4AC

        We get:
        t1 = (-B-sqrt(D))/2A
        t2 = (-b+sqrt(D))/2A

        split to cases return the correct t1 or t2
        '''
        # solve for t
        oc = ray.origin - self.center
        A = ray.direction @ ray.direction
        B = 2 * (oc @ ray.direction)
        C = (oc @ oc) - self.radius**2
        D = B**2 -4*A*C

        if D < 0:
            return None
        
        t1 = (-B-D**0.5)/(2*A)
        t2 = (-B+D**0.5)/(2*A)

        # ray outside 
        if t1 > epsilon:
            t = t1
        # ray inside
        elif t2 > epsilon:
            t = t2
        # ray behind
        else:
            return None

        point = ray.origin + t*ray.direction
        normal = (point - self.center) / self.radius
        hit = Hit(t=t,
                  point=point,
                  normal=normal,
                  material=self.material)
        return hit

        



