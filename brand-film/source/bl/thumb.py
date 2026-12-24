# thumbnail: the slow-motion moment through a longer lens. usage: thumb.py W H spp outdir "[640]"
import sys; sys.path.insert(0, '.')
import shotA as A
from lib import *
sc0 = A.set_cam
def cam(t): sc0(t); A.M.cam.data.lens *= 1.75; A.M.cam.data.shift_y = .012; A.M.cam.data.dof.aperture_fstop = 9
A.set_cam = cam; A.run(A.build, A.set_frame)
