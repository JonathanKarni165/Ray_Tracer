from __future__ import annotations
import numpy as np
from material import Material
from surfaces.surface import Surface
from ray import Ray, Hit


class Plane(Surface):
    '''
    infinite plane, every point P on it satisfies P*N = c
    '''
    def __init__(self,
                 normal:    np.ndarray,
                 offset:    float,
                 material:  Material):
        super().__init__(material)

        # keep a unit normal, the offset has to be scaled with it
        # so the equation P*N = c still holds
        norm_len = np.linalg.norm(normal)
        self.normal = normal/ norm_len
        self.offset = offset/ norm_len

    def intersect(self, ray: Ray) -> Hit | None:
        pass
