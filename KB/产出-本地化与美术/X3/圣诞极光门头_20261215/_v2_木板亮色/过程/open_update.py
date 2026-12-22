from pathlib import Path
p=Path('过程/build.py')
s=Path('_v1_实心门/过程/build.py').read_text(encoding='utf-8-sig')
a=s.index('def entrance():');b=s.index('def roof():')
s=s[:a]+'''def entrance():
 # One continuous soffit from the back trim around the ellipse to the approach.
 r=.82;rise=.285;spring=2.077;N=16
 def pt(i,y,d=0):
    a=pi*i/N
    return ((r+d)*cos(a),y,spring+(rise+d)*sin(a))
 for side in (-1,1):
    for a,b,mat in [(0,.026,'gold'),(.026,.117,'blue'),(.117,.153,'silver')]:
        x=side*(r+(a+b)/2)
        box(x,.104,(spring+.04)/2,b-a,.888,spring-.04,mat,'ice' if mat=='blue' else mat)
    for z in (.207,1.997):box(side*.897,.109,z,.194,.931,.139,'silver','band')
    for y in [.552,-.344]:
        for a,b,t in [(0,.026,'gold'),(.026,.117,'blue'),(.117,.153,'silver')]:
            if side<0:continue
            for i in range(N):g.face([pt(i,y,a),pt(i+1,y,a),pt(i+1,y,b),pt(i,y,b)],t,(0,y,0),[(i%4/4,.1),(i%4/4+.25,.1),(i%4/4+.25,.86),(i%4/4,.86)])
    # Inward-facing jamb panel. Front/back trim joins the arched reveals.
    x=side*r
    g.face([(x,-.344,.04),(x,.552,.04),(x,.552,spring),(x,-.344,spring)],'blue',(-side,0,0))
    for z in (.215,1.995):box(side*.817,.1,z,.035,.888,.069,'gold')
 for i in range(N):
    a=pi*(i+.5)/N
    for d,t,sign in [(0,'blue',-1),(.153,'silver',1)]:
        g.face([pt(i,-.344,d),pt(i+1,-.344,d),pt(i+1,.552,d),pt(i,.552,d)],t,(sign*rise*cos(a),0,sign*r*sin(a)))
    for y in [-.203,.203]:
        x1,_,z1=pt(i,y,.134);x2,_,z2=pt(i+1,y,.134)
        g.face([(x1,y,z1),(x2,y,z2),(x2,y,2.578-.313*x2*x2),(x1,y,2.578-.313*x1*x1)],'blue',(0,y,0))
 for side in [-1,1]:
    box(side*1.003,0,2.154,.115,.415,.32,'blue')
 star(0,.567,2.456,.082,'ice',4)
''' +s[b:]
s=s.replace('2.21+.25*max','2.21+.414*max').replace("    strip([(x,.201*s,1.997) for x in xs],line(.201*s,.01),'blue',(0,s,0),3)","    for k in (slice(0,8),slice(11,None)):\n        strip([(x,.201*s,1.997) for x in xs[k]],line(.201*s,.01)[k],'blue',(0,s,0),3)")
s=s.replace('if s==1 and j%3!=0:', 'if s==1 and j%3!=0 and abs(u.x)>.86:')
s=s.replace('z=2.659;y=1.005','start=len(g.v);z=2.659;y=1.005').replace('def festive(s):',' for i in range(start,len(g.v)):\n    x,y,h=g.v[i];g.v[i]=(.797*x,y,3.018+.797*(h-z))\ndef festive(s):')
s=s.replace('x=.97*s;y=.835','x=1.191*s;y=.901')
s=s.replace(" box(0,-.035,1.061,6.08,.52,1.89,'blue')\n for i in range(4):box((i-1.5)*1.52,.338,.059,1.52,1.78,.118,'rock','blue')\n box(0,.25,.302,5.82,.1,.368,'band')\n box(0,.237,1.946,5.83,.1,.336,'blue')", """ box(0,.338,.02,.8*2,1.78,.04,'wood','gold')
 for sign in [-1,1]:
    box(sign*2.005,-.035,1.061,2.07,.52,1.89,'blue')
    box(sign*1.92,.338,.059,2.24,1.78,.118,'rock','blue')
    box(sign*1.94,.25,.302,1.94,.1,.368,'band')
    box(sign*1.94,.237,1.946,1.94,.1,.336,'blue')""")
s=s.replace('for i in range(12):\n    a=TAU*i/12','for i in range(10):\n    a=TAU*i/10')
s=s.replace('def dome():','def dome():').replace("rod((x,1.029,h),(x,1.079,h),.036,'ice',5,0)","rod((x,1.029,h),(x,1.079,h),.036,'ice',4,0)")
s=s.replace("for i in range(10):\n    a=TAU*i/10","for i in range(8):\n    a=TAU*i/8")
p.write_text(s,'utf8')
