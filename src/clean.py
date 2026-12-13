import bpy, math, sys, os, random
from math import sin,cos,pi,sqrt,exp,tau
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from geometry import Mesh,material,collection,srgb
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
body=collection('01  G82  |  Brooklyn Grey • C4P')
cab=collection('02  Greenhouse & trim')
face=collection('03  Kidney grille & LED optics')
rear=collection('04  Tail lamps & diffuser')
wheels=collection('05  Forged alloys • M brakes')
studio=collection('06  Cameras')
def mat(name,code,r=.32,m=0,coat=0,em=0):
    a=material(name,code,r,m)
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Coat Weight'].default_value=coat
    p.inputs['Coat Roughness'].default_value=.12
    if em:
        p.inputs['Emission Color'].default_value=(*srgb(code),1)
        p.inputs['Emission Strength'].default_value=em
    return a
paint=mat('C4P • Brooklyn Grey Metallic','959CA1',.288,.359,.588)
black=mat('Shadow Line','0D1118',.22,.48,.45)
dark=mat('Intake recess','040609',.59)
seam=mat('Panel reveal','12151A',.46)
glass=mat('Smoked laminated glass','101C25',.126,.35,.58)
rubber=mat('Michelin • graphite rubber','191B1F',.62)
rib=mat('Tread','22252A',.58)
silver=mat('Machined face','AAB1B7',.23,.87)
alloy=mat('Forged gunmetal','4D545D',.26,.82,.22)
disc=mat('Cross-drilled steel','757776',.45,.74)
red=mat('M red','B31812',.28,.34,.4)
blue=mat('Bavarian blue','157BD3',.26,.45)
white=mat('Enamel','E6EDF2',.24,.28)
led=mat('LED • daylight','D8F1FF',.18,.22,.2,4)
ruby=mat('Tail • dark ruby','4D030A',.2,.33,.56)
stop=mat('Light guide • red','FF1020',.22,.18,.36,2.3)
def mesh(name,v,f,m,c,smooth=False,bev=0):
    g=Mesh();g.part(v,f,m); o=g.finish(name,c,bev)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def grid(name,rows,m,c,flip=False):
    n=len(rows[0]); f=[]
    for i in range(len(rows)-1):
        for j in range(n-1):
            k=i*n+j; q=(k,k+n,k+n+1,k+1)
            f.append(q[::-1] if flip else q)
    return mesh(name,[p for row in rows for p in row],f,m,c,True)
def line(name,pts,r,m,c,closed=False):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3
    sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts):p.co=(*v,1)
    sp.use_cyclic_u=closed;d.materials.append(m)
    o=bpy.data.objects.new(name,d);c.objects.link(o);return o
def box(name,pos,dims,m,c,b=.005):
    g=Mesh();g.box(*pos,*dims,m);return g.finish(name,c,b)
def interp(x,keys):
    if x<=keys[0][0]:return keys[0][1]
    for i,((a,u),(b,v)) in enumerate(zip(keys,keys[1:])):
        if x<=b:
            t=(x-a)/(b-a)
            p,w=keys[max(i-1,0)];q,z=keys[min(i+2,len(keys)-1)]
            return u+(v-u)*t*t*(3-2*t)+(b-a)*t*(1-t)*((1-t)*(v-w)/(b-p)-t*(z-u)/(q-a))
    return keys[-1][1]
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def gauss(x,w):return exp(-(x/w)**2)
axles=(-1.46,1.397)
def width(x):
    return interp(x,[(-2.4,.814),(-2.22,.878),(-1.7,.92),(-1.45,.924),(-1.05,.902),(-.35,.869),(.43,.869),(.95,.906),(1.39,.914),(1.93,.915),(2.27,.889),(2.40,.81)])
def shoulder(x):
    return interp(x,[(-2.4,.643),(-2.334,.689),(-2.23,.731),(-1.92,.804),(-1.52,.851),(-.96,.862),(-.64,.866),(.45,.903),(1.01,.952),(1.44,.978),(1.85,.964),(2.23,.948),(2.4,.898)])
def center(x):
    return interp(x,[(-2.4,.674),(-2.362,.717),(-2.28,.762),(-2.12,.804),(-1.85,.853),(-1.51,.892),(-.91,.947),(-.68,.951),(.08,.964),(1.27,.984),(1.82,1.018),(2.23,1.008),(2.4,.952)])
def crown(x,t):
    a=abs(t)
    if x>-.91:
        return center(x)+(shoulder(x)-center(x))*a**2.38
    # The visible centreline is defined after the nose lift. One forward roll,
    # progressively unloading from the leading edge to the windshield.
    v=max(0,min(1,(x+2.287)/1.377))
    roll=.786+.097*(1-(1-v)**3.65)+.064*v
    lift=.039*smooth(1.615,2.376,-x)
    base=roll-lift
    # Stampings fan out slightly. Broad recessed panels with narrow rounded lips.
    tone=smooth(-2.265,-2.009,x)*(1-smooth(-1.301,-.942,x))
    inner=.114+.065*v
    outer=.382+.096*v
    trough=smooth(inner-.053,inner+.049,a)*(1-smooth(outer-.081,outer+.028,a))
    recess=-.013*trough+.003*gauss(a-inner+.034,.052)
    lip=.0112*gauss(a-outer-.02,.084)-.005*gauss(a-outer-.155,.112)
    rolloff=.012*gauss(a-.824,.151)*4*v*(1-v)
    stamping=tone*(recess+lip)+rolloff
    # Flat medallion pad and two gentle diagonal breaks at the nose.
    pad=gauss(x+2.382,.161)*(.0051*gauss(a,.119)-.0042*gauss(a-.159,.036))
    join=smooth(-2.4,-2.287,x)
    base=base*join+center(x)*(1-join)
    return base+(shoulder(x)-base)*a**2.38+(stamping+pad)*(1-a**10)
def arc_plan(t):
    return .45*t*t+.55*abs(t)**3.85
def endround(x,t):return x+.188*gauss(x+2.4,.416)*arc_plan(t)-.131*gauss(x-2.4,.385)*abs(t)**3.7
def bottom(x):
    return .147+.033*gauss(x+2.4,.418)+.160*gauss(x-2.4,.735)
def sx(x,z):
    return endround(x,1)+gauss(x+2.4,.28)*(.018*gauss(z-.318,.123)-.01*gauss(z-.5,.09)+.003*gauss(z-.64,.044))+gauss(x-2.4,.32)*(.049*gauss(z-.479,.166)-.007*gauss(z-.716,.139)+.021*gauss(z-.35,.114))
def edge(x):
    dx=min(abs(x-a) for a in axles)
    if dx<.389:return .339+sqrt(max(0,.389**2-dx*dx))
    return bottom(x)+(.339-bottom(x))*max(0,1-(dx-.389)/.022)
from functools import lru_cache
def smooth(a,b,x):
    u=min(1.,max(0.,(x-a)/(b-a)))
    return u*u*(3-2*u)
@lru_cache(None)
def rails(x):
    waist=interp(x,[(-2.4,.54),(-1.9,.623),(-1.25,.637),(-.92,.65),(-.30,.689),(.45,.729),(.81,.756),(1.35,.806),(1.88,.822),(2.4,.724)])
    sill=interp(x,[(-2.4,.205),(-1.15,.245),(-.82,.276),(-.32,.291),(.17,.310),(.43,.332),(.72,.379),(1.08,.406),(1.68,.356),(2.4,.32)])
    return waist,sill,shoulder(x),width(x),min(abs(x-a) for a in axles)
def coons_depth(u,v):
    # Blend the four section boundaries, subtract the corner interpolation.
    # Values in metres. The moving x boundaries track the vent and the rear wheel.
    a=interp(v,[(0,.002),(.14,-.013),(.36,-.022),(.77,-.007),(1,.011)])
    b=interp(v,[(0,.006),(.24,-.006),(.62,.003),(1,.013)])
    lo=interp(u,[(0,.002),(.25,-.003),(.65,-.004),(1,.006)])
    hi=interp(u,[(0,.011),(.19,.019),(.65,.017),(1,.013)])
    corner=(1-v)*(.002+.004*u)+v*(.011+.002*u)
    return (1-u)*a+u*b+(1-v)*lo+v*hi-corner-.027*sin(pi*u)*sin(pi*v)**1.25
def side_y(x,z):
    waist,sill,h,w,dx=rails(x)
    v=max(0,min(1,(h-z)/(h-.147)))
    # Base crown, rolled towards the glass at the belt rail.
    y=w*(1-.026*exp(-v*16)-.049*v**1.7)
    r=math.hypot(dx,max(0,z-.339))
    # Raised fender with a narrow flat return at the wheelhouse.
    arch=1-smooth(.405,.536,r)
    rear=smooth(.3,1,x)
    flare=gauss(dx,.54)
    crown=(.014+.018*rear)*gauss(z-(.70+.078*rear),.143+.024*rear)*gauss(dx,.51)
    y+=smooth(.0,.135,h-z)*(crown+.021*flare*sin(pi*v))
    y+=arch*(.016-.013*flare)+.0028*gauss(r-.408,.015)
    # Side contour bounded by a raked leading edge and washed into the rear haunch.
    blade=-.816-.543*(z-.283)
    u=min(1,max(0,(x-blade)/(1.04-blade)))
    spread=smooth(.51,.658,z)
    p=smooth(blade-.027-.124*spread,blade+.044+.103*spread,x)*(1-smooth(.492,.981,x))
    t=(z-sill)/(waist-sill)
    if t>=1:
        depth=coons_depth(u,1)*(1-smooth(0,.83,t-1))
    elif t<=0:
        depth=coons_depth(u,0)*smooth(-.24,0,t)
    else:depth=coons_depth(u,t)
    # Fine highlight radius, followed by the concave expanse below the handle.
    depth+=.0068*gauss(z-waist,.059)-.009*(1-smooth(waist-.016,waist+.003,z))*smooth(waist-.155,waist-.03,z)
    depth+=.006*gauss(z-sill-.022,.044)-.009*gauss(z-sill+.019,.029)+.005*(smooth(sill-.006,sill+.009,z)-smooth(sill+.012,sill+.083,z))
    y+=p*depth*smooth(0,.074,h-z)
    y+=.007*gauss(x-blade+.012,.028)*smooth(.246,.34,z)*(1-smooth(.526,.59,z))
    y+=.009*gauss(z-waist,.069)*gauss(x-.925,.39)
    return y-.011*(smooth(2.246,2.4,abs(x))**1.6)*smooth(.081,.167,h-z)
xs=sorted(set(seq(-2.4,2.4,510)+[a+s*(.389*cos(t)) for a in axles for s in (-1,1) for t in seq(0,pi/2,40)]+[a+s*.411 for a in axles for s in (-1,1)]))
def top(x,t):return (endround(x,t),width(x)*.974*t,crown(x,t))
for label,XX in [('Trunk lid',[2.015]+[x for x in xs if x>2.015])]:
    grid(label,[[top(x,t) for t in seq(-1,1,112)] for x in XX],paint,body)
for s in (-1,1):
    grid('Belt rail',[[top(x,s*t) for t in seq(.858,1,22)] for x in [-.91]+[x for x in xs if -.91<x<2.015]+[2.015]],paint,body,s<0)

for s in (-1,1):
    def side(x,z):return (sx(x,z),s*side_y(x,z),z)
    rows=[]
    for x in xs:
        rows.append([side(x,z) for z in seq(shoulder(x),edge(x),135)])
    grid('Sculpted quarter and sill',rows,paint,body,s<0)
    line('Shoulder • crisp break',[side(x,shoulder(x)) for x in xs],.0024,paint,body)
    for a in axles:
        arc=[(a+.389*cos(t),.339+.389*sin(t)) for t in seq(0,pi,100)]
        arc=[(a+.411,bottom(a+.411))]+arc+[(a-.411,bottom(a-.411))]
        line('Arch hem',[side(x,z) for x,z in arc],.0065,paint,body)
        grid('Wheelhouse liner',[[side(x,z),(x,s*.61,z-.012)] for x,z in arc],dark,body)
        grid('Wheel well inner',[[ (x,s*.62,z),(x,s*.62,.138)] for x,z in arc],dark,body)
    sill_points=[(-1.052,.184),(-.82,.198),(-.2,.21),(.56,.222),(.8,.214),(.988,.178)]
    grid('Curved satin side skirt', [[(x,s*y,z) for y,z in [(.796,.137),(.917,.130),(.939,.145),(.92,interp(x,sill_points)-.009),(.875,interp(x,sill_points)),(.795,.18)]] for x in seq(-1.047,.987,90)],black,body)
    line('Sill cap',[(x,s*.91,interp(x,sill_points)) for x in seq(-1.046,.99,88)],.0045,alloy,body)
    def flank_point(x,z,d=.0025):
        return (sx(x,z),s*(side_y(x,z)+d),z)
    def outline(name,path,r=.0028,m=seam):
        pts=[]
        for a,b in zip(path,path[1:]):
            for t in seq(0,1,20)[:-1]:
                x,z=Vector(a).lerp(Vector(b),t)
                pts.append(flank_point(x,z))
        line(name,pts,r,m,body)
    outline('Door • shut line',[(-.666,.898),(-.695,.869),(-.755,.82),(-.787,.744),(-.792,.64),(-.78,.461),(-.754,.272),(-.74,.247),(-.715,.239),(-.4,.244),(.17,.263),(.365,.282),(.439,.31),(.5,.387),(.566,.538),(.59,.68),(.579,.749),(.53,.886),(.525,.957)])
    #outline('Lower swage',[(-.755,.239),(-.27,.251),(.27,.274),(.566,.321),(.844,.352),(.998,.361)],.002,paint)
    outline('Bumper joint',[(2.094,.796),(2.026,.738),(1.90,.693),(1.734,.648),(1.69,.633)],.0023)
    g=Mesh()
    g.uv(.38,s*(side_y(.38,.806)+.007),.806,.114,.015,.039,alloy,28,12)
    g.uv(.38,s*(side_y(.38,.814)+.021),.814,.106,.021,.025,paint,32,12)
    g.finish('Body-coloured door pull',body)
    outline('Handle shadow',[(.291,.8),(.369,.797),(.448,.799),(.473,.805)],.0036)
    def patch(name,path,m,d):
        ctr=sum((Vector(pt) for pt in path),Vector((0,0)))/len(path)
        perimeter=[]
        for a,b in zip(path,path[1:]+path[:1]):
            perimeter.extend(Vector(a).lerp(Vector(b),t) for t in seq(0,1,12)[:-1])
        grid(name,[[flank_point(*ctr.lerp(v,t),d) for v in perimeter+[perimeter[0]]] for t in seq(.002,1,12)],m,body)
    patch('M Air Breather',[(-1.048,.612),(-1.025,.661),(-.923,.749),(-.839,.755),(-.999,.536)],black,.008)
    # The vent follows the leading edge of the lower crease.
    for z in (.639,.658):
        line('Side slat',[flank_point(x,z,.012) for x in seq(-1.011,-.93,20)],.005,alloy,body)
    for j,m in enumerate((blue,alloy,red)):
        line('Wing badge',[flank_point(-.985+.008*j,z,.017) for z in (.642,.657)],.0034,m,body)
    for q in (-1,1):
        front=q<0
        path=seq(-2.4,-1.873,60) if front else seq(2.4,1.81,70)
        grid('Front corner lip' if front else 'Swept rear valance',[[ (sx(x,bottom(x))+q*dx,s*(side_y(x,bottom(x))+dy),bottom(x)+dz) for dx,dy,dz in [(0,-.105,.03),(0,0,.007),(.004,.009,-.01),(.004,-.003,-.057),(.002,-.19,-.052)] ] for x in path],black,body)
        line('Splitter highlight',[(sx(x,bottom(x)),s*(side_y(x,bottom(x))+.006),bottom(x)-.011) for x in path],.003,alloy,body)
    outline('Front bumper seam',[(-1.98,.665),(-1.898,.622),(-1.851,.574),(-1.804,.514)],.00155)
    line('Hood seam return',[(u,y,z+.00185) for u,y,z in [top(-.91+.038*t,s*(.8345+.103*t)) for t in seq(0,1,24)]],.002,seam,body)
    line('Hood seam',[(u,y,z+.002) for u,y,z in [top(x,s*(.704+.1305*(x+2.272)/1.362)) for x in seq(-2.272,-.91,132)]],.00185,seam,body)
box('Flat floor',(0,0,.152),(3.42,1.29,.077),dark,body,.027)
# Glasshouse cross-sections from cowl to rear deck
def roof(x):return interp(x,[(-.91,.936),(-.742,1.042),(-.48,1.20),(-.279,1.303),(-.077,1.362),(.163,1.395),(.373,1.397),(.65,1.387),(.965,1.339),(1.24,1.267),(1.57,1.143),(1.818,1.06),(2.015,.993)])
def belt(x):return interp(x,[(-.91,.864),(-.68,.883),(.5,.927),(1.06,.974),(1.41,1.019),(2.015,.966)])
def cw(x):return interp(x,[(-.91,.758),(-.62,.736),(-.19,.652),(.35,.624),(.85,.605),(1.32,.62),(2.015,.681)])
def bw(x):return interp(x,[(-.91,.81),(-.3,.818),(.56,.817),(1.13,.825),(2.015,.813)])
def canopy(x,t):
    a=abs(t)
    inset=smooth(-.144,.012,x)*(1-smooth(.712,.902,x))
    rib=inset*(.009*gauss(a-.368,.052)-.005*gauss(a-.475,.081))
    return x,t*cw(x),roof(x)-.024*t*t-.012*t**8+rib
def flank(x,t,s):
    y=cw(x)+(bw(x)-cw(x))*t+.021*sin(t*pi)
    return (x,s*y,(roof(x)-.036)*(1-t)+belt(x)*t)
def glazing(label,amount):
    m=mat(label,'13202B',.11,.36,.58)
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    mix=tree.nodes.new('ShaderNodeMixShader')
    tr=tree.nodes.new('ShaderNodeBsdfTransparent')
    mix.inputs[0].default_value=amount
    tr.inputs['Color'].default_value=(.9,.949,.98,1)
    tree.links.new(bs.outputs[0],mix.inputs[1])
    tree.links.new(tr.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs[0])
    return m
tint=glazing('Acoustic glass | front',.63)
privacy=glazing('Privacy glass | rear',.157)
wind=glazing('Solar control windshield',.349)
for x in (-.91,2.015):
    grid('Cowl seal',[[top(x,t),canopy(x,t)] for t in seq(-1,1,100)],black,cab)
for lo,hi,m,label in [(-.91,-.145,wind,'Windscreen'),(-.145,.899,black,'Carbon roof'),(.899,2.015,privacy,'Rear glass')]:
    grid(label,[[canopy(x,t) for t in seq(-1,1,90)] for x in seq(lo,hi,66)],m,cab)
    for x in (lo,hi):
        line('Window seal',[canopy(x,t) for t in seq(-1,1,96)],.008,black,cab)
        if m!=black:
            grid('Ceramic frit',[[tuple(Vector(canopy(x+(1 if x==lo else -1)*i,t))+Vector((0,0,.001))) for i in [0,.017,.032]] for t in seq(-1,1,80)],black,cab)

for s in (-1,1):
    for lo,hi in ((-.91,-.703),(1.369,2.015)):
        grid('Pillars',[[flank(x,t,s) for t in seq(0,1,26)] for x in seq(lo,hi,62)],paint,cab,s<0)
    grid('Door cap',[[flank(x,1,s),(x,s*bw(x),belt(x)-.142)] for x in seq(-.91,2.015,152)],paint,cab,s<0)
    line('Roof gutter',[canopy(x,s) for x in seq(-.91,2.015,100)],.012,paint,cab)
    def win(x,t):
        upper=interp(x,[(-.703,.892),(-.53,1.002),(-.334,1.126),(-.143,1.213),(.046,1.269),(.295,1.29),(.577,1.294),(.822,1.262),(1.047,1.204),(1.211,1.159),(1.337,1.098),(1.369,1.067)])
        lower=interp(x,[(-.703,.891),(-.445,.912),(.05,.933),(.508,.967),(.861,.991),(1.198,1.036),(1.334,1.054),(1.369,1.067)])
        z=(1-t)*upper+t*lower
        v=(roof(x)-.036-z)/(roof(x)-.036-belt(x))
        a,b,c=flank(x,v,s)
        return a,b+s*.009,c
    for j in (0,1):
        grid('Window aperture',[[tuple(Vector(flank(x,j,s)).lerp(Vector(win(x,j)),t)) for t in seq(0,1,8)] for x in seq(-.703,1.369,176)],paint,cab,(s<0)!=j)
    for j in (0,1):
        grid('Frameless side glass' if not j else 'Quarter window',[[win((.622-.085*t)*r+(-.703 if j==0 else 1.369)*(1-r),t) for t in seq(0,1,30)] for r in seq(0,1,90)],tint if not j else privacy,cab,(s<0)!=j)
    line('Hofmeister surround',[win(x,0) for x in seq(-.703,1.369,170)]+[win(x,1) for x in seq(1.369,-.703,170)],.012,black,cab,True)
    def post(t,h):
        x,y,z=win(.621-.085*t+h,t)
        return (x,y+s*(.005-.002*(h/.037)**2),z)
    grid('Gloss B pillar',[[post(t,h) for h in seq(-.034,.034,12)] for t in seq(0,1,38)],black,cab)
    line('B pillar weatherstrip',[post(t,-.032) for t in seq(0,1,35)],.0035,seam,cab)
    line('C pillar return',[win(x,t) for x,t in [(1.23,.07),(1.245,.31),(1.265,.71),(1.257,.92),(1.245,1)]],.006,black,cab)
    # Twin stalk mirror with recessed glass and the upper M fin.
    g=Mesh()
    g.beam((-.65,.795*s,.913),(-.45,.975*s,.971),.026,black,18)
    g.beam((-.559,.798*s,.914),(-.403,1.008*s,.975),.021,black,16)
    g.finish('Aero mirror • mounting foot',cab)
    mesh('Sail trim',[(-.683,s*.835,.895),(-.575,s*.83,.907),(-.57,s*.799,.969),(-.61,s*.876,.932)],[(0,1,3),(1,2,3),(2,0,3)],black,cab)

    def power(v,n=.69):return math.copysign(abs(v)**n,v)
    def mirror(t,x,scale):
        return (-.44+x+.025*cos(t),s*(1.011+.114*scale*power(cos(t))),1.011+.066*scale*power(sin(t))+.007*cos(t))
    grid('M gloss mirror housing',[[mirror(t,x,k) for x,k in [(-.117,.01),(-.111,.39),(-.094,.68),(-.066,.89),(-.028,.996),(.018,1),(.047,.97),(.056,.937),(.057,.86),(.045,.821)]] for t in seq(0,tau,70)],black,cab)
    grid('Aspheric mirror insert',[[mirror(t,.046+.008*(1-k*k),k) for k in seq(.001,.86,13)] for t in seq(0,tau,72)],silver,cab)
    line('Signal lens',[mirror(.152,x,k+.006) for x,k in [(-.108,.51),(-.094,.68),(-.066,.89),(-.028,.996),(.018,1),(.036,.985)]],.004,alloy,cab)
    line('Mirror LED',[mirror(t,-.071,.892) for t in seq(.067,1.95,30)],.0035,silver,cab)
    grid('Mirror upper wing',[[(-.502+.049*v+.013*u,s*(.817+.238*u),1.062+.011*sin(u*pi)-.014*v-.009*u) for v in (0,.23,.88,1)] for u in seq(0,1,26)],black,cab)
    line('Mirror horn',[(-.5+.014*u,s*(.818+.237*u),1.062+.012*sin(u*pi)-.008*u) for u in seq(0,1,26)],.005,black,cab)

# Visible interior
interior=collection('07  Cabin • carbon buckets')
leather=mat('Merino leather','211F22',.47,.05)
hide=mat('Fiona red leather','992227',.42,.06)
box('Instrument panel',(-.617,0,.817),(.547,1.567,.18),leather,interior,.065)
box('Parcel shelf',(1.507,0,.858),(1.104,1.59,.233),leather,interior,.072)
box('Cockpit display',(-.496,-.286,.946),(.056,.783,.143),black,interior,.025)
box('Interior floor',(.16,0,.34),(2.82,1.565,.29),leather,interior,.066)
for s in (-1,1):
    box('Upper door card',(.237,s*.753,.735),(2.17,.111,.346),leather,interior,.03)
    center_y=.369*s
    g=Mesh()
    g.uv(.206,center_y,.549,.306,.243,.096,leather,48,24)
    g.uv(.378,center_y,.882,.077,.235,.282,black,44,24)
    g.uv(.322,center_y,.876,.071,.17,.267,leather,48,24)
    for h in (-1,1):
        g.uv(.301,center_y+.188*h,.861,.084,.055,.202,hide,32,18)
        g.beam((.385,center_y+.057*h,1.048),(.428,center_y+.057*h,1.19),.016,alloy,16)
    g.uv(.411,center_y,1.177,.078,.135,.104,leather,42,24)
    g.uv(.358,center_y,1.17,.049,.123,.09,leather,36,22)
    g.finish('M sport seat',interior)
    box('Seat emblem',(.281,center_y,1.101),(.018,.081,.03),black,interior,.005)
    for j,m in enumerate((blue,alloy,red)):
        box('Seat M slash',(.27,center_y+.017-.008*j,1.102),(.002,.006,.016),m,interior,.001)
    line('Piping',[(.271,center_y+s*.218,.734),(.257,center_y+s*.236,.862),(.287,center_y+s*.212,.983),(.331,center_y+s*.179,1.039)],.0045,red,interior)
    line('Interior pillar',[(.537,s*.762,.948),(.622,s*.611,1.294)],.027,black,interior)
g=Mesh()
g.beam((-.439,-.371,.817),(-.229,-.371,.885),.05,leather,28)
g.beam((-.251,-.371,.884),(-.196,-.371,.905),.067,black,32)
for t in (0,pi,pi*1.5):
    g.beam((-.221,-.371,.891),(-.224-.048*sin(t),-.371+.166*cos(t),.895+.156*sin(t)),.024,alloy,12)
g.finish('Steering • hub',interior)
line('M leather wheel',[(-.224-.048*sin(t),-.371+.166*cos(t),.895+.156*sin(t)) for t in seq(0,tau,64)],.019,leather,interior,True)

g=Mesh()
g.beam((-.36,0,1.249),(-.313,0,1.184),.018,black,16)
g.uv(-.314,0,1.187,.036,.142,.046,black,32,16)
g.uv(-.283,0,1.187,.016,.127,.035,alloy,32,16)
g.finish('Interior mirror',interior)
for s in (-1,1):
    g=Mesh()
    g.uv(1.183,s*.341,1.033,.072,.147,.086,leather,30,18)
    g.finish('Rear head restraint',interior)
    line('Wiper blade',[(x-.008,y,z+.009) for x,y,z in [canopy(-.861+.017*cos(t*pi),s*t) for t in seq(.013,.858,50)]],.006,black,cab)
    line('Wiper linkage',[(-.839,.133*s,.954),(-.851,.46*s,.962),(-.839,.558*s,.949)],.006,black,cab)
# Front and rear fascias, with curved inserts projected onto the bumper
def fascia(q,y,z,d=0):
    # Crown and recesses share the same support surface with the lighting and trim.
    Y=abs(y);t=Y/side_y(q*2.4,z)
    x=q*(2.4+d)+(sx(q*2.4,z)-q*2.4)*(arc_plan(t) if q<0 else t**3.7)
    # Tangent adjustment over the last 12 percent of the corner.
    x+=q*(.028 if q==1 else .019)*(1-t)*min(1,max(0,(t-.83)/.17))**3*6
    if q<0:
        # Lower air ducts, the painted diagonal blades and the crease below the lights.
        wing=smooth(.267,.41,Y)*(1-smooth(.63,.798,Y))
        lip=interp(z,[(.11,-.005),(.18,.012),(.268,.04),(.39,.034),(.469,-.023),(.485,-.022),(.538,.003),(.67,0)])
        x+=wing*lip
        x-=.032*gauss(Y-(.619-.57*(z-.285)),.087)*smooth(.165,.262,z)*(1-smooth(.379,.45,z))
        x+=.012*gauss(z-.43,.164)*(1-smooth(.242,.32,Y))
        x-=.006*gauss(Y,.065)*smooth(.43,.599,z)
        x+=.015*(1-smooth(.212,.314,Y))*smooth(.578,.675,z)
        x-=.008*gauss(Y,.068)*smooth(.492,.632,z)
        x+=.005*gauss(Y-.111,.036)*smooth(.57,.646,z)

    else:
        # Deeper trunk bowl below the registration light bar.
        recess=smooth(.524,.579,z)*(1-smooth(.725,.764,z))*(1-smooth(.305,.595,Y))
        x-=.079*recess
        x+=.042*gauss(z-.477,.093)*(1-smooth(.65,.825,Y))
        x-=.024*gauss(z-.324,.066)*(1-smooth(.612,.83,Y))
        x-=.008*gauss(z-.596,.077)*gauss(Y-.677,.101)
        x+=.018*(1-smooth(.578,.676,Y))*smooth(.396,.433,z)*(1-smooth(.459,.534,z))
        x-=.013*gauss(z-.404,.034)*gauss(Y-.413,.405)
        x+=.021*gauss(z-.784,.067)*gauss(Y-.515,.186)
    return x,y,z
def bumper_z(q,t):
    return .146+(bottom(q*2.4)-.146)*abs(t)**2.6 if q<0 else .208+.097*abs(t)**2.5
def round_path(coords,k=.15):
    pts=[Vector(a) for a in coords];result=[]
    for i,p in enumerate(pts):
        a=p.lerp(pts[i-1],k);b=p.lerp(pts[(i+1)%len(pts)],k)
        for t in seq(0,1,6):result.append(tuple((1-t)**2*a+2*t*(1-t)*p+t*t*b))
        nxt=pts[(i+1)%len(pts)].lerp(p,k)
        result.extend(tuple(b.lerp(nxt,t)) for t in seq(0,1,8)[1:-1])
    return result
def insert(name,q,s,coords,m,d=.01,trim=None,r=.006,k=.14):
    path=round_path(coords,k)
    y0=sum(p[0] for p in path)/len(path); z0=sum(p[1] for p in path)/len(path)
    rows=[[fascia(q,s*(y0+(y-y0)*t),z0+(z-z0)*t,d) for y,z in path+[path[0]]] for t in seq(.001,1,12)]
    coll=face if q<0 else rear
    grid(name,rows,m,coll)
    if trim:line(name+' • lip',rows[-1][:-1],r,trim,coll,True)
def strip(name,q,s,path,d,r,m):
    pts=[]
    for a,b in zip(path,path[1:]):
        for t in seq(0,1,8)[:-1]:
            y,z=Vector(a).lerp(Vector(b),t);pts.append(fascia(q,s*y,z,d))
    pts.append(fascia(q,s*path[-1][0],path[-1][1],d))
    line(name,pts,r,m,face if q<0 else rear)
for q in (-1,1):
    x=q*2.4
    rows=[]
    for t in seq(-1,1,234 if q<0 else 182):
        row=[fascia(q,t*side_y(x,z),z) for z in seq(bumper_z(q,t),shoulder(x),112)]
        cap=Vector(top(x,t)); edge0=Vector(row[-1]);h=cap.z-edge0.z
        if q<0:
            # One continuous longitudinal section, from the kidneys to the cowl.
            # Cubic tangents measured on the bumper and on the upper hood.
            p0=edge0; p3=Vector(top(-2.287,t))
            p1=p0+(p0-Vector(row[-3]))*5.15
            p2=p3-(Vector(top(-2.286,t))-Vector(top(-2.288,t)))*34
            for u in seq(0,1,54)[1:]:
                p=(1-u)**3*p0+3*u*(1-u)**2*p1+3*u*u*(1-u)*p2+u**3*p3
                raw=Vector(top(-2.4+u*.113,t))
                row.append(tuple(p.lerp(raw,smooth(.79,.997,abs(t)))))
            row.extend(top(a,t) for a in seq(-2.287,-.91,182)[1:])
        else:
            for a in seq(0,1,9)[1:]:
                pt=edge0.lerp(cap,a)
                pt.z+=h*.21*a*(1-a)
                row.append(tuple(pt))
        rows.append(row)
    skin=grid('Bumper cover' if q>0 else 'Nose • continuous hood and bumper skin',rows,paint,body,q<0)
    if q<0:front_skin=skin
    grid('Lower valance',[[fascia(q,t*side_y(x,bumper_z(q,t)),bumper_z(q,t)+dz,d) for d,dz in [(-.08,.028),(.003,.005),(.009,-.008),(.005,-.054),(-.115,-.045)]] for t in seq(-1,1,128)],black,body)
    g=Mesh()
    if q<0:continue
    z=.844
    for rad,dep,m in [(.049,.01,silver),(.045,.014,black),(.032,.018,white)]:
        g.beam(fascia(q,0,z,dep),fascia(q,0,z,dep+.006),rad,m,48)
    for i in (0,2):
        pts=[fascia(q,0,z,.026)]+[fascia(q,.031*cos(t),z+.031*sin(t),.026) for t in seq(i*pi/2,(i+1)*pi/2,12)]
        g.part(pts,[tuple(range(len(pts)))],blue)
    g.finish('BMW • enamel roundel',body)
for s in (-1,1):
    insert('Kidney surround',-1,s,[(.028,.586),(.066,.642),(.218,.641),(.259,.619),(.306,.483),(.294,.349),(.243,.257),(.187,.178),(.067,.175),(.027,.241)],dark,.016,black,.015,.23)
    for z in seq(.221,.607,9):
        w=interp(z,[(.22,.202),(.32,.261),(.43,.286),(.52,.28),(.61,.24)])
        strip('Kidney slat',-1,s,[(.031+max(0,z-.56)*.38,z),(w,z)],.024,.0074,black)
        strip('Slat lower edge',-1,s,[(.031+max(0,z-.56)*.38,z+.005),(w-.001,z+.005)],.028,.0014,alloy)
    insert('Side intake',-1,s,[(.284,.17),(.35,.36),(.56,.366),(.646,.248),(.576,.191),(.499,.172)],dark,.012,black,.008)
    g=Mesh()
    for row in range(6):
        z=.193+row*.029
        for j in range(10):
            y=.327+.037*j+.0185*(row%2)
            if y<.313+.326*(z-.19) or y>.614-abs(z-.245)*.72:continue
            pts=[fascia(-1,s*(y+.0205*cos(t)),z+.017*sin(t),.018) for t in seq(0,tau,6)]
            for a,b in zip(pts,pts[1:]):g.beam(a,b,.0017,alloy,5)
    g.finish('Air intake • honeycomb',face)
    insert('Air curtain',-1,s,[(.728,.198),(.774,.236),(.77,.417),(.753,.465),(.734,.426)],black,.012)
    # Folded blade running down into each outer duct
    bladeLeft=[(.502,.430),(.552,.365),(.622,.26),(.582,.206)]
    bladeRight=[(.662,.451),(.704,.394),(.725,.236),(.701,.19)]
    rows=[]
    for r in seq(0,3,42):
        ay,az,by,bz=[interp(r,list(enumerate(v))) for v in zip(*[a+b for a,b in zip(bladeLeft,bladeRight)])]
        rows.append([fascia(-1,s*(ay*(1-u)+by*u),az*(1-u)+bz*u,.004+(.03+.012*sin(r))*(1-u)**2*sin(pi*r/3)) for u in seq(0,1,24)])
    grid('Outer air scoop • returned cheek',rows,paint,face)
    grid('Air guide • inner fold',[[row[0],(row[0][0]+.056,row[0][1],row[0][2]-.012)] for row in rows],paint,face)
    strip('Corner blade',-1,s,[(.544,.162),(.616,.186),(.73,.209),(.759,.205)],.014,.012,black)

    insert('Adaptive LED housing',-1,s,[(.334,.582),(.389,.606),(.663,.644),(.718,.64),(.711,.536),(.639,.515),(.421,.513),(.351,.542)],black,.014,seam,.006,.22)
    for i in range(2):
        y=.416+.164*i
        z=.556+.011*i
        strip('DRL double hook',-1,s,[(y-.041,z+.006),(y-.013,z-.014),(y+.054,z-.014),(y+.104,z+.033)],.031,.0065,led)
        strip('Projector brow',-1,s,[(y-.012,z+.027),(y+.069,z+.027)],.028,.011,alloy)
    strip('Optic top edge',-1,s,[(.368,.59),(.636,.626),(.685,.631)],.022,.0035,silver)
    insert('Tail lamp cluster',1,s,[(.292,.782),(.536,.802),(.73,.852),(.75,.77),(.696,.708),(.607,.716),(.543,.74),(.347,.743)],ruby,.016,black,.007,.18)
    strip('Sculpted rear LED',1,s,[(.314,.777),(.472,.779),(.553,.778),(.587,.773),(.663,.743),(.716,.749)],.027,.008,stop)
    strip('Light blade',1,s,[(.364,.757),(.519,.757)],.024,.004,alloy)
    insert('Diffuser undertray',1,s,[(0,.172),(0,.365),(.55,.365),(.626,.346),(.684,.266),(.788,.253),(.767,.208),(.644,.193),(.548,.162)],black,.018)
    insert('Rear vertical reflector',1,s,[(.754,.264),(.773,.267),(.776,.466),(.768,.492),(.751,.445)],ruby,.013,black,.004)
    strip('Reflector optic',1,s,[(.762,.277),(.763,.456)],.019,.0028,red)
    # Raised lip and several returns under the rear bumper.
    section=[]
    for t in seq(0,1,88):
        y=.773*t
        z=interp(t,[(0,.355),(.627,.353),(.739,.345),(.815,.308),(.858,.252),(1,.258)])
        section.append([fascia(1,s*y,z+dz,d) for dz,d in [(.023,.003),(.008,.029),(0,.05),(-.009,.052),(-.022,.017),(-.029,.002)]])
    grid('Continuous gloss diffuser border',section,black,rear)
    line('Diffuser catchlight',[row[2] for row in section],.0024,alloy,rear)
    for y in (.33,.455):
        g=Mesh()
        g.beam((2.251,y*s,.212),(2.409,y*s,.212),.053,dark,56)
        g.finish('Recessed tailpipe bore',rear)
        grid('Rolled exhaust lip',[[(x,y*s+r*cos(t),.212+r*sin(t)) for x,r in [(2.335,.056),(2.451,.056),(2.454,.054),(2.453,.05),(2.408,.05)]] for t in seq(0,tau,72)],alloy,rear)
        grid('Burnished inner tube',[[(x,y*s+.049*cos(t),.212+.049*sin(t)) for x in (2.406,2.452)] for t in seq(0,tau,56)],black,rear)
    grid('Side spats • deep return',[[ (x+offset,s*y,z) for offset,y,z in [(-.059,.54,.166),(-.025,.586,.175),(-.04,.713,.211),(-.089,.786,.234),(-.097,.795,.26),(-.062,.759,.268),(-.015,.608,.298),(-.026,.536,.275),(-.059,.54,.166)]] for x in seq(2.148,2.401,24)],black,rear)
    grid('Venturi tunnel', [[(x,s*y,z) for y,z in [(.204,.154),(.208,.308),(.53,.308),(.538,.164),(.57,.182),(.56,.325),(.198,.325),(.196,.146)]] for x in (2.166,2.379,2.405)],black,rear)
    for y in (.22,.542,.58):
        profile=[(2.24,.146),(2.401,.144),(2.417,.167),(2.417,.298),(2.395,.329),(2.24,.312)]
        mesh('Diffuser strake',[(x,s*y+o,z) for o in (-.009,.009) for x,z in profile],[(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)],black,rear,False,.004)
    box('Center floor fin',(2.371,s*.109,.158),(.128,.219,.026),black,rear,.01)
    line('Hockey stick sill',[(x,s*.883,.151) for x in seq(-.93,.89,10)],.012,alloy,body)
def deck(y,d,z):
    t=y/.86
    X,Y,Z=top(2.294+d,t)
    return X,Y,Z+z*(1-.48*abs(t)**5)
grid('Carbon kick • swept deck lip',[[deck(y,d,z) for d,z in [(-.075,0),(-.028,.009),(.029,.022),(.057,.038),(.069,.036),(.069,.023),(.048,.001),(0,-.003)]] for y in seq(-.75,.75,112)],black,rear)
def lettering(name,content,pos,size,rot,c,m=white):
    data=bpy.data.curves.new(name,'FONT');data.body=content;data.size=size;data.align_x='CENTER';data.align_y='CENTER';data.extrude=.0007
    o=bpy.data.objects.new(name,data);c.objects.link(o);o.location=pos;o.rotation_euler=(pi/2,0,rot);data.materials.append(m)
for s in (-1,1):
    strip('Rear trunk shut line',1,s,[(.603,.795),(.596,.748),(.58,.671),(.555,.615),(.527,.577),(.488,.555),(.424,.543),(0,.543)],.005,.0029,seam)

    strip('Front splitter',-1,s,[(0,.139),(.24,.136),(.61,.13),(.78,.146)],.026,.015,black)
    # Clear smoked lenses across the upper section of the light cluster.
    for i in range(4):
        strip('Rear light guide fluting',1,s,[(.6,.789+.004*i),(.66,.802+.005*i),(.709,.809+.007*i)],.023,.0015,alloy)
    strip('Lamp panel seam',1,s,[(.586,.795),(.583,.739)],.032,.0025,black)
    strip('Registration recess',1,s,[(0,.755),(.218,.755),(.318,.755)],.007,.005,black)
    # A continuous lens crossing the radius between the end panel and each wing.
    for q in (-1,1):
        front=q<0
        coll=face if front else rear
        X=q*2.4
        if front:
            keys=[(-2.4,.552,.661),(-2.31,.568,.683),(-2.195,.59,.702),(-2.08,.623,.707),(-1.994,.651,.686),(-1.967,.665,.667)]
        else:
            keys=[(1.856,.873,.874),(1.891,.85,.906),(2.042,.794,.906),(2.236,.755,.887),(2.351,.75,.869),(2.4,.744,.86)]
        def wrap(u,v,d=.009):
            if u<0:
                t=1+u
                lo,hi=(.52+.032*t,.643+.018*t) if front else (.705+.039*t,.847+.013*t)
                z=lo+(hi-lo)*v
                y0=.669 if front else .695
                y=y0+(side_y(X,z)-y0)*t
                if front:
                    a=Vector(fascia(q,s*y,z,d*(1.76-.84*t)))
                    a.y+=s*d*t**3
                    a.x+=d*.92*t**4
                    return a
                return fascia(q,s*(y+d*t**4),z,d*(2.15-1.15*t)+d*.84*t**4)
            x=X-q*u
            lo,hi=[interp(x,[(k[i],k[j]) for k in keys]) for i,j in [(0,1),(0,2)]]
            z=lo+(hi-lo)*v
            return sx(x,z),s*(side_y(x,z)+d),z
        last=.433 if front else .544
        U=seq(-1,-.025,21)+seq(0,last,66)
        grid('Wraparound lens',[[wrap(u,v) for v in seq(0,1,14)] for u in U],black if front else ruby,coll)
        line('Optical gasket',[wrap(u,0) for u in U]+[wrap(u,1) for u in reversed(U)],.004,black,coll)
        if front:
            grid('Smoked edge reflector',[[wrap(u,v,.013) for v in seq(.25,.81,7)] for u in seq(.048,.39,28)],alloy,face)
            line('Headlight eyebrow',[wrap(u,.86,.015) for u in U],.003,silver,face)
            for j in range(9):
                line('Lens groove',[wrap(u,.23+j*.059,.014) for u in seq(-.79,.216,46)],.00071,alloy,face)
            for i in range(8):
                line('Optical prism',[wrap(.122+i*.019+t*.029,t,.016) for t in seq(.31,.73,6)],.00155,alloy,face)
            line('Lens lower reflection',[wrap(u,.131,.014) for u in seq(-.844,.328,62)],.0014,alloy,face)

        else:
            run=seq(-.79,-.006,22)+seq(0,.511,90)
            line('Rear LED return',[wrap(u,interp(u,[(-.79,.287),(-.3,.239),(0,.254),(.086,.304),(.161,.655),(.209,.794),(.322,.795),(.437,.703),(.511,.51)]),.016) for u in run],.012,stop,rear)
            grid('Ruby blade',[[wrap(u,v,.012) for v in (.225,.802)] for u in seq(.255,.505,50)],red,rear)
    for offset in (.448,.598):
        g=Mesh()
        z=.572 if offset<.5 else .591
        for rad,d1,d2,m in [(.031,.015,.022,black),(.025,.022,.025,silver),(.021,.025,.029,glass)]:
            g.beam(fascia(-1,s*offset,z,d1),fascia(-1,s*offset,z,d2),rad,m,40)
        g.uv(*fascia(-1,s*offset,z,.029),.009,.018,.018,glass,24,12)
        g.finish('Laser lens • double projector',face)
        strip('M laser blue accent',-1,s,[(offset-.029,z+.02),(offset+.022,z+.022),(offset+.046,z+.012)],.032,.0026,blue)
        strip('Optical facet',-1,s,[(offset+.034,z-.022),(offset+.054,z+.001),(offset+.029,z+.018)],.033,.0022,silver)
    # rear fender crease and flush fuel door
    if s>0:
        outline=round_path([(1.43,.885),(1.616,.876),(1.633,.769),(1.447,.779)],.24)
        line('Fuel door',[(x,s*(side_y(x,z)+.002),z) for x,z in outline],.002,seam,body,True)
for q in (-1,1):
    # Block lettering around the enamel hub, recessed inside the silver bezel.
    if q<0:continue
    z=.844
    for j,char in enumerate('BMW'):
        a=(j-1)*.586
        pos=fascia(q,q*.0385*sin(a),z+.0385*cos(a),.022)
        lettering('Roundel type',char,pos,.0105,q*pi/2,face if q<0 else rear,white)
        obj=list((face if q<0 else rear).objects)[-1]
        from mathutils import Matrix
        obj.rotation_euler=(obj.rotation_euler.to_matrix()@Matrix.Rotation(-a,3,'Z')).to_euler()
for s in (-1,1):
    for q in (-1,1):
        for y,z in ([(.642,.381),(.334,.411)] if q<0 else [(.657,.423),(.269,.405)]):
            line('Park distance sensor',[fascia(q,s*y+.013*cos(t),z+.013*sin(t),.0025) for t in seq(0,tau,36)],.00135,alloy,body,True)
    line('Hood edge',[(x,y,z+.001) for x,y,z in [top(-2.285+.013*(t/.704)**2+.003*gauss(t-.158,.032),s*t) for t in seq(0,.704,93)]],.00165,seam,body)
    line('Boot aperture',[(x,y,z+.001) for x,y,z in [top(x,s*(.751+.071*(2.4-x)/.39)) for x in seq(1.989,2.4,45)]],.00185,seam,body)
    strip('Boot lid shoulder joint',1,s,[(.595,.828),(.592,.866),(.59,.936)],.005,.0023,seam)
for q in (-1,1):
    z=.399 if q<0 else .66
    c=face if q<0 else rear
    baseX=-2.392 if q<0 else 2.342
    box('Number plate mount',(baseX,0,z),(.049,.448,.088),black,c,.008)
    box('Display plate',(baseX+q*.026,0,z),(.016,.482,.106),black,c,.008)
    lettering('Show plate','T H E   M 4',(baseX+q*.036,0,z),.046,q*pi/2,c)
    y=-.18 if q<0 else .392
    z=.576 if q<0 else .876
    x=fascia(q,y,z,.034 if q<0 else .012)[0]
    lettering('M4 badge','M4',(x,y,z),.04,q*pi/2,c,silver)
    for j,m in enumerate((blue,alloy,red)):
        box('M tricolour',(x,y-q*(.047-.009*j),z),(.004,.008,.026),m,c,.001)
# Radial wheel construction
for a in axles:
    R=.253 if a<0 else .264
    for s in (-1,1):
        y0=.809 if a<0 else .803
        def radial(r,t,d):return a+r*cos(t),s*(y0+d),.345+r*sin(t)
        def revolve(name,profile,m):
            grid(name,[[radial(r,t,d) for r,d in profile] for t in seq(0,tau,112)],m,wheels,s>0)
        profile=[(R,-.124),(.297,-.138),(.331,-.115),(.343,-.087),(.345,-.056),(.345,.062),(.341,.097),(.329,.12),(.314,.131),(R+.022,.139),(R,.13),(R,.095),(R,-.124)]
        revolve('Performance tyre',profile,rubber)
        for radius in (R+.013,R+.016,.307,.314,.318,.320):
            revolve('Sidewall moulding',[(radius-.001,.134),(radius,.136),(radius+.001,.134)],rib)
        for d in (-.072,-.024,.024,.072):
            revolve('Tread grooves',[(.345,d-.004),(.346,d),(.345,d+.004)],dark)
        g=Mesh()
        for i in range(146):
            t=i*tau/146
            g.beam(radial(.318,t,.13),radial(.344,t+.046,.079),.002,rib,5)
            if i%3==0:g.beam(radial(.338,t,.111),radial(.345,t-.017,.056),.0016,dark,5)
        g.finish('Tyre shoulder sipes',wheels)
        revolve('Rim barrel',[(R,-.1),(R,.133),(R-.013,.139),(R-.017,.124),(R-.012,-.1)],alloy)
        revolve('Diamond cut rim',[(R,.133),(R-.002,.14),(R-.006,.141),(R-.007,.134)],silver)
        g=Mesh()
        for radius,d1,d2,m in [(.195,.031,.047,disc),(.099,.06,.082,alloy),(.057,.074,.144,black),(.036,.143,.15,black),(.025,.15,.153,white)]:
            g.beam(radial(0,0,d1),radial(0,0,d2),radius,m,80)
        for i in (0,2):
            pts=[radial(0,0,.154)]+[radial(.024,t,.154) for t in seq(i*pi/2,(i+1)*pi/2,12)]
            g.part(pts,[tuple(range(len(pts)))],blue)
        for i in range(5):
            t=tau*i/5
            g.beam(radial(.043,t,.142),radial(.043,t,.149),.0075,silver,6)
        for j in range(3):
            for i in range(36):
                t=tau*(i+.41*j)/36
                g.beam(radial(.142+.018*j,t,.047),radial(.142+.018*j,t,.048),.0046,dark,7)
        g.box(a+(.17 if a<0 else -.17),s*(y0+.079),.355,.067,.052,.182,red)
        g.finish('M compound rotor • drilled',wheels,.001)
        graphite=mat('Jet black • forged','222328',.27,.7,.26)
        g=Mesh()
        # Five twin spokes with the inner pentagons taken from the front wheel study.
        def blade(points,w,shade):
            for (r1,t1,d1),(r2,t2,d2) in zip(points,points[1:]):
                vs=[]
                for r,t,d in [(r1,t1,d1),(r2,t2,d2)]:
                    for dx,dz in [(-w,-.023),(-w,-.004),(-w+.002,0),(w-.002,0),(w,-.004),(w,-.023)]:
                        vs.append(radial(r,t+dx/r,d+dz))
                for j in range(6):
                    k=(j+1)%6
                    g.part(vs,[(j,k,k+6,j+6)],shade if j==2 else graphite)
        for i in range(5):
            t=tau*i/5+.288
            for h in [-1,1]:
                branch=[(.039,t+h*.245,.144),(.068,t+h*.242,.13),(.092,t+h*.333,.129),(.123,t+h*.33,.13)]
                blade(branch,.009,graphite)
                finger=[(.116,t+h*.319,.13),(.141,t+h*.312,.126),(.178,t+h*.31,.126),(R-.005,t+h*.315,.139)]
                blade(finger,.012,graphite)
                edgePath=[(.048,t+h*.26,.146),(.076,t+h*.265,.135),(.103,t+h*.203,.133),(.126,t+h*.214,.133),(.17,t+h*.258,.129),(R-.005,t+h*.279,.142)]
                for a1,b1 in zip(edgePath,edgePath[1:]):
                    g.beam(radial(*a1),radial(*b1),.00224,silver,7)
                for a1,b1 in zip(finger,finger[1:]):
                    p=[radial(r,T+h*.009/r,d+.0015) for r,T,d in (a1,b1)]
                    g.beam(*p,.0017,silver,7)
                bridge=[(.135,t+h*.31,.126),(.114,t+h*.488,.127),(.097,t+h*pi/5,.131)]
                blade(bridge,.008,graphite)
                for a1,b1 in zip(bridge,bridge[1:]):
                    g.beam(*[radial(r,T,d+.002) for r,T,d in (a1,b1)],.0018,silver,6)
            blade([(.126,t-.227,.13),(.138,t,.129),(.126,t+.227,.13)],.007,graphite)
            for k in [-1,1]:
                g.beam(radial(.126,t+k*.21,.133),radial(.139,t,.131),.002,silver,7)
        g.finish('Bi-colour forged • double-spoke web',wheels)
        g=Mesh()
        for i in range(32):
            t=i*tau/32
            pa=radial(.11,t,.064)
            g.beam(pa,radial(.11,t,.07),.0037,black,7)
        g.finish('Brake rotor fasteners',wheels)
        revolve('Turned rotor hat',[(.106,.064),(.111,.061),(.122,.058),(.124,.047)],alloy)
        revolve('Rotor outer lip',[(.191,.047),(.194,.047),(.195,.044)],silver)
        for z in [.303,.405]:
            g=Mesh()
            g.uv(a+(.168 if a<0 else -.168),s*(y0+.092),z,.033,.018,.046,red,18,14)
            g.finish('Caliper housing',wheels)
        for base_angle,label in [(1.337,'MICHELIN'),(4.4,'PILOT  SPORT   4 S')]:
            for k,letter in enumerate(label):
                if letter==' ':continue
                T=base_angle-s*(-.062)*(k-(len(label)-1)*.5)
                data=bpy.data.curves.new('Moulded sidewall','FONT');data.body=letter;data.size=.019;data.align_x='CENTER';data.align_y='CENTER';data.extrude=.0005
                o=bpy.data.objects.new('Tyre emboss',data);wheels.objects.link(o);o.location=radial(.295,T,.1379)
                from mathutils import Matrix
                o.rotation_euler=(Matrix.Rotation(-s*pi/2,4,'X')@Matrix.Rotation(-s*(T-pi/2),4,'Z')).to_euler()
                data.materials.append(rib)
        
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
# Transparent film. Outdoor lighting only, no ground, sweep, flags or lights.
world=bpy.data.worlds.new('Open daylight • transparent');scene.world=world;world.use_nodes=True
nt=world.node_tree
env=nt.nodes.new('ShaderNodeTexEnvironment')
env.image=bpy.data.images.load(str(Path(bpy.utils.system_resource('DATAFILES'))/'studiolights/world/city.exr'))
env.image.pack()
coord=nt.nodes.new('ShaderNodeTexCoord')
rotate=nt.nodes.new('ShaderNodeMapping')
rotate.inputs['Rotation'].default_value[2]=-1.56
nt.links.new(coord.outputs['Generated'],rotate.inputs['Vector'])
nt.links.new(rotate.outputs[0],env.inputs[0])
hsv=nt.nodes.new('ShaderNodeHueSaturation')
hsv.inputs['Saturation'].default_value=.247
nt.links.new(env.outputs['Color'],hsv.inputs['Color'])
mix=nt.nodes.new('ShaderNodeMixRGB')
mix.inputs[0].default_value=.18
mix.inputs[2].default_value=(.68,.729,.787,1.)
nt.links.new(hsv.outputs['Color'],mix.inputs[1])
nt.links.new(mix.outputs['Color'],nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs[1].default_value=1.015
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA'
cams=[]
for name,pos,target,lens in [('Front',(-6.43,-5.32,1.942),(-.278,0,.673),57),('Rear',(6.13,-5.82,1.96),(.213,0,.659),56),('Haunch',(3.93,-6.86,1.62),(.13,0,.718),52),('Matched',(.186,-6.22,1.21),(.021,0,.696),36.8),('Profile',(0,-5.15,1.793),(0,0,.66),82)]:
    d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=2000;d.display_size=.18
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=pos;aim(o,target);cams.append(o)
    if name=='Profile':d.type='ORTHO';d.ortho_scale=5.51
for name,pos,lens in [('Nose',(-7.15,0,.945),55),('Tail',(7.15,0,.891),55),('Sky',(-.06,0,9.5),56),('Starboard',(-4.7,6.45,1.37),51),('BackRight',(4.29,6.57,1.52),48),('Above',(-4.98,5.37,4.52),44)]:
    d=bpy.data.cameras.new(name);d.lens=lens;d.display_size=.18;d.clip_end=300
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=pos;aim(o,(-.14,.17,.547) if name=='Above' else (0,0,.673));cams.append(o)
    if name=='Sky':o.rotation_euler=(0,0,0)
for name,pos,target,lens in [('Emblem',(-3.032,-.249,1.284),(-2.298,0,.727),71),('Bonnet',(-4.47,-1.525,1.71),(-1.90,-.02,.533),42),('Curve',(-3.23,-3.7,1.066),(-1.72,0,.527),60),('Flank',(-1.68,-6.4,.917),(-1.68,0,.666),94),('Plan',(-3.28,-.35,3.21),(-1.686,0,.776),36)]:
    d=bpy.data.cameras.new(name);d.lens=lens;d.clip_start=.015;d.display_size=.1
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=pos;aim(o,target);cams.append(o)
g=Mesh()
g.uv(.768,0,1.365,.105,.044,.021,black,32,14)
g.part([(.683,-.023,1.38),(.845,-.023,1.36),(.825,-.01,1.437),(.683,.023,1.38),(.845,.023,1.36),(.825,.01,1.437)],[(0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2),(0,3,4,1)],black)
g.finish('Roof antenna',cab,.006)
for obj in list(wheels.objects):
    if obj.type!='MESH':continue
    loc=sum((Vector(p) for p in obj.bound_box),Vector())/8
    pivot=Vector((min(axles,key=lambda x:abs(x-loc.x)),.806 if loc.y>0 else -.806,.345))
    from mathutils import Matrix
    obj.data.transform(Matrix.Translation(-pivot))
    obj.location=pivot
# The silhouette rails also map all mating parts, preserving shut lines.
def form(x,y,z):
    Y=abs(y)
    nose=smooth(1.615,2.376,-x)
    back=smooth(1.794,2.32,x)
    Z=z+nose*(.039*smooth(.14,.61,z))*(1-.298*smooth(.64,.93,Y))
    Z+=back*.013*smooth(.16,.644,z)
    # Soften the top-view corners and wrap the upper edge into the wings.
    X=x+nose*(.027*smooth(.578,.761,z)+.025*gauss(z-.215,.072))
    X-=back*.034*smooth(.774,.998,z)
    # Round off the outside of the lens as it approaches the front wing.
    if x < -1.96:
        Z+=.012*smooth(.546,.764,Y)*gauss(x+2.235,.175)*smooth(.52,.645,z)*(1-smooth(.671,.776,z))
    # Roll the two rear corners down around the trunk opening.
    Z-=back*.028*smooth(.68,.837,Y)*smooth(.68,.95,z)
    Z+=nose*.008*smooth(.51,.727,Y)*smooth(.56,.648,z)
    # Windscreen and roof perimeter bow into the centreline.
    glazing=smooth(.783,.955,z)*(1-smooth(.648,.85,Y))
    X+=glazing*(-.076*gauss(x+.91,.326)-.062*gauss(x+.145,.296)+.073*gauss(x-.9,.39)+.076*gauss(x-2.015,.235))
    end=gauss(x-2.21,.35)+gauss(x+2.218,.402)
    y*=1+end*(.035*gauss(z-.57,.262)-.019*gauss(z-.868,.119))
    # 2021 G82 Competition. Translate the bumper skins progressively outside
    # the arches. Wheel axes and the door cutlines stay fixed.
    X+=.03505*smooth(1.885,2.356,-X)-.06158*smooth(1.863,2.337,X)
    Z-=.01037*smooth(.908,1.34,Z)
    if z>1.387 and .614<x<.951 and Y<.049:
        Z-=.0328*smooth(1.387,1.437,z)
    if z>.88 and -.85<x<-.153 and Y>.825:
        y=math.copysign(.825+.836*(Y-.825),y)
    return X,y,Z
for coll in (body,cab,face,rear,interior):
    for ob in coll.objects:
        if ob.type=='MESH':
            for p in ob.data.vertices:p.co=form(*p.co)
            ob.data.update()
        elif ob.type=='CURVE':
            for sp in ob.data.splines:
                for p in sp.points:p.co=(*form(*p.co[:3]),1.)
        elif ob.type=='FONT':ob.location=form(*ob.location)
# Only the car is visible when the file opens.
for ob in studio.objects:ob.hide_set(True)
# Set the outer wing width from the measured peak of the final surface.
envelope=max(abs(p.co.y) for ob in body.objects if ob.name.startswith('Sculpted') for p in ob.data.vertices)
factor=.9435/envelope
for col in (body,cab,face,rear,wheels,interior):
    for obj in col.objects:
        obj.location.y*=factor
        if obj.type!='FONT':obj.scale.y*=factor
# Seat a thin, enamelled roundel on the evaluated skin in the car centre plane.
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
tree=BVHTree.FromPolygons([(p.co.x,p.co.y*factor,p.co.z) for p in front_skin.data.vertices],[p.vertices[:] for p in front_skin.data.polygons])
def surface(x,y=0):
    return tree.ray_cast(Vector((x,y,1.65)),Vector((0,0,-1)))[0]
anchor=-2.315
P=surface(anchor)
right=Vector((0,-1,0))
up=(surface(anchor+.007)-surface(anchor-.007)).normalized()
axis=right.cross(up).normalized()
print('Emblem seat',P,'Normal',axis,flush=True)
mark=collection('08  Bonnet emblem • 82 mm')
def circlept(r,t,d):return P+r*(right*cos(t)+up*sin(t))+d*axis
def dist(r,t):
    loc=circlept(r,t,.09)
    hit=tree.ray_cast(loc,-axis)[0]
    return (hit-P).dot(axis)
angles=seq(0,tau,145)
# Smooth the actual supporting surface over the badge seat. The perimeter tracks the curved paint.
def height(r,t):return .0032+.001*(1-(r/.041)**2)+.83*dist(r,t)
grid('Flush gasket',[[circlept(.0418,t,dist(.0418,t)-.0014),circlept(.0418,t,dist(.0418,t)+.0007),circlept(.041,t,height(.041,t)-.001),circlept(.0406,t,height(.0406,t))] for t in angles],seam,mark)
grid('Diamond-cut surround',[[circlept(r,t,height(r,t)+delta) for r,delta in [(.0412,-.0009),(.041,0),(.0405,.00032),(.0396,.00045),(.039,.00015),(.03885,0)]] for t in angles],silver,mark)
def enamel(name,ri,ro,a0,a1,m,d=0):
    grid(name,[[circlept(r,t,height(r,t)+d) for r in seq(ro,ri,12)] for t in seq(a0,a1,144 if a1-a0>5 else 41)],m,mark)
enamel('Black enamel ring',.023,.0391,0,tau,black)
enamel('Fine chrome partition',.00001,.0245,0,tau,silver,.00012)
for k in range(4):
    enamel('Cloisonné quadrant',.00016,.02375,k*pi/2+.008,(k+1)*pi/2-.008,white if k in (0,2) else blue,.00036)
for j,ch in enumerate('BMW'):
    angle=(j-1)*.746
    t=pi/2-angle
    r=.0316
    pos=circlept(r,t,height(r,t)+.00064)
    tx=right*cos(angle)-up*sin(angle);ty=right*sin(angle)+up*cos(angle)
    lettering('Roundel • '+ch,ch,pos,.0132,0,mark,white)
    o=mark.objects[-1];o.data.extrude=.0002;o.data.offset=.00016
    o.rotation_euler=Matrix((tx,ty,axis)).transposed().to_euler()
scene.camera=cams[0]
scene.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX'
for device in prefs.get_devices_for_type('OPTIX'):device.use=device.type=='OPTIX'
scene.cycles.device='GPU';scene.cycles.use_denoising=True;scene.cycles.max_bounces=8
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=100
draft='--draft' in sys.argv
scene.render.resolution_x=920 if draft else 2560
scene.render.resolution_y=550 if draft else 1530
scene.cycles.samples=12 if draft else 112
scene.cycles.adaptive_threshold=.011
scene.render.image_settings.color_depth='8' if draft else '16'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.camera=scene.camera;space.region_3d.view_perspective='PERSP';space.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion()
            space.overlay.show_overlays=False;space.shading.color_type='MATERIAL';space.shading.type='MATERIAL';space.shading.use_scene_world=True;space.shading.use_scene_lights=True
            space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
            space.shading.show_specular_highlight=True
            space.region_3d.view_distance=6.1
            space.region_3d.view_location=(0,0,.694)
bpy.context.preferences.filepaths.save_version=0
out=root/('work/clean' if draft else 'outputs/G82-Clean')
scene.render.filepath='//M4-Front.png'
if not draft:
    bpy.data.texts.load(str(root/'src'/'clean.py')).name='G82 • build source.py'
    bpy.data.texts.load(str(root/'src'/'geometry.py')).name='G82 • geometry.py'
    for block in bpy.data.texts:block.filepath=''
if not draft:
    scene['Reference']='G82 Competition Coupe | 2021 | 4794 x 1887 | wheelbase 2857 mm'
    scene['Finish']='Brooklyn Grey Metallic / C4P • outdoor environment • transparent background'
    scene['Environment']='Portland Landing Pad • Greg Zaal / Poly Haven • CC0 • packed'
    scene['Viewing']='Front, Rear, Matched, Nose, Tail, Sky, Above, BackRight, Starboard, Haunch, Profile, Emblem, Bonnet, Curve, Flank, Plan'
    scene['Source']='https://www.press.bmwgroup.com/asia/article/detail/T0324151EN/'
if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(out/'G82-Brooklyn-Grey-Clean.blend'),compress=True)
if '--build-only' in sys.argv:sys.exit(0)
scene.render.use_persistent_data=True
for idx in ([5,11,0,12,14] if draft else [0,12,11,5,14,3,15,1]):
    if not draft:
        scene.render.resolution_x,scene.render.resolution_y=(2400,1436) if idx in (0,12) else (1920,1148)
        scene.cycles.samples=80 if idx in (0,12) else 56
        scene.cycles.adaptive_threshold=.016
    cam=cams[idx]
    scene.camera=cam
    scene.render.filepath=str(out/('M4-'+cam.name+'.png'))
    bpy.ops.render.render(write_still=True)

if not draft:
    ring=out/'orbit';ring.mkdir(exist_ok=True)
    scene.render.resolution_x=1152;scene.render.resolution_y=648
    scene.render.image_settings.file_format='WEBP'
    scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.quality=94
    scene.cycles.samples=18;scene.cycles.adaptive_threshold=.033
    cam=cams[0].copy();cam.data=cams[0].data.copy();studio.objects.link(cam)
    scene.camera=cam
    for i in range(48):
        a=tau*i/48
        cam.location=(-8.32*cos(a),-8.32*sin(a),1.554+.27*sin(a*2)**2)
        cam.data.lens=52.1+11*cos(a)**4
        aim(cam,(-.27*cos(a),-.048*sin(a),.656))
        scene.render.filepath=str(ring/('%02d.webp'%i))
        bpy.ops.render.render(write_still=True)
