"""Shared proportions and pose for the cartoon dragon (Z up, facing -Y)."""
import numpy as np, math

def norm(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)

def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return {'x': np.array([[1,0,0],[0,c,-s],[0,s,c]]),
            'y': np.array([[c,0,s],[0,1,0],[-s,0,c]]),
            'z': np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis].astype(float)

def catmull(P, n):
    """Smooth curve through control rows P (any width), n samples."""
    P = np.asarray(P, float)
    P = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    m = len(P) - 3
    out = []
    for t in np.linspace(0, m, n):
        i = min(int(t), m-1); u = t - i
        a, b, c, d = P[i:i+4]
        out.append(.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.array(out)

# ---------------------------------------------------------------- head
HEAD_C = np.array([0.0, -0.08, 1.62])
HEAD_R = rot('y', -5) @ rot('x', 2)          # small friendly tilt
def head_to_world(p): return (HEAD_R @ np.asarray(p, float).T).T + HEAD_C

EYE_C = np.array([0.215, -0.30, 0.145])       # head space, +x eye
EYE_R = 0.176
EYE_F = norm([0.17, -1.0, 0.02])
EYE_U = norm(np.array([0,0,1.0]) - np.dot([0,0,1.0], EYE_F)*EYE_F)
EYE_S = np.cross(EYE_F, EYE_U)
LID_R = 0.199
AP_A, AP_B, AP_V = 0.76, 0.785, -0.085         # eye opening

# open smile outline, head space (x, z)
MW = 0.226
_t = np.linspace(-1, 1, 25)
_top = np.c_[MW*_t, -0.196 + 0.085*np.abs(_t)**2.0]
_bot = np.c_[MW*_t, -0.314 + 0.203*np.abs(_t)**2.4][::-1][1:-1]
MOUTH = np.vstack([_top, _bot])
MOUTH_AXIS, MOUTH_RAD = 0.20, 0.40           # smile is wrapped on a cylinder

EAR_B = np.array([0.42, 0.08, 0.10]); EAR_T = np.array([0.90, 0.20, 0.36])
EAR_A = norm(EAR_T-EAR_B); EAR_L = float(np.linalg.norm(EAR_T-EAR_B))
_n = np.array([0.05, -1.0, 0.25]); EAR_N = norm(_n - np.dot(_n, EAR_A)*EAR_A)
EAR_C = np.cross(EAR_N, EAR_A)

# ---------------------------------------------------------------- tail
TAIL_CTRL = [  # x, y, z, radius
    [0.00, 0.16, 0.42, 0.265],
    [0.03, 0.42, 0.29, 0.205],
    [0.17, 0.68, 0.18, 0.158],
    [0.46, 0.80, 0.135, 0.126],
    [0.76, 0.68, 0.125, 0.101],
    [0.95, 0.42, 0.155, 0.080],
    [1.00, 0.14, 0.29, 0.063],
    [0.96, -0.02, 0.50, 0.050],
    [0.93, -0.03, 0.70, 0.040]]
TAIL = catmull(TAIL_CTRL, 130)

# ---------------------------------------------------------------- arms
ARMS = {  # shoulder, elbow, wrist, palm  (x, y, z, r)
    'wave': np.array([[-0.25,-0.03,0.97,0.125],[-0.50,-0.12,0.99,0.098],
                      [-0.67,-0.23,1.18,0.084],[-0.72,-0.27,1.31,0.100]]),
    'rest': np.array([[0.25,-0.03,0.97,0.125],[0.46,-0.10,0.76,0.098],
                      [0.46,-0.30,0.68,0.080],[0.44,-0.39,0.69,0.096]])}

ARM_CURVE = {k: catmull(v, 40) for k, v in ARMS.items()}

def _fingers():
    out = []
    # waving hand: palm faces the viewer, fingers fan upward
    pc = ARMS['wave'][3,:3]; up = norm([-0.10,-0.10,1.0]); side = norm([1.0,0,0.10])
    for ang, ln, r0, r1, off in [(-32,.125,.045,.038,.055),(-2,.140,.047,.039,.055),(27,.125,.045,.038,.055),(68,.085,.044,.037,.060)]:
        a = math.radians(ang); d = norm(up*math.cos(a)+side*math.sin(a)+np.array([0,-.12,0]))
        b = pc + d*off; out.append([*b, r0, *(b+d*ln), r1, *d])
    # resting hand: fingers forward and a little down
    pc = ARMS['rest'][3,:3]; fw = norm([-0.22,-1.0,-0.28]); side = norm([1.0,-0.22,0.0])
    for ang, ln, r0, r1, off in [(-34,.095,.043,.037,.055),(-2,.105,.045,.038,.055),(30,.095,.043,.037,.055)]:
        a = math.radians(ang); d = norm(fw*math.cos(a)+side*math.sin(a))
        b = pc + d*off; out.append([*b, r0, *(b+d*ln), r1, *d])
    d = norm([-0.75,-0.55,0.45]); b = pc + d*.055
    out.append([*b, .042, *(b+d*.07), .036, *d])
    return np.array(out)
FINGERS = _fingers()      # first 4 wave, last 4 rest

# ---------------------------------------------------------------- feet
FOOT_X, FOOT_Y = 0.305, -0.17
TOES = np.array([[sx*(FOOT_X+dx), -0.375+abs(dx)*0.28, 0.074, 0.074] for sx in (1,-1) for dx in (-.098,0,.098)])

# darker spots: x, y, z, radius  (projected to the skin)
SPOTS = np.array([
    [ .36, .10,1.98,.052],[ .27, .22,2.02,.034],[ .44, .20,1.88,.030],
    [-.36, .10,1.98,.052],[-.27, .22,2.02,.034],[-.44, .20,1.88,.030],
    [ .43,-.02,0.43,.055],[ .45, .10,0.33,.036],[ .46,-.03,0.29,.030],
    [-.43,-.02,0.43,.055],[-.45, .10,0.33,.036],[-.46,-.03,0.29,.030],
    [ .30, .30,0.70,.060],[ .39, .20,0.58,.042],[ .24, .35,0.50,.038],
    [-.30, .30,0.70,.060],[-.39, .20,0.58,.042],[-.24, .35,0.50,.038],
    [ .22, .24,1.00,.040],[-.22, .24,1.00,.040],[ .20, .36,1.72,.050],[-.20, .36,1.72,.050],
    [ .33, .27,1.60,.034],[-.33, .27,1.60,.034],[ .30, .60,0.30,.040],[ .52, .69,0.21,.034],[ .72, .60,0.18,.028]])
