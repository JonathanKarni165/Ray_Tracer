import numpy as np
from material import Material

class Ray:
    def __init__(self, 
                 origin: np.ndarray,
                 direction: np.ndarray):
       '''
       origin - point a 3d np.array
       direction - 3d np.array unit vector
       create new Ray object
       '''
       self.origin = origin
       self.direction = direction

class Hit:
    def __init__(self,
                 t:         float,
                 point:     np.ndarray,
                 normal:    np.ndarray,
                 material:  Material):
        self.t = t
        self.point = point
        self.norm = normal
        self.mat = material
