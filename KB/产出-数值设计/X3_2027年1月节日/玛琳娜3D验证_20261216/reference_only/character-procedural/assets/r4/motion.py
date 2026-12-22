"""Add original looping skeletal clips to a copy of the verified Round 4 GLB."""
from pathlib import Path
import sys
from math import sin, cos, pi, atan2, acos, sqrt, degrees
import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).parent / "round4"))
from export_vrm import Binary, read_chunks, accessor
from tailor import refit
from sew import sew

CLIPS = {"Wave": ("挥手", 3.6), "Idle": ("待机", 4.8), "Bow": ("鞠躬", 3.2),
         "March": ("踏步", 1.28), "Hop": ("小跳", 2.4)}


def rot(axis, angle):
    return Rotation.from_euler(axis, angle, degrees=True)


def ramp(t, a, b):
    x = max(0, min(1, (t-a)/(b-a)))
    return x*x*(3-2*x)


def leg(pose, rest, side, root, pelvis, lift, reach, toe):
    """Solve hip, knee and ankle from the foot target. Local YZ flexion, then lateral roll."""
    hip, knee, ankle = [rest[side+k] for k in ('UpperLeg', 'LowerLeg', 'Foot')]
    x, y, z = (rest['hips'] + hip + knee + ankle + [0, lift, reach]
               - root - pelvis.apply(hip))
    dx = knee[0]+ankle[0]
    down = sqrt(x*x+y*y-dx*dx)
    roll = degrees(atan2(x, -y)-atan2(dx, down))
    a, b = np.linalg.norm(knee[1:]), np.linalg.norm(ankle[1:])
    flex = acos(np.clip((down*down+z*z-a*a-b*b)/(2*a*b), -1, 1))
    tilt = atan2(-z, down)-atan2(b*sin(flex), a+b*cos(flex))
    ka, kb = (atan2(-v[2], -v[1]) for v in (knee, ankle))
    thigh = rot('z', roll)*rot('x', degrees(tilt-ka))
    shin = rot('x', degrees(flex+ka-kb))
    pose[side+'UpperLeg'] = pelvis.inv()*thigh
    pose[side+'LowerLeg'] = shin
    pose[side+'Foot'] = (thigh*shin).inv()*rot('x', toe)


def frame(name, t, rest):
    u = t*2*pi/CLIPS[name][1]
    wave = lambda t: ramp(t, .12, .88) - ramp(t, 2.54, 3.37) if name == 'Wave' else 0
    bow = lambda t: ramp(t, .26, 1.22) - ramp(t, 1.76, 2.93) if name == 'Bow' else 0
    march = float(name == 'March')
    idle = float(name == 'Idle')
    w, b = wave(t), bow(t)
    jump = name == 'Hop'
    load = (ramp(t, .17, .59)-ramp(t, .59, .85)
            + .87*(ramp(t, 1.17, 1.39)-ramp(t, 1.39, 2.06))) if jump else 0
    # Ease into takeoff and absorb the landing with the same vertical speed as free flight.
    compression = load
    if jump and .59 < t < .85:
        compression = 1-((t-.59)/.26)**7
    if jump and 1.17 < t < 1.39:
        compression = .87*(1-((1.39-t)/.22)**7)
    rise = max(0, 4.905*(t-.85)*(1.17-t)) if jump else 0
    cheer = ramp(t,.53,.98)-ramp(t,1.13,1.72) if jump else 0
    breath = sin(u) if not march else cos(2*u)
    sway = .016*w + .019*idle*sin(u) - .039*march*sin(u)
    root = rest['hips'] + [sway, -.009+.003*breath-.014*b-.056*compression+rise-march*(.004+.012*cos(2*u)),
                           -.039*b-.04*load]
    pelvis = rot('x', 16*b+6*load)
    pose = {'hips': pelvis,
            'spine': rot('xz', [7*b+5*load-1.4*breath, -1.7*idle*sin(u)]),
            'chest': rot('xy', [6*b+3*load-2*cheer, -6*w+6*march*sin(u)]),
            'upperChest': rot('z', 4*w-2*march*sin(u)),
            'neck': rot('x', 5*bow(t+.1)-2*cheer),
            'head': rot('xyz', [7*bow(t+.18)+2*sin(2*u)-3*cheer,
                                 9*idle*sin(u-.45)+5*w-4*march*sin(u), 6*w+2.5*idle*cos(u)])}
    for side, s in (('left', 1), ('right', -1)):
        step = max(0,s*sin(u))**2*march
        leg(pose, rest, side, root, pelvis, .08*step+1.12*rise, .055*step-.32*rise,
            step*(6+6*s*cos(u)) + 90*rise)
        hand = w if s < 0 else 0
        beat = sin(2*pi*(t-.86)/.72)
        spread = 36+1.5*breath+33*hand+57*cheer+4*load+2*march
        swing = 3+16*b-4*load+18*march*s*sin(u)+2*idle*sin(u-.5)
        elbow = 20+(.5+.5*cos(u))*3+hand*(80+9*beat)+15*march
        pose[side+'Shoulder'] = rot('z', s*(4*hand+8*cheer+.8*breath))
        # Take the axial twist in the bunched fabric at the elbow, keeping the
        # stitched shoulder stable. The forearm and hand follow the original arc.
        twist=9-78*hand-46*cheer
        pose[side+'UpperArm'] = (rot('x', -swing)*rot('y', -s*(14*hand+6*cheer))
                                *rot('z', s*(spread-90))*rot('x', 15-95*hand-64*cheer-twist))
        pose[side+'LowerArm'] = rot('x',twist)*rot('y', -s*elbow)
        pose[side+'Hand'] = rot('x',-10*(1-hand)*(1-cheer))*rot('yz', [-s*(hand*(3+17*sin(2*pi*(t-.95)/.72))+4*cheer),
                                        s*(3+4*idle*cos(u))])
        for i, finger in enumerate(('Index','Middle','Ring','Little')):
            curl = (1-hand)*(.8-.6*cheer)*(14+5*i+2*breath)
            pose[side+finger+'Proximal'] = rot('yz', [s*(i-1.5)*(2+4*hand),-s*curl])
            pose[side+finger+'Intermediate'] = rot('z', -s*curl*1.3)
            pose[side+finger+'Distal'] = rot('z', -s*curl*.6)
    return root, pose


def drape(doc, data, ids):
    """Distribute the rigid collar and skirt over nearby limbs on the motion copy only."""
    skirt={}
    for prim in doc['meshes'][0]['primitives']:
        a = prim['attributes']
        joints, weights, positions = [accessor(doc,data,a[key]) for key in ('JOINTS_0','WEIGHTS_0','POSITION')]
        for piece in prim['extras']['pieces']:
            start = piece['startVertex']
            if piece['group']=='skirt':
                sl=slice(start,start+piece['vertices'])
                skirt[piece['name']]=(positions[sl],weights[sl])
            for i in range(start, start+piece['vertices']):
                x,y,z = positions[i]*1000
                side = 'left' if x>0 else 'right'
                if piece['group']=='skirt':
                    blend = .79*ramp(y,978,865)
                    if 'long side tie' in piece['name']:
                        blend *= .42
                    left = ramp(x,-57,57)
                    if 'shorts' in piece['name']:
                        left = float(side=='left')
                    weights[i] = [1-blend,blend*left,blend*(1-left),0]
                    joints[i] = [ids['hips'],ids['leftUpperLeg'],ids['rightUpperLeg'],0]
                elif piece['group']=='jacket':
                    blend = .12*ramp(y,1140,1360)*ramp(abs(x),108,184)*ramp(z,-160,-30)
                    if blend:
                        assert weights[i,3]==0
                        weights[i] *= 1-blend
                        weights[i,3] = blend
                        joints[i,3] = ids[side+'UpperArm']
        joints[weights==0] = 0
        assert np.allclose(weights.sum(axis=1),1)
    # Interpolate in the actual triangle of the wrap at the sewn end of the tab.
    # The height-based skirt weights separate the two layers under hip flexion.
    wrap,skin=skirt['Skirt / crossover']
    tab,w=skirt['Skirt / red stitch']
    tri=[9,10,6]
    for i in [0,1]:
        bary=np.linalg.solve(np.vstack([wrap[tri,:2].T,np.ones(3)]),[*tab[i,:2],1])
        assert np.min(bary)>=0
        w[i]=w[i+6]=bary@skin[tri]


def build_motion(source, output):
    doc, blob = read_chunks(source)
    buf = Binary()
    buf.data.extend(blob)
    buf.views, buf.accessors = doc['bufferViews'], doc['accessors']
    joints = doc['skins'][0]['joints']
    ids = {doc['nodes'][i]['name']: i for i in joints}
    rest = {k: np.array(doc['nodes'][v]['translation']) for k,v in ids.items()}
    refit(doc,buf.data,lambda: drape(doc,buf.data,ids))
    sew(doc,buf.data)
    assert joints == list(range(54)) and all(k < c for k in joints for c in doc['nodes'][k].get('children', []))
    doc['animations'] = []
    for name, (_, duration) in CLIPS.items():
        times = np.linspace(0, duration, round(duration*30)+1)
        samples = [frame(name, t, rest) for t in times]
        for t, (root, pose) in zip(times,samples):
            # Check ankle contact on both support legs, including the hop's landing.
            for side, sign in [('left',1),('right',-1)]:
                if name=='Hop' and .85<t<1.17 or name=='March' and sign*sin(2*pi*t/duration)>0:
                    continue
                point, orient, bind = root, pose['hips'], rest['hips']
                for suffix in ('UpperLeg','LowerLeg','Foot'):
                    bone = side+suffix
                    point = point+orient.apply(rest[bone])
                    orient = orient*pose[bone]
                    bind = bind+rest[bone]
                assert np.linalg.norm(point-bind)<1e-5 and orient.magnitude()<1e-6
        time_id = buf.array(times, 'SCALAR', target=0, bounds=True)
        clip = dict(name=name, samplers=[], channels=[])
        doc['animations'].append(clip)

        def track(bone, path, data):
            assert np.allclose(data[0], data[-1], atol=1e-6) and np.isfinite(data).all()
            data[-1] = data[0]
            if path == 'rotation' and np.allclose(data, [0,0,0,1]):
                return
            target = dict(node=ids[bone], path=path)
            out = buf.array(data, 'VEC'+str(data.shape[1]), target=0)
            clip['channels'].append(dict(sampler=len(clip['samplers']), target=target))
            clip['samplers'].append(dict(input=time_id, output=out, interpolation='LINEAR'))

        track('hips','translation',np.array([r for r,p in samples]))
        for bone in samples[0][1]:
            quats = np.array([p[bone].as_quat() for r,p in samples])
            assert np.min(np.sum(quats[1:]*quats[:-1],axis=1)) > .95
            track(bone,'rotation',quats)
    output.write_bytes(buf.pack(doc))
    check, data = read_chunks(output)
    for prim in doc['meshes'][0]['primitives']:
        a = prim['attributes']
        if not any('panels' in p for p in prim['extras']['pieces']):
            for index in (prim['indices'],a['TEXCOORD_0']):
                assert np.array_equal(accessor(doc,blob,index),accessor(check,data,index))
        for part in prim['extras']['pieces']:
            if part['group'] not in ('skirt','sleeves','jacket','arms') and part['name'] not in ('Bob / underlayer','R / long lock','R / split tip'):
                start=part['startVertex']
                sl=slice(start,start+part['vertices'])
                for index in (a['POSITION'],a['NORMAL']):
                    assert np.array_equal(accessor(doc,blob,index)[sl],accessor(check,data,index)[sl])

