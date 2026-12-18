import numpy as np
from Ray import Ray
from Camera import Camera, normalize
from Surface import Surface
from Light import Light
from PIL import Image

class Scene:
    def __init__(self,
                 background_color:      np.ndarray, 
                 shadow_ray_root_count: int,
                 max_recursion:         int,
                 camera:                Camera,
                 surfaces:              list[Surface],
                 lights:                list[Light],
                 materials:             list):
        self.back_color = background_color
        self.shadow_ray_count = shadow_ray_root_count
        self.max_rec = max_recursion
        self.camera = camera
        self.surfaces = surfaces
        self.lights = lights
        self.materials = materials