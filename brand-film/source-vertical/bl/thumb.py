# vertical cover picture: the slow-motion moment, a little closer. usage: thumb.py W H spp outdir "[640]"
import sys; sys.path.insert(0, '.')
import shotA as A
from lib import *
sc0 = A.set_cam
def cam(t): sc0(t); A.M.cam.data.lens *= 1.30; A.M.cam.data.shift_y = .02; A.M.cam.data.dof.aperture_fstop = 11
A.set_cam = cam; A.run(A.build, A.set_frame)
