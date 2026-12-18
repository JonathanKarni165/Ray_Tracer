import numpy as np
from Material import Material
from Scene import Scene
from Camera import Camera
from Light import Light
from Sphere import Sphere
from Plane import Plane
from Cube import Cube


# how many numeric params every 3 letter code expects
PARAMS_COUNT = {'cam': 11,
                'set': 5,
                'mtl': 11,
                'sph': 5,
                'pln': 5,
                'box': 5,
                'lgt': 9}


def parse_scene(file_path: str) -> Scene:
    '''
    read a scene text file and build the full Scene object out of it
    every line is a single object: 3 letter code + list of numeric params
    empty lines and lines starting with '#' are discarded
    return new Scene object
    '''
    camera = None
    background_color = None
    shadow_ray_count = None
    max_recursion = None

    materials = []
    lights = []
    # surfaces are kept as (code, params) until all the materials were read,
    # so a surface can point to a material that is defined after it
    raw_surfaces = []

    with open(file_path, 'r') as scene_file:
        for line_num, raw_line in enumerate(scene_file, start=1):
            line = raw_line.strip()

            # discard empty lines and remarks
            if not line or line.startswith('#'):
                continue

            code = line[:3].lower()
            params = _parse_params(line[3:], code, line_num)

            if code == 'cam':
                camera = Camera(position=np.array(params[0:3]),
                                look_at=np.array(params[3:6]),
                                up=np.array(params[6:9]),
                                screen_dist=params[9],
                                screen_width=params[10])

            elif code == 'set':
                background_color = np.array(params[0:3])
                shadow_ray_count = int(params[3])
                max_recursion = int(params[4])

            elif code == 'mtl':
                # material index is automatic, 1 for the first material and so on
                materials.append(Material(diffuse_color=np.array(params[0:3]),
                                          specular_color=np.array(params[3:6]),
                                          reflection_color=np.array(params[6:9]),
                                          phong_specular_coef=params[9],
                                          transparency=params[10]))

            elif code == 'lgt':
                lights.append(Light(position=np.array(params[0:3]),
                                    color=np.array(params[3:6]),
                                    specular_intensity=params[6],
                                    shadow_intensity=params[7],
                                    radius=params[8]))

            elif code in ('sph', 'pln', 'box'):
                raw_surfaces.append((code, params, line_num))

            else:
                raise ValueError(f"line {line_num}: unknown object code '{code}'")

    if camera is None:
        raise ValueError(f"'{file_path}': no camera (cam) was defined in the scene")
    if background_color is None:
        raise ValueError(f"'{file_path}': no general settings (set) were defined in the scene")

    surfaces = _build_surfaces(raw_surfaces, materials)

    return Scene(background_color=background_color,
                 shadow_ray_root_count=shadow_ray_count,
                 max_recursion=max_recursion,
                 camera=camera,
                 surfaces=surfaces,
                 lights=lights,
                 materials=materials)


def _parse_params(params_str: str, code: str, line_num: int):
    '''
    turn the rest of the line into a list of floats
    params can be delimited by any number of white space characters
    '''
    if code not in PARAMS_COUNT:
        raise ValueError(f"line {line_num}: unknown object code '{code}'")

    try:
        params = [float(p) for p in params_str.split()]
    except ValueError:
        raise ValueError(f"line {line_num}: '{code}' has a non numeric param")

    expected = PARAMS_COUNT[code]
    if len(params) != expected:
        raise ValueError(f"line {line_num}: '{code}' expects {expected} params, got {len(params)}")

    return params


def _build_surfaces(raw_surfaces: list, materials: list):
    '''
    create the surface objects, now that every material is known
    return list of Surface
    '''
    surfaces = []
    for code, params, line_num in raw_surfaces:
        # params[4] is the material index in every surface
        material = _get_material(materials, params[4], line_num)

        if code == 'sph':
            surfaces.append(Sphere(center=np.array(params[0:3]),
                                   radius=params[3],
                                   material=material))
        elif code == 'pln':
            surfaces.append(Plane(normal=np.array(params[0:3]),
                                  offset=params[3],
                                  material=material))
        elif code == 'box':
            surfaces.append(Cube(center=np.array(params[0:3]),
                                 edge_len=params[3],
                                 material=material))

    return surfaces


def _get_material(materials: list, material_index: float, line_num: int):
    '''
    material indices in the scene file start from 1
    return the matching Material object
    '''
    index = int(material_index) - 1
    if index < 0 or index >= len(materials):
        raise ValueError(f"line {line_num}: material index {int(material_index)} does not exist")

    return materials[index]
