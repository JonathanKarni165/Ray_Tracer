from __future__ import annotations
import numpy as np
from material import Material
from surfaces.surface import Surface
from ray import Ray, Hit


class Cube(Surface):
    '''
    axis aligned box (no rotations)
    defined by its center position and the length of each edge
    '''
    def __init__(self,
                 center:    np.ndarray,
                 edge_len:  float,
                 material:  Material):
        super().__init__(material)
        self.center = center
        self.edge_len = edge_len

        # the two opposite corners of the box
        # these are the 6 slabs used later for the intersection
        self.min_corner = center - edge_len/2
        self.max_corner = center + edge_len/2

    def intersect(self, ray: Ray) -> Hit | None:
        pass
