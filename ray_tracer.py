from scene import Scene
from utils import normalize
from ray import Ray,Hit
from camera import Camera
from light import Light
from material import Material
from scene_settings import SceneSettings
from surfaces.cube import Cube
from surfaces.infinite_plane import Plane
from surfaces.sphere import Sphere
from surfaces.surface import Surface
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



def parse_scene_file(file_path):
    '''
    the scene parser from the course skeleton.
    vectors are wrapped in np.array because Camera, Plane and Cube
    do vector math in their constructors
    '''
    objects = []
    camera = None
    scene_settings = None
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            obj_type = parts[0]
            params = [float(p) for p in parts[1:]]
            if obj_type == "cam":
                camera = Camera(np.array(params[:3]), np.array(params[3:6]), np.array(params[6:9]), params[9], params[10])
            elif obj_type == "set":
                scene_settings = SceneSettings(np.array(params[:3]), params[3], params[4])
            elif obj_type == "mtl":
                material = Material(np.array(params[:3]), np.array(params[3:6]), np.array(params[6:9]), params[9], params[10])
                objects.append(material)
            elif obj_type == "sph":
                sphere = Sphere(np.array(params[:3]), params[3], int(params[4]))
                objects.append(sphere)
            elif obj_type == "pln":
                plane = Plane(np.array(params[:3]), params[3], int(params[4]))
                objects.append(plane)
            elif obj_type == "box":
                cube = Cube(np.array(params[:3]), params[3], int(params[4]))
                objects.append(cube)
            elif obj_type == "lgt":
                light = Light(np.array(params[:3]), np.array(params[3:6]), params[6], params[7], params[8])
                objects.append(light)
            else:
                raise ValueError("Unknown object type: {}".format(obj_type))
    return camera, scene_settings, objects


def build_scene(camera, scene_settings, objects) -> Scene:
    '''
    turn the skeleton parser output into a Scene object.
    the parser gives every surface its material index (starting from 1),
    here it is replaced with the matching Material object
    '''
    if camera is None:
        raise ValueError("no camera (cam) was defined in the scene")
    if scene_settings is None:
        raise ValueError("no general settings (set) were defined in the scene")

    materials = [o for o in objects if isinstance(o, Material)]
    lights = [o for o in objects if isinstance(o, Light)]
    surfaces = [o for o in objects if isinstance(o, Surface)]

    for surface in surfaces:
        index = surface.material - 1
        if index < 0 or index >= len(materials):
            raise ValueError(f"material index {surface.material} does not exist")
        surface.material = materials[index]

    return Scene(background_color=scene_settings.background_color,
                 shadow_ray_root_count=int(scene_settings.root_number_shadow_rays),
                 max_recursion=int(scene_settings.max_recursions),
                 camera=camera,
                 surfaces=surfaces,
                 lights=lights,
                 materials=materials)


def parse_scene(file_path: str) -> Scene:
    return build_scene(*parse_scene_file(file_path))


def save_image(img: np.ndarray, output_path: str) -> None:
    img_uint8 = (np.clip(img, 0.0, 1.0) * 255).astype(np.uint8)
    Image.fromarray(img_uint8).save(output_path)


DEFAULT_RESOLUTION = 500


def main(
    scene_file: str,
    output_image: str,
    width: int = DEFAULT_RESOLUTION,
    height: int = DEFAULT_RESOLUTION):
    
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
        
