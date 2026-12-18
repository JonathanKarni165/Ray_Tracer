import numpy as np
from Ray import Ray

def normalize(v: np.ndarray):
    return v/ np.linalg.norm(v)

class Camera:
    def __init__(self,
                 position:      np.ndarray,
                 look_at:       np.ndarray,
                 up:            np.ndarray,
                 screen_dist:   float,
                 screen_width:  float):
        self.pos = position
        self.look_at = look_at
        self.up = up
        self.screen_dist = screen_dist
        self.screen_width = screen_width

        # calculate screen vectors
        self.direction = normalize(look_at-position)
        self.screen_center = self.pos + self.direction*screen_dist
        self.screen_right = normalize(np.cross(self.direction, self.up))
        self.screen_up = normalize(np.cross(self.screen_right, self.direction))

    def generate_ray(self, row, col, screen_res):
        '''
        generate ray: camera center --> pixel[row,col] 3d position
        return new Ray object
        '''
        # convert row,col indices to fractional positions 
        # when (-0.5,0.5) is the first 0,0 index at top left corner of the screen
        img_width, img_height = screen_res
        screen_height = self.screen_width * (img_height/img_width)

        # add 0.5 to land in center of pixel
        # substract 0.5 to be relative to center
        sx = (col+ 0.5)/img_width -0.5
        # opposite on vertical
        sy = 0.5 - (row+0.5)/img_height

        # use sx,sy relative screen points to find real 3d point
        # (sx,sy) --> (x,y,z)

        # find u,v the relative scale on screen
        u = sx* self.screen_width
        v = sy* screen_height

        # start walk from screen center 
        # then add scaled right/up to end up on right 3d screen point
        screen_intersection = self.screen_center + (u*self.screen_right) + (v*self.screen_up)

        # final ray direction is camera_position --> screen_intersection
        direction = normalize(screen_intersection- self.pos)
        return Ray(origin=self.pos, direction=direction)
