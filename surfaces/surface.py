from __future__ import annotations
from abc import ABC, abstractmethod
from material import Material
from ray import Ray, Hit
import numpy as np

class Surface(ABC):
    '''
    Abstract class
    represent a surface of some kind (cobe, plane, sphere)
    
    '''
    def __init__(self, material: Material):
        self.material = material

    @abstractmethod
    def intersect(self, ray: Ray, epsilon=1e-5) -> Hit | None:
        """Return a Hit if the ray intersects this surface (t > eps), else None."""
        pass
