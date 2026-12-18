import numpy as np


class Light:
    '''
    point light
    shoots light equally in all directions around its position
    '''
    def __init__(self,
                 position:              np.ndarray,
                 color:                 np.ndarray,
                 specular_intensity:    float,
                 shadow_intensity:      float,
                 radius:                float):
        self.pos = position
        self.clr = color
        self.spec_intens = specular_intensity
        self.shadow_intens = shadow_intensity
        # light is not really a point, it has an area. used for soft shadows
        self.radius = radius
