from Scene import Scene
from SceneParser import parse_scene
from Scene import normalize
from SceneParser import parse_scene
from Ray import Ray,Hit
from Light import Light
from PIL import Image
import numpy as np
import argparse

class RayTracer:
    def __init__(self, scene : Scene):
        self.scene = scene

    def find_closest_hit(self, ray: Ray) -> Hit | None:
        closest_hit = None

        for surface in self.scene.surfaces:
            hit = surface.intersect(ray)
            if hit:
                if closest_hit is None:
                    closest_hit = hit
                elif hit.t < closest_hit.t:
                    closest_hit = hit
        return closest_hit

    def light_intensity(self, hit: Hit, light: Light) -> float:
        '''
        how much of the light actually reaches the hit point.
        shadow_intens is the part of the light that can be blocked,
        the rest always gets through.
        '''
        # fraction of the light that is not blocked on the way to the point.
        # stays 1.0 until shadow rays are implemented
        light_fraction = 1.0
        return (1.0 - light.shadow_intens) + light.shadow_intens * light_fraction

    def diffuse(self, hit: Hit):
        total_diff_sum = np.zeros((3,))

        for light in self.scene.lights:
            light_direction = normalize(light.pos - hit.point)

            # cos(Theta) between hit normal and light source
            light_scale = max(hit.norm @ light_direction, 0.0)
            intensity = self.light_intensity(hit, light)

            # light color and intensity scale the whole contribution of this
            # light, so specular can later be added next to the diffuse term
            total_diff_sum += hit.mat.diff_clr * light_scale * light.clr * intensity
        return total_diff_sum



    def trace(self, ray: Ray):
        hit = self.find_closest_hit(ray)
        if hit is None:
            
            return self.scene.back_color

        # calculate diffuse
        return self.diffuse(hit)


    def render(self, width, height):
        img_mat = np.zeros((height, width, 3), dtype=np.float64)
        for row in range(height):
            for col in range(width):
                ray = self.scene.camera.generate_ray(row,col, (width,height))
                img_mat[row][col] = self.trace(ray)
        return img_mat


def save_image(img: np.ndarray, output_path: str) -> None:
    img_uint8 = (np.clip(img, 0.0, 1.0) * 255).astype(np.uint8)
    Image.fromarray(img_uint8).save(output_path)


DEFAULT_RESOLUTION = 500


def main(
    scene_file: str,
    output_image: str,
    width: int = DEFAULT_RESOLUTION,
    height: int = DEFAULT_RESOLUTION) -> None:
    
    scene = parse_scene(scene_file)
    tracer = RayTracer(scene)
    img = tracer.render(width=width, height=height)
    save_image(img, output_image)


def parse_args(argv=None):
    '''
    the resolution can be given either positionally
        ray_tracer.py scene.txt out.png 500 500
    or by name
        ray_tracer.py scene.txt out.png --width 500 --height 500
    the named form wins if both are given
    '''
    parser = argparse.ArgumentParser(
        description="render a scene file into an image")

    parser.add_argument("scene_file",
                        help="path to the scene text file")
    parser.add_argument("output_image",
                        help="path of the image to write")

    # positional resolution, kept for the original usage
    parser.add_argument("pos_width", nargs="?", type=int, default=None,
                        metavar="width", help="image width in pixels")
    parser.add_argument("pos_height", nargs="?", type=int, default=None,
                        metavar="height", help="image height in pixels")

    # same thing by name
    parser.add_argument("--width", dest="opt_width", type=int, default=None,
                        metavar="N", help="image width in pixels "
                                          f"(default {DEFAULT_RESOLUTION})")
    parser.add_argument("--height", dest="opt_height", type=int, default=None,
                        metavar="N", help="image height in pixels "
                                          f"(default {DEFAULT_RESOLUTION})")

    args = parser.parse_args(argv)

    width = args.opt_width if args.opt_width is not None else args.pos_width
    height = args.opt_height if args.opt_height is not None else args.pos_height

    args.width = DEFAULT_RESOLUTION if width is None else width
    args.height = DEFAULT_RESOLUTION if height is None else height

    if args.width < 1 or args.height < 1:
        parser.error("width and height have to be positive")

    return args


if __name__ == "__main__":
    args = parse_args()
    main(args.scene_file, args.output_image, args.width, args.height)
        
