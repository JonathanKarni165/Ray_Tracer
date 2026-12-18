import numpy as np


class Material:
    def __init__(self,
                 diffuse_color :        np.ndarray,
                 specular_color:        np.ndarray,
                 reflection_color:      np.ndarray,
                 phong_specular_coef:   int,
                 transparency:           int):
        self.diff_clr = diffuse_color
        self.spec_clr = specular_color
        self.rflct_clr = reflection_color
        self.phong = phong_specular_coef
        self.transp = transparency
    
        