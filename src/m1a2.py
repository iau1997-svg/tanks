"""M1A2 SEP Abrams. Numbers come from vehicles/m1a2-abrams/FACTS.md; positions were measured off a scale drawing
(142 px per metre) and checked against photographs."""
from kit import *
NAME='m1a2_abrams'
PITCH=.19368; LINKS=78
WHEEL_X=[1.84,.897,.171,-.555,-1.281,-2.007,-2.733]; WHEEL_Z=.4225; TY=1.4225
SPROCKET=(-3.64,.93); SPROCKET_T=11; IDLER_X=2.82; IDLER_Z=.93; IDLER_R=.3175; ROLL=[(.55,1.115),(-1.75,1.115)]; ROLLER_R=.11
PROTO=('roadwheel','sprocket','roller','link')
TURRET=(0,0,1.555); GUN=(1.05,0,1.89); MUZZLE_X=5.42
NODES={ # name: (parent, pivot)
 'hull':(None,(0,0,0)),'turret':('hull',TURRET),'gun':('turret',GUN),
 'hatch_driver':('hull',(1.60,-.44,1.57)),'hatch_commander':('turret',(-1.14,-.48,2.60)),'hatch_loader':('turret',(-1.16,.47,2.43)),
 'mg_commander':('turret',(-.02,-.47,2.72)),'mg_loader':('turret',(-.36,.30,2.60)),'citv':('turret',(.175,.68,2.44)),'stowage':('turret',(-3.2,0,1.96)),
 # prototypes, instanced
 'roadwheel':(None,(0,0,0)),'sprocket':(None,(0,0,0)),'roller':(None,(0,0,0)),'link':(None,(0,0,0))}

def build(L):
    B=Build(L); n=B.n
    hull(B,n); turret(B,n); gun(B,n); roof(B,n); guns(B,n); stow(B,n); running(B,n)
    return B

def deckz(x): return float(np.interp(-x,[-3.42,-1.55,1.50,2.73,4.3],[1.18,1.49,1.50,1.745,1.745]))

# ------------------------------------------------------------------ HULL
def hull(B,n):
    B.node='hull'
    side=[(3.42,1.18),(3.405,1.145),(2.98,.66),(2.69,.432),(-3.97,.432),(-4.24,.93),(-4.26,1.745),(-2.73,1.745),(-1.50,1.50),(1.55,1.49)]
    B.add('tub',ext(side,-1.05,1.05),'nonskid',keep=3,uvs=.95)
    sp=[(2.57,1.36),(2.57,1.435),(1.50,1.49),(-1.50,1.50),(-2.73,1.745),(-4.26,1.745),(-4.26,1.41),(-3.2,1.37)]
    B.both('sponson',ext(sp,1.02,1.765),'nonskid',keep=3)
    # front mudguards: curved sheet, inner web, rubber flap
    f=[(2.578,1.437),(2.90,1.418),(3.12,1.372),(3.30,1.300),(3.43,1.212)]
    if B.L>=2: f=[f[0],f[2],f[4]]
    fo=f+[(x-.012*(1 if i>1 else .2),z-.022) for i,(x,z) in list(enumerate(f))[::-1]]
    B.both('mudguard',ext(fo,1.045,1.772),'nonskid',keep=3,ang=50)
    B.both('mudguard_web',ext([(2.60,1.43),(2.90,1.41),(3.12,1.364),(3.30,1.292),(3.42,1.207),(3.42,1.17),(2.60,1.30)],1.03,1.052),keep=1)
    fl=[(3.43,1.222),(3.475,1.05),(3.462,1.045),(3.415,1.215)]
    B.both('front_flap',ext(fl,1.075,1.765),'rubber',keep=2)
    B.bolts('flapbolt',row((3.425,1.11,1.225),(3.425,1.73,1.225),7),(.7,0,.7),.009,.007,both=True)
    B.bdet('flapstrip',cbox((3.432,1.42,1.212),(.008,.68,.035),.002,rot('y',-15)))
    B.bolts('mgb',row((2.63,1.09,1.436),(2.63,1.73,1.436),6)+row((2.8,1.735,1.428),(3.3,1.735,1.325),4),(0,0,1),.010,.008,both=True)
    B.bdet('mg_rib',cbox((2.95,1.41,1.421),(.55,.05,.008),.003,rot('y',4)),'nonskid')
    # nose: lower plate fittings
    for y in(.70,1.01):
        pr=[(3.30,1.30),(3.44,1.305),(3.52,1.24),(3.535,1.13),(3.50,1.045),(3.43,1.03),(3.36,1.10),(3.28,1.15)]
        c=circ(3.465,1.115,.036,14 if B.L<1 else 8)
        B.both(f'towlug{y}',ext(pr,y-.021,y+.021,holes=[c] if B.L<2 else ()),keep=2)
        B.weld(f'towlugw{y}',[(3.28,y+.024,1.205),(3.42,y+.024,1.182)],.008,both=True)
    B.both('lowerlug',ext([(3.29,1.035),(3.345,1.03),(3.385,1.005),(3.40,.965),(3.385,.925),(3.345,.90),(3.19,.895)],.60,.632,holes=[circ(3.345,.965,.022,n(12))] if B.L<2 else ()),keep=1)
    B.both('towpad',cbox((2.84,.86,.55),(.05,.07,.16),.01,rot('y',35)),keep=0)
    # headlight clusters
    for s,tag in((1,'L'),(-1,'R')):
        b=lambda nm,m,mat='paint',k=1,**kw: B.add(f'{nm}_{tag}',m if s>0 else m.mirror(),mat,keep=k,**kw)
        b('hl_base',cbox((3.20,.875,1.262),(.20,.24,.09),.012),k=2)
        b('hl_box',ext([(3.12,1.29),(3.31,1.27),(3.325,1.375),(3.12,1.385)],.775,.965),k=2)
        b('hl_main',pipe((3.26,.905,1.327),(3.345,.905,1.327),.043,.037,n(18),.022),'gunmetal',1)
        b('hl_glass',lathe([(0,0),(.037,0),(.033,.010),(.02,.016),(0,.018)],n(18),(3.322,.905,1.327),(1,0,0)),'lens',0)
        b('hl_bo',pipe((3.26,.815,1.327),(3.338,.815,1.327),.028,.022,n(14),.016),'gunmetal',1)
        b('hl_boglass',cyl((3.31,.815,1.327),(3.326,.815,1.327),.022,n(14)),'black',0)
        b('hl_guard',tube([(3.17,.765,1.27),(3.17,.765,1.415),(3.36,.765,1.405),(3.395,.765,1.27)],.009,n(7),round_=.03),k=0)
        b('hl_guard2',tube([(3.17,.975,1.27),(3.17,.975,1.415),(3.36,.975,1.405),(3.395,.975,1.27)],.009,n(7),round_=.03),k=0)
        b('hl_guard3',tube([(3.17,.765,1.413),(3.17,.975,1.413)],.009,n(7)),k=0)
        b('hl_wire',tube([(3.13,.87,1.33),(3.05,.89,1.31),(2.99,.93,1.285),(2.97,1.03,1.28)],.009,n(7),round_=.05),'rubber',0)
    B.bolts('hlb',[(3.14,.79,1.308),(3.14,.96,1.308)],(0,0,1),.009,.008,both=True)
    # glacis: weld line, lifting bosses, driver's hatch surround
    zc=lambda x:deckz(x)
    B.weld('gl_w1',[(2.98,-1.03,zc(2.98)),(2.98,1.03,zc(2.98))],.009)
    B.weld('gl_w2',[(1.55,-1.03,1.491),(1.55,1.03,1.491)],.007)
    B.weld('gl_side',[(3.40,1.03,1.187),(2.6,1.03,1.318),(1.56,1.03,1.49)],.010,both=True)
    B.weld('nose_w',[(3.418,-1.04,1.172),(3.418,1.04,1.172)],.009)
    B.both('glacis_boss',lathe([(0,0),(.052,0),(.048,.022),(.030,.034),(0,.034)],n(16),(2.30,.52,zc(2.3)),(.16,0,1)),keep=0)
    B.both('glacis_eye',ext([(2.07,1.39),(2.20,1.37),(2.19,1.44),(2.155,1.475),(2.11,1.47)],.88,.915),keep=0)
    # driver's station
    dh=[(1.30,-.47),(1.72,-.47),(1.95,-.36),(2.04,-.17),(2.04,.17),(1.95,.36),(1.72,.47),(1.30,.47)]
    dl=[(1.30,-.50),(1.76,-.50),(2.00,-.385),(2.10,-.185),(2.10,.185),(2.00,.385),(1.76,.50),(1.30,.50)]
    B.add('dr_ring',conv([(x,y,1.38) for x,y in dl]+[(x,y,1.475) for x,y in dl]+[((x-1.3)*.96+1.3,y*.96,1.492) for x,y in dl]),keep=2)
    B.add('dr_body',conv([(x,y,1.47) for x,y in dh]+[((x-1.3)*.90+1.3,y*.95,1.585) for x,y in dh]),keep=3)
    for k,(a,b) in enumerate([((1.95,-.36),(2.04,-.17)),((2.04,-.17),(2.04,.17)),((2.04,.17),(1.95,.36))]):
        a,b=np.array(a),np.array(b); m=(a+b)/2; w=np.linalg.norm(b-a); nn=unit([b[1]-a[1],a[0]-b[0],0]); nn=nn if nn[0]>0 else -nn
        R=np.stack([nn,np.cross((0,0,1),nn),(0,0,1)],1)
        m=m-nn[:2]*.022
        B.add(f'dr_peri{k}',cut(cbox((0,0,0),(.07,w*.97,.088),.008),box((.034,0,0),(.036,w*.76,.056))).tf(R,(m[0],m[1],1.535)) if B.L<2 else cbox((0,0,0),(.07,w*.97,.088),.008).tf(R,(m[0],m[1],1.535)),keep=1)
        B.add(f'dr_glass{k}',box((.018,0,0),(.008,w*.75,.055)).tf(R,(m[0],m[1],1.535)),'glass',keep=1)
    B.add('dr_pit',ext([(1.34,-.36),(1.66,-.36),(1.82,-.24),(1.82,.24),(1.66,.36),(1.34,.36)],1.57,1.5865,'xy'),'black',keep=1)
    B.node='hatch_driver'
    hh=[(1.31,-.40),(1.68,-.40),(1.84,-.28),(1.90,-.12),(1.90,.12),(1.84,.28),(1.68,.40),(1.31,.40)]
    B.add('dr_hatch',conv([(x,y,1.575) for x,y in hh]+[(x,y,1.592) for x,y in hh]+[((x-1.6)*.95+1.6,y*.95,1.602) for x,y in hh]),'nonskid',keep=2)
    B.node='hull'
    B.add('dr_pivot',lathe([(0,0),(.055,0),(.055,.05),(.045,.06),(0,.06)],n(14),(1.60,-.52,1.47)),keep=0)
    # sponson deck fittings: fillers, seams, tie downs, stowage lids
    B.both('filler',lathe([(0,0),(.10,0),(.10,.012),(.085,.024),(.02,.026),(0,.026)],n(20),(1.95,1.36,deckz(1.95)-.022),(.05,0,1)),keep=0)
    B.both('filler2',lathe([(0,0),(.10,0),(.10,.012),(.085,.024),(.02,.026),(0,.026)],n(20),(-3.55,1.36,1.743)),keep=0)
    for x in(1.49,.62,-.35,-1.42): B.bdet(f'sp_seam{x}',cbox((x,1.40,deckz(x)),(.010,.72,.008),.002),'black')
    B.bdet('sp_seam_l',cbox((.03,1.10,1.496),(2.9,.008,.006),.002),'black')
    B.bolts('spb',row((1.42,1.70,1.493),(-1.38,1.70,1.50),15)+row((1.42,1.14,1.493),(-1.38,1.14,1.50),15),(0,0,1),.009,.007,both=True)
    for i,x in enumerate((1.05,.14,-.9)):
        B.both(f'sp_handle{i}',tube([(x-.07,1.60,1.49),(x-.07,1.60,1.53),(x+.07,1.60,1.53),(x+.07,1.60,1.49)],.007,n(6),round_=.02),keep=0)
    # skirt-top hangers (the knobs visible above the skirts)
    for i,x in enumerate((2.15,1.24,.42,-.14,-.95,-1.62,-2.35,-2.98)):
        z=min(deckz(x),1.50)
        B.both(f'hanger{i}',join([cbox((x,1.775,z-.005),(.095,.055,.05),.010),cyl((x-.055,1.79,z+.012),(x+.055,1.79,z+.012),.016,n(8),b=.003)]),keep=0)
    # rear deck: louvred intake grilles, panels
    for k,(y0,y1) in enumerate([(-.98,-.36),(-.32,.32),(.36,.98)]):
        B.add(f'deck_grille{k}',cbox((-3.12,(y0+y1)/2,1.752),(.62,y1-y0,.022),.006),keep=0)
        B.det(f'deck_dark{k}',box((-3.12,(y0+y1)/2,1.7642),(.55,y1-y0-.07,.0015)),'black')
        if B.L<0: B.det(f'deck_bars{k}',join([cbox((-3.12-.27+.045*i,(y0+y1)/2,1.769),(.018,y1-y0-.065,.010),.003,rot('y',20)) for i in range(13)]+[cbox((-3.12,y,1.769),(.55,.014,.012),.003) for y in np.linspace(y0+.1,y1-.1,4)]))
        B.bolts(f'dgb{k}',row((-2.835,y0+.05,1.763),(-2.835,y1-.05,1.763),4)+row((-3.405,y0+.05,1.763),(-3.405,y1-.05,1.763),4),(0,0,1),.010,.009)
    for k,(x0,x1,y0,y1) in enumerate([(-4.20,-3.50,-.99,-.02),(-4.20,-3.50,.02,.99)]):
        B.add(f'deck_panel{k}',cbox(((x0+x1)/2,(y0+y1)/2,1.750),(x1-x0,y1-y0,.020),.005),'nonskid',keep=0)
        B.bolts(f'dpb{k}',row((x0+.05,y0+.05,1.760),(x0+.05,y1-.05,1.760),6)+row((x1-.05,y0+.05,1.760),(x1-.05,y1-.05,1.760),6),(0,0,1),.012,.011)
        for j,x in enumerate((x0+.15,x1-.15)):
            B.add(f'dp_h{k}{j}',tube([(x,(y0+y1)/2-.08,1.755),(x,(y0+y1)/2-.08,1.80),(x,(y0+y1)/2+.08,1.80),(x,(y0+y1)/2+.08,1.755)],.008,n(6),round_=.02),keep=0)
    B.bdet('deck_side',cbox((-3.5,1.40,1.7455),(1.35,.60,.008),.003),'nonskid')
    B.both('lift_r',ext([(-4.05,1.73),(-3.89,1.73),(-3.91,1.79),(-3.97,1.825),(-4.03,1.79)],1.08,1.12),keep=0)
    B.both('sp_patch',cbox((-3.02,1.768,1.60),(.135,.012,.135),.004),keep=0)
    B.bolts('sp_pb',[(-3.02+a,1.773,1.60+b) for a in(-.045,.045) for b in(-.045,.045)],(0,1,0),.014,.012,both=True)
    B.weld('sp_w2',[(-2.73,1.766,1.735),(-2.73,1.766,1.41)],.006,both=True)
    # rear plate: hood frame, three exhaust/cooler grilles
    B.add('rear_top',ext([(-4.24,1.745),(-4.33,1.735),(-4.35,1.62),(-4.36,1.50),(-4.24,1.47)],-1.05,1.05),keep=2)
    B.add('rear_step',ext([(-4.33,1.70),(-4.37,1.695),(-4.41,1.56),(-4.41,1.455),(-4.34,1.44)],-1.04,.24),keep=1)
    B.bolts('rtb',row((-4.345,1.0,1.69),(-4.345,.3,1.69),4),(-1,0,.1),.014,.012)
    for k,(y0,y1,d) in enumerate([(.29,1.035,.05),(-.475,.19,.105),(-1.035,-.515,.105)]):
        z0,z1=.945,1.445; x=-4.24-d
        B.add(f'gr_back{k}',box((-4.245,(y0+y1)/2,(z0+z1)/2),(.02,y1-y0,z1-z0)),'black',keep=2)
        fr=[box((x/2-2.12,(y0+y1)/2,z1-.012),(d+.02,y1-y0,.028)),box((x/2-2.12,(y0+y1)/2,z0+.012),(d+.02,y1-y0,.028)),box((x/2-2.12,y0+.012,(z0+z1)/2),(d+.02,.028,z1-z0)),box((x/2-2.12,y1-.012,(z0+z1)/2),(d+.02,.028,z1-z0))]
        B.add(f'gr_frame{k}',join(fr),'hotmetal' if k else 'paint',keep=1)
        ns=12 if B.L<1 else 6
        R=rot('y',28)
        B.add(f'gr_slats{k}',join([box((x+.012,(y0+y1)/2,z0+.045+(z1-z0-.09)*i/(ns-1)),(.050,y1-y0-.05,.011 if ns==12 else .03),R) for i in range(ns)]),'hotmetal' if k else 'paint',keep=1)
        B.add(f'gr_lo{k}',box((x+.02,(y0+y1)/2,(z0+z1)/2),(.02,y1-y0,z1-z0)),'black',keep=3) if B.L>1 else None
        nv=4 if B.L<1 else 2
        B.add(f'gr_ribs{k}',join([box((x-.012,y,(z0+z1)/2),(.012,.014,z1-z0-.03)) for y in np.linspace(y0+.1,y1-.1,nv)]),'hotmetal' if k else 'paint',keep=0)
        B.bolts(f'grb{k}',row((x-.004,y0+.014,z0+.06),(x-.004,y0+.014,z1-.06),4)+row((x-.004,y1-.014,z0+.06),(x-.004,y1-.014,z1-.06),4),(-1,0,0),.009,.008)
    B.add('gr_post',cbox((-4.30,.24,1.20),(.13,.075,.52),.012),keep=1)
    B.both('rear_cheek',cbox((-4.25,1.075,1.33),(.10,.07,.72),.015),keep=1)
    # tail light clusters
    for s,tag in((1,'L'),(-1,'R')):
        b=lambda nm,m,mat='paint',k=1,**kw: B.add(f'{nm}_{tag}',m if s>0 else m.mirror(),mat,keep=k,**kw)
        b('tl_box',cbox((-4.285,1.62,1.585),(.07,.28,.32),.012),k=2)
        b('tl_ring',pipe((-4.28,1.63,1.60),(-4.385,1.63,1.60),.118,.100,n(26),.085),k=2)
        b('tl_lamp',cyl((-4.28,1.63,1.60),(-4.318,1.63,1.60),.097,n(22),b=.006),'black',1)
        b('tl_r1',cyl((-4.31,1.63,1.642),(-4.332,1.63,1.642),.033,n(14),b=.004),'redlens',0)
        b('tl_r2',cyl((-4.31,1.63,1.56),(-4.332,1.63,1.56),.033,n(14),b=.004),'redlens',0)
        b('tl_g',cbox((-4.383,1.63,1.60),(.008,.012,.20),.002),k=0)
        b('tl_side',cbox((-4.285,1.33,1.60),(.06,.27,.285),.012),k=2)
        b('tl_hinge',cyl((-4.325,1.20,1.47),(-4.325,1.20,1.73),.013,n(8)),k=0)
        b('rear_low',cbox((-4.275,1.43,1.345),(.045,.66,.16),.008),k=2)
        b('rear_flap',ext([(-4.285,1.29),(-4.345,1.07),(-4.33,1.065),(-4.265,1.285)],1.12,1.80),'rubber',2)
        b('shackle_lug',ext([(-4.06,.70),(-4.17,.63),(-4.205,.575),(-4.18,.525),(-4.00,.50)],.80,.86),k=1)
        b('shackle',tube([(-4.17,.755,.565),(-4.19,.745,.50),(-4.205,.77,.415),(-4.21,.83,.385),(-4.205,.89,.415),(-4.19,.915,.50),(-4.17,.905,.565)],.016,n(8),round_=.02),'primer',1)
        b('shackle_pin',cyl((-4.17,.735,.565),(-4.17,.935,.565),.018,n(8),b=.004),'primer',0)
        b('final_drive',lathe([(0,0),(.30,0),(.30,.10),(.24,.16),(.0,.16)],n(24),(SPROCKET[0],1.0,SPROCKET[1]),(0,1,0)),k=1)
    B.bolts('tlb',[(-4.322,1.22,1.49),(-4.322,1.44,1.49),(-4.322,1.22,1.71),(-4.322,1.44,1.71)],(-1,0,0),.012,.010,both=True)
    B.bdet('tl_plate',cbox((-4.318,1.33,1.60),(.006,.16,.13),.002))
    # towing pintle
    B.add('pintle_base',cbox((-4.17,0,.80),(.10,.17,.17),.012,rot('y',-38)),keep=1)
    B.add('pintle',join([cyl((-4.18,0,.79),(-4.30,0,.765),.034,n(10),b=.005),tube([(-4.28,0,.77),(-4.37,0,.80),(-4.40,0,.75),(-4.36,0,.70),(-4.30,0,.72)],.021,n(8),round_=.03)]),'primer',keep=0)
    B.bolts('pinb',[(-4.20+b*.62,a,.795+b*.8) for a in(-.06,.06) for b in(-.06,.06)],(-.78,0,-.62),.013,.012)
    B.weld('rear_w',[(-4.245,-1.0,.935),(-4.245,1.0,.935)],.010)
    B.bdet('rear_plug',cyl((-3.98,.45,.68),(-4.06,.45,.61),.09,28,b=.006))
    # skirts
    S=[('sk1',[(3.395,1.222),(3.30,1.288),(3.12,1.360),(2.90,1.404),(2.55,1.418),(1.352,1.410),(1.352,.725),(2.53,.725),(3.33,1.19)],.062),
       ('sk2',[(1.340,1.402),(.376,1.402),(.376,.725),(1.340,.725)],.062),
       ('sk3',[(.366,1.402),(-.192,1.402),(-.192,.725),(.366,.725)],.062),
       ('sk4',[(-.202,1.402),(-.912,1.402),(-.912,.725),(-.202,.725)],.030),
       ('sk5',[(-.922,1.402),(-1.650,1.402),(-1.650,.725),(-.922,.725)],.030),
       ('sk6',[(-1.660,1.402),(-3.080,1.402),(-3.080,.725),(-1.660,.725)],.030),
       ('sk7',[(-3.090,1.402),(-4.30,1.402),(-4.30,1.175),(-3.64,1.175),(-3.46,1.150),(-3.36,1.07),(-3.305,.93),(-3.255,.80),(-3.19,.735),(-3.090,.725)],.030)]
    for nm,poly,th in S:
        holes=()
        if nm=='sk1' and B.L<2: holes=[[(2.29,.81),(2.43,.81),(2.43,.95),(2.29,.95)]]
        m=ext(poly,1.829-th,1.829,holes=holes)
        B.both(nm,m,keep=3,uvs=1.08)
    B.both('sk_pocket',box((2.36,1.784,.88),(.16,.012,.16)),'black',keep=1)
    B.both('sk_hook',tube([(2.33,1.80,.90),(2.33,1.826,.86),(2.39,1.826,.86),(2.39,1.80,.90)],.012,n(7),round_=.02),keep=0)
    for i,(x,t) in enumerate(((1.346,1),(.371,0),(-.197,1),(-.917,0),(-1.655,1),(-3.085,0))):
        for j,z in enumerate((.86,1.27) if t else (.86,)):
            B.both(f'hinge{i}{j}',join([cyl((x,1.836,z-.075),(x,1.836,z+.075),.014,n(8),b=.002),cbox((x,1.832,z),(.085,.010,.12),.003)]),keep=0)
            B.bolts(f'hb{i}{j}',[(x+a,1.836,z+b) for a in(-.03,.03) for b in(-.04,.04)],(0,1,0),.008,.006,both=True)
    for i,x in enumerate((2.3,1.1,.1,-.5,-1.2,-2.0,-2.8)):
        B.bdet(f'sk_lift{i}',cbox((x,1.830,1.345),(.105,.006,.035),.003)); B.bdet(f'sk_liftd{i}',cbox((x,1.8325,1.345),(.08,.004,.016),.002),'black')
    B.bolts('skt',[(x,1.829,1.382) for x in np.arange(-4.1,2.5,.30)],(0,1,0),.011,.009,both=True)
    B.bolts('sk7b',row((-3.13,1.829,.80),(-3.13,1.829,1.30),6),(0,1,0),.010,.008,both=True)
    # suspension behind the wheels
    for i,x in enumerate(WHEEL_X):
        B.both(f'arm{i}',conv([(x+a*.055,y,WHEEL_Z+b*.055) for a in(-1,1) for b in(-1,1) for y in(1.06,1.14)]+[(x+.36+a*.075,y,.60+b*.075) for a in(-1,1) for b in(-1,1) for y in(1.06,1.12)]),keep=1)
        B.both(f'armhub{i}',cyl((x+.36,1.03,.60),(x+.36,1.16,.60),.095,n(16),b=.01),keep=0)
        if i in(0,1,6): B.both(f'shock{i}',cyl((x+.10,1.10,.50),(x+.02,1.10,1.10),.045,n(10)),keep=0)
    B.both('idler_arm',conv([(2.45+a*.09,y,.80+b*.09) for a in(-1,1) for b in(-1,1) for y in(1.04,1.13)]+[(2.82+a*.06,y,IDLER_Z+b*.06) for a in(-1,1) for b in(-1,1) for y in(1.04,1.13)]),keep=1)
    B.det('belly_seam',cbox((-.5,0,.4315),(6.0,.9,.004),.002))

# ------------------------------------------------------------------ TURRET
R_T1,R_T2,R_B1,R_B2=(1.655,-.40,2.235),(1.148,-1.345,2.235),(1.866,-.75,1.655),(1.352,-1.62,1.655)
L_T1,L_T2,L_B1,L_B2=(1.655,.27,2.235),(.951,1.235,2.235),(1.796,.73,1.655),(1.056,1.585,1.655)
def _flat(T1,T2,B2,p):
    k=np.cross(np.subtract(T2,T1),np.subtract(B2,T1)); return (p[0]-(np.subtract(p,T1)@k)/k[0],p[1],p[2])
R_B1=_flat(R_T1,R_T2,R_B2,R_B1); R_B0=_flat(R_T1,R_T2,R_B2,(1.895,-.40,1.90)); L_B1=_flat(L_T1,L_T2,L_B2,L_B1); L_B0=_flat(L_T1,L_T2,L_B2,(1.905,.27,1.90))
def turret(B,n):
    B.node='turret'
    a=[R_T1,R_T2,R_B1,R_B2,L_T1,L_T2,L_B1,L_B2]
    a+=[R_B0,L_B0]
    a+=[(-.35,-1.655,1.70),(-.35,1.655,1.70),(-2.72,-1.47,1.83),(-2.72,1.47,1.83)]
    a+=[(.43,-1.34,2.285),(.43,1.28,2.285),(-.15,-1.33,2.345),(-.15,1.33,2.345),(-2.72,-1.24,2.375),(-2.72,1.24,2.375),(-.35,-1.2,2.375),(-.35,1.2,2.375),(.30,-.9,2.345),(.30,.9,2.345)]
    a+=[(1.14*math.cos(t),1.14*math.sin(t),1.565) for t in np.arange(0,2*math.pi,math.pi/(8 if B.L<2 else 4))]
    a+=[(-1.7,-1.0,1.60),(-1.7,1.0,1.60),(-2.72,-1.1,1.80),(-2.72,1.1,1.80)]
    body=conv(a)
    body=cut(body,box((1.65,-.065,1.90),(.90,.67,.80)))
    B.add('t_body',body,'nonskid',keep=3,ang=12)
    B.add('t_ring',cyl((0,0,1.47),(0,0,1.57),1.09,n(48),b=0),keep=2)
    B.add('t_notch',box((1.195,-.065,1.94),(.02,.66,.62)),'black',keep=1)
    # applique front plates
    for tag,T1,T2,B1,B2,B0 in(('R',R_T1,R_T2,R_B1,R_B2,R_B0),('L',L_T1,L_T2,L_B1,L_B2,L_B0)):
        P=[np.array(q,float) for q in(T1,B0,B1,B2,T2)]
        if tag=='L': P=P
        else: P=P[::-1]
        c=sum(P)/5; nn=np.cross(P[1]-P[0],P[2]-P[0]); nn=unit(nn)
        if nn[0]<0: P=P[::-1]; nn=-nn
        # flatten to the plane through T1,T2,B2
        k=unit(np.cross(np.subtract(T2,T1),np.subtract(B2,T1))); k=k if k[0]>0 else -k
        P=[p-k*((p-np.array(T1))@k) for p in P]
        Q=[c2+(p-c2)*.965 for c2 in[sum(P)/5] for p in P]
        m=plate([q-k*.02 for q in Q],.052)
        B.add('cheek_'+tag,m,keep=2,uvs=1.15)
        for i in range(5): B.weld(f'cheekw{tag}{i}',[Q[i]+k*.004+unit(P[i]-c)*.006,Q[(i+1)%5]+k*.004+unit(P[(i+1)%5]-c)*.006],.009)
    # roof weld lines and bolts
    zr=lambda x:float(np.interp(-x,[-1.655,-.30,.35,2.72],[2.235,2.345,2.375,2.375]))
    for i,pa in enumerate([[(.60,-.42),(.60,-1.30)],[(.60,-.42),(-.15,-.42)],[(-.15,-.42),(-.15,.30)],[(1.20,.30),(.55,.34),(.28,.62),(-.25,1.05),(-.33,1.3)],[(-.35,-1.25),(-.75,-1.25)],[(-1.28,-1.15),(-1.28,1.15)],[(-2.70,-1.2),(-2.70,1.2)]]):
        B.weld(f'rw{i}',[(x,y,zr(x)+.001) for x,y in pa],.008)
    B.weld('tsw',[(.93,1.264,2.22),(1.02,1.54,1.68)],.008); B.weld('tswr',[(1.06,-1.36,2.22),(1.22,-1.625,1.68)],.008)
    B.weld('tlow',[(1.05,1.588,1.655),(-.35,1.657,1.70),(-2.7,1.475,1.83)],.008); B.weld('tlowr',[(1.34,-1.622,1.655),(-.35,-1.657,1.70),(-2.7,-1.475,1.83)],.008)
    # lifting eyes
    for i,(x,y) in enumerate(((.70,1.20),(.80,-1.24),(-2.60,1.14),(-2.60,-1.14))):
        z=zr(x)-.02; B.add(f't_eye{i}',tube([(x-.06,y,z),(x-.05,y,z+.085),(x+.05,y,z+.085),(x+.06,y,z)],.016,n(8),round_=.03),keep=0)
    # sponson stowage boxes along the turret sides + tube racks
    for s,tag in((1,'L'),(-1,'R')):
        sg=lambda m:m if s>0 else m.mirror()
        b=lambda nm,m,mat='paint',k=1,**kw: B.add(f'{nm}_{tag}',sg(m),mat,keep=k,**kw)
        bx=conv([(-.38,1.20,2.395),(-.38,1.585,2.395),(-.38,1.60,1.86),(-.38,1.20,1.80),(-2.34,1.20,2.395),(-2.34,1.525,2.395),(-2.34,1.535,1.935),(-2.34,1.20,1.88)])
        b('sbox',bx,'nonskid',3,uvs=1.05)
        b('sbox_lid',conv([(-.36,1.23,2.39),(-.36,1.60,2.39),(-2.35,1.23,2.39),(-2.35,1.54,2.39),(-.36,1.23,2.408),(-.36,1.60,2.408),(-2.35,1.23,2.408),(-2.35,1.54,2.408)]),'nonskid',1)
        if B.L<0:
            m=cbox((-1.03,0,0),(.01,0.006,.5),.002)
            for i,x in enumerate((-.88,-1.38,-1.88)): b(f'sboxseam{i}',cbox((x,1.60-.0325*(-.38-x)-.0015,2.13),(.007,.006,.50),.002),'black',-1)
            b('sboxb',join([cyl((x,1.55-.03*(-.38-x),2.405),(x,1.55-.03*(-.38-x),2.416),.009,6) for x in np.arange(-2.28,-.4,.11)]),'paint',-1)
            b('sboxl',join([cbox((x,1.603-.0325*(-.38-x),2.345),(.05,.012,.07),.004) for x in(-.63,-1.13,-1.63,-2.1)]),'paint',-1)
        yo=lambda x:1.672-.0345*(-.18-x)
        zt=lambda x:2.315; zm=lambda x:np.interp(-x,[.1,2.55],[2.06,2.15]); zb=lambda x:np.interp(-x,[.1,2.55],[1.815,2.02])
        r=.0125
        b('rk_t',tube([(-.24,1.56,2.315),(-.24,yo(-.18),2.315),(-2.45,yo(-2.45),2.315),(-2.68,1.36,2.315)],r,n(7),round_=.05),k=1)
        b('rk_m',tube([(-.16,1.62,zm(-.2)),(-.16,yo(-.18),zm(-.2)),(-2.45,yo(-2.45),zm(-2.45)),(-2.68,1.42,zm(-2.6))],r,n(7),round_=.04),k=1)
        b('rk_b',tube([(-.16,1.63,zb(-.2)),(-.16,yo(-.18),zb(-.2)),(-2.45,yo(-2.45),zb(-2.45)),(-2.68,1.45,zb(-2.6))],r,n(7),round_=.04),k=1)
        for i,x in enumerate((-.24,-1.12,-1.71,-2.32)):
            b(f'rk_p{i}',cbox((x,yo(x)+.011,(2.33+zb(x))/2-.01),(.030,.010,2.35-zb(x)),.003),k=1)
            b(f'rk_s{i}',tube([(x,yo(x),zb(x)),(x,1.56,zb(x)+.02)],.010,n(6)),k=0)
        # smoke grenade launcher, six tubes, two rows of three
        c=np.array((.18,1.50,2.10)); d=unit((.80,.50,.36)); u=unit(np.cross(d,(0,0,1))); w=np.cross(u,d)
        b('sgl_br',conv([(.02,1.38,2.20),(.10,1.38,2.20),(.02,1.45,1.92),(.10,1.47,1.92),tuple(c-d*.06+u*.07),tuple(c-d*.06-u*.07),tuple(c-d*.06+w*.09),tuple(c-d*.06-w*.07)]),k=1)
        b('sgl_plate',cbox((0,0,0),(.27,.20,.022),.006).tf(np.stack([u,w,d],1),c-d*.05),k=1)
        for i in range(6):
            o=c+u*(.088*((i%3)-1)+(.022 if i>2 else -.022))+w*(.045 if i>2 else -.045)
            b(f'sgl{i}',pipe(o-d*.05,o+d*.155,.041,.034,n(14),.13),'green',k=1)
            if B.L<1: b(f'sglc{i}',cyl(o,o+d*.125,.033,n(12),b=.004),'rubber',k=0)
        # tow cable along the lower turret side
        pts=[(.86,1.60,1.735),(.60,1.662,1.715),(.1,1.692,1.700),(-.6,1.690,1.728),(-1.3,1.645,1.775),(-1.9,1.600,1.825),(-2.38,1.560,1.875)]
        from_=[np.array(p) for p in pts]
        fine=[]
        for i in range(len(from_)-1):
            p0,p1,p2,p3=from_[max(i-1,0)],from_[i],from_[i+1],from_[min(i+2,len(from_)-1)]
            for t in np.arange(0,1,.34 if B.L<1 else 1): fine.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
        fine.append(from_[-1])
        b('cable',tube(fine,.0155,n(8)),'steel',k=1,uvs=1.2)
        if B.L<0:
            # wound strands for the bake
            dense=[]
            for a_,b_ in zip(fine[:-1],fine[1:]): dense+=[a_+(b_-a_)*t for t in np.linspace(0,1,12,endpoint=False)]
            st=[]
            for q in range(6):
                ph=q*math.pi/3; path=[]; s_=0
                for i,p in enumerate(dense):
                    if i: s_+=np.linalg.norm(p-dense[i-1])
                    an=ph+s_*2*math.pi/.16; path.append(p+np.array([0,math.cos(an),math.sin(an)])*.0115)
                st.append(tube(path,.0068,6))
            b('cable_st',join(st),'steel',k=-1)
        for nm,p,q in(('a',pts[0],pts[1]),('z',pts[-1],pts[-2])):
            p,q=np.array(p),np.array(q); dd=unit(p-q)
            b('ceye'+nm,join([cyl(p-dd*.16,p,.024,n(10),.028,b=.004),tube([p-dd*.02+np.array([0,0,.028]),p+dd*.05+np.array([0,0,.052]),p+dd*.13+np.array([0,0,.03]),p+dd*.13-np.array([0,0,.03]),p+dd*.05-np.array([0,0,.052]),p-dd*.02-np.array([0,0,.028])],.015,n(7),round_=.03)]),'primer',k=0)
        for i,t in enumerate((.35,-.95,-2.05)):
            zz=np.interp(-t,[-.6,.1,.6,1.3,1.9,2.38],[1.715,1.70,1.728,1.775,1.825,1.875]); yy=np.interp(-t,[-.6,-.1,.6,1.3,1.9,2.38],[1.662,1.692,1.69,1.645,1.60,1.56])
            b(f'cclip{i}',cbox((t,yy-.012,zz),(.045,.065,.055),.008),k=0)
    # left side stowage bin (loader's side, front)
    B.add('side_bin',conv([(.66,1.36,2.05),(.16,1.36,2.05),(.66,1.49,1.765),(.16,1.49,1.765),(.66,1.50,2.07),(.16,1.50,2.07),(.66,1.625,1.80),(.16,1.625,1.80)]),keep=2)
    if B.L<0:
        nb=unit((0,.27,.125)); 
        B.det('bin_lid',plate([(.63,1.515,2.045),(.19,1.515,2.045),(.19,1.612,1.835),(.63,1.612,1.835)],.006)); 
        B.bolts('binb',[(.60,1.52,2.04),(.22,1.52,2.04),(.60,1.61,1.845),(.22,1.61,1.845)],nb,.012,.010)
    # bustle rear: blast panel edge, racks, cooling unit, mast
    B.add('bustle_back',cbox((-2.735,0,2.09),(.035,2.55,.50),.008),keep=1)
    B.bolts('bbb',row((-2.753,-1.2,2.30),(-2.753,1.2,2.30),12)+row((-2.753,-1.2,1.88),(-2.753,1.2,1.88),12),(-1,0,0),.013,.011)
    x0,x1,y0=-2.78,-3.72,1.06
    zf=1.955
    B.add('rack_rim',join([box(((x0+x1)/2,y0,zf+.035),(x0-x1,.012,.085)),box(((x0+x1)/2,-y0,zf+.035),(x0-x1,.012,.085)),box((x1,0,zf+.035),(.012,2*y0+.012,.085))]),keep=2)
    B.add('rack_floor',box(((x0+x1)/2,0,zf),(x0-x1,2*y0,.012)),'black',keep=2)
    if B.L<0:
        B.det('rack_mesh',join([cbox((x,0,zf+.006),(.010,2*y0,.010),.002) for x in np.arange(x1+.03,x0,.045)]+[cbox(((x0+x1)/2,y,zf+.007),(x0-x1,.010,.010),.002) for y in np.arange(-y0+.03,y0,.045)]))
        B.det('rack_mesh2',join([cbox((x,0,zf-.006),(.010,2*y0,.010),.002) for x in np.arange(x1+.03,x0,.045)]+[cbox(((x0+x1)/2,y,zf-.007),(x0-x1,.010,.010),.002) for y in np.arange(-y0+.03,y0,.045)]))
        B.det('rack_holes',join([cyl((x1-.004,y,zf+.04),(x1-.0075,y,zf+.04),.016,16) for y in np.arange(-.98,1.0,.10)]),'black')
    for i,z in enumerate((2.085,2.20,2.315)):
        B.add(f'rack_r{i}',tube([(x0+.02,y0,z),(x1,y0,z),(x1,-y0,z),(x0+.02,-y0,z)],.0125,n(7),round_=.06),keep=1)
    for i,(x,y) in enumerate([(x1,y) for y in(-.95,-.5,0,.5,.95)]+[(-3.25,y0),(-3.25,-y0)]):
        B.add(f'rack_p{i}',cbox((x-(.012 if x==x1 else 0),y+(.012*np.sign(y) if x!=x1 else 0),2.14),(.012 if x==x1 else .030,.030 if x==x1 else .012,.38),.003),keep=1)
    B.both('rack_brace',tube([(-2.72,.9,1.84),(-3.55,.9,1.945)],.018,n(7)),keep=1)
    # thermal management unit
    B.add('tmu',cbox((-2.99,.72,2.27),(.42,.49,.66),.018),keep=2)
    B.add('tmu_cap',cbox((-2.99,.72,2.612),(.45,.52,.022),.006),keep=1)
    B.add('tmu_fan',pipe((-2.99,.72,2.615),(-2.99,.72,2.655),.17,.155,n(24),.03),keep=0)
    B.add('tmu_fanin',cyl((-2.99,.72,2.62),(-2.99,.72,2.632),.155,n(20)),'black',keep=0)
    if B.L<0:
        B.det('tmu_gr',join([tube([(-2.99-.15,.72+t,2.650),(-2.99+.15,.72+t,2.650)],.003,6) for t in np.linspace(-.12,.12,9)]))
        B.det('tmu_lv',join([cbox((-3.203,.72,2.06+.035*i),(.010,.36,.018),.003,rot('y',-25)) for i in range(11)])); B.det('tmu_lvd',box((-3.2005,.72,2.235),(.002,.38,.42)),'black')
        B.bolts('tmb',[(-3.201,.72+a,2.27+b) for a in(-.22,.22) for b in(-.29,0,.29)],(-1,0,0),.010,.009)
    # crosswind sensor
    B.add('wind_br',cbox((-2.79,0,2.36),(.06,.12,.14),.01),keep=1)
    B.add('wind_mast',lathe([(0,0),(.052,0),(.052,.05),(.040,.06),(.040,.30),(.046,.31),(.046,.34),(.040,.35),(.040,.50),(.058,.515),(.058,.575),(.045,.59),(0,.59)],n(16),(-2.80,0,2.42)),keep=1)
    # antennas
    for i,y in enumerate((1.08,-1.155)):
        B.add(f'ant_base{i}',lathe([(0,0),(.070,0),(.070,.03),(.045,.045),(.045,.11),(.060,.12),(.060,.15),(.036,.17),(.030,.30),(.018,.33),(.016,.42),(0,.42)],n(14),(-2.56,y,2.365)),'paint',keep=1)
        B.add(f'ant_whip{i}',cyl((-2.56,y,2.77),(-2.58,y,4.55),.0065,n(6,5),.003),'black',keep=1,uvs=.5)
    # blow-off panels
    for k,(ya,yb) in enumerate(((-.86,-.005),(.005,.82))):
        B.add(f'blow{k}',cbox((-1.965,(ya+yb)/2,2.385),(1.13,yb-ya-.02,.034),.008),'nonskid',keep=2)
        for i,(x,y) in enumerate(((-1.62,.5),(-2.10,.22),(-2.10,.78))):
            B.add(f'blowc{k}{i}',lathe([(0,0),(.090,0),(.090,.006),(.080,.011),(0,.011)],n(20),(x,ya+(yb-ya)*y,2.400)),keep=0)
        B.bolts(f'blowb{k}',row((-1.43,ya+.06,2.402),(-1.43,yb-.06,2.402),4)+row((-2.50,ya+.06,2.402),(-2.50,yb-.06,2.402),4),(0,0,1),.017,.016)
        B.both(f'blowh{k}',tube([(-2.05,.05,2.40),(-2.05,.05,2.435),(-1.92,.05,2.435),(-1.92,.05,2.40)],.008,n(6),round_=.02).tf(None,(0,.02+.72*k,0)),keep=0)

# ------------------------------------------------------------------ GUN
def gun(B,n):
    B.node='gun'; z=1.89
    pr=[(1.24,1.64),(1.24,2.205),(1.64,2.205),(1.845,2.115),(1.925,1.99),(1.925,1.80),(1.84,1.665)]
    m=ext(pr,-.385,.255)
    B.add('mantlet',m,keep=3)
    B.add('mant_cover',cbox((1.43,-.065,2.222),(.46,.66,.030),.008),'nonskid',keep=1)
    B.bolts('mcb',row((1.24,-.34,2.236),(1.24,.21,2.236),6)+row((1.62,-.34,2.236),(1.62,.21,2.236),6),(0,0,1),.013,.011)
    B.both('mc_hinge',cyl((1.66,.10,2.205),(1.66,.20,2.205),.016,n(8)),keep=0)
    B.bolts('mfb',[(1.89,-.34,2.05),(1.89,.21,2.05),(1.926,-.345,1.86),(1.926,.215,1.86)],(1,0,.2),.016,.014)
    B.add('rotor',lathe([(0,0),(.205,0),(.205,.05),(.185,.085),(.150,.10),(0,.10)],n(32),(1.90,0,z),(1,0,0)),keep=2)
    if B.L<0: B.bolts('rotb',[(1.965,.175*math.cos(a),z+.175*math.sin(a)) for a in np.arange(12)*math.pi/6],(1,0,0),.012,.016)
    # coax and auxiliary sight
    B.add('coax',pipe((1.86,-.305,2.00),(2.26,-.305,2.00),.036,.024,n(14),.10),'gunmetal',keep=1)
    B.add('coax_b',lathe([(0,0),(.056,0),(.056,.05),(.044,.065),(0,.065)],n(16),(1.90,-.305,2.00),(1,0,0)),keep=0)
    B.add('gas',pipe((1.88,-.305,1.865),(1.955,-.305,1.865),.040,.030,n(14),.03),keep=0)
    B.add('gas_g',cyl((1.90,-.305,1.865),(1.93,-.305,1.865),.029,n(12)),'glass',keep=0)
    # barrel: x stations from the drawing, muzzle moved to 5.42 m to match the published 1.91 m overhang
    N=n(32,8)
    def L(nm,pr,mat='paint',keep=2,c=z,**k): B.add(nm,lathe([(r,x-1.9) for x,r in pr],N,(1.9,0,c),(1,0,0)),mat,keep=keep,**k)
    L('sleeve_r',[(1.96,0),(1.96,.128),(2.02,.128),(2.03,.116),(2.28,.116),(2.285,.124),(2.315,.124),(2.32,.117),(2.33,.124),(2.36,.124),(2.365,.117),(2.375,.124),(2.405,.124),(2.41,.116),(2.72,.114),(2.72,0)],keep=1)
    if B.L>1: B.add('sleeve_r',cyl((1.96,0,z),(2.84,0,z),.117,N),keep=3)
    L('evac_c1',[(2.69,0),(2.69,.135),(2.70,.140),(2.80,.140),(2.81,.135),(2.81,0)],keep=1)
    L('evac',[(2.79,0),(2.79,.128),(2.84,.150),(2.90,.163),(3.22,.163),(3.33,.145),(3.44,.122),(3.44,0)],keep=3,c=z+.022)
    L('evac_c2',[(3.42,0),(3.42,.120),(3.43,.126),(3.56,.126),(3.57,.121),(3.57,0)],keep=1)
    L('sleeve_f',[(3.55,0),(3.55,.108),(5.02,.104),(5.02,0)] if B.L<2 else [(3.38,0),(3.38,.108),(5.09,.104),(5.09,0)],keep=3)
    L('muz_c',[(5.00,0),(5.00,.116),(5.01,.121),(5.10,.121),(5.115,.114),(5.115,0)],keep=1)
    bore=.060
    B.add('muzzle',lathe([(0,0),(.095,0),(.095,.335),(.089,.345),(bore,.345),(bore,.345-(.55 if B.L<1 else .25)+.25),(0,.345-(.55 if B.L<1 else .25)+.25)],N,(MUZZLE_X-.345,0,z),(1,0,0)),keep=2)
    if B.L>2: B.add('muzzle',cyl((5.0,0,z),(MUZZLE_X,0,z),.095,N),keep=3)
    B.add('bore',cyl((MUZZLE_X-.046,0,z),(MUZZLE_X-.044,0,z),.0598,n(20)),'black',keep=1)
    B.add('mrs_base',cbox((5.245,0,z+.103),(.17,.075,.035),.006),keep=1)
    B.add('mrs',cbox((5.25,0,z+.142),(.12,.060,.055),.010),'black',keep=1)
    B.add('mrs_arm',cbox((5.16,0,z+.125),(.06,.035,.03),.005),keep=0)
    for i,x in enumerate((2.745,3.495,5.055)):
        B.bolts(f'bc{i}',[(x,(.139,.126,.121)[i]*math.cos(a),z+(.139,.126,.121)[i]*math.sin(a)) for a in(math.pi/2,-math.pi/2)],(0,0,1),.010,.010)
        B.det(f'bcs{i}',join([cbox((x,(.139,.126,.121)[i]*sy,z),(.085,.012,.05),.003) for sy in(-1,1)]))
    if B.L<0: B.det('sl_seam',cbox((4.3,-.1055,z),(1.40,.006,.018),.002)); B.bolts('slb',row((3.62,-.108,z+.014),(4.96,-.105,z+.014),12),(0,-1,0),.006,.006)

# ------------------------------------------------------------------ ROOF
def peri(B,nm,c,yaw,w,h,n,k=1):
    R=rot('z',yaw)
    B.add(nm,cut(cbox((0,0,0),(.075,w,h),.008),box((.034,0,0),(.05,w*.80,h*.62))).tf(R,c) if B.L<2 else box((0,0,0),(.075,w,h),R=None).tf(R,c),keep=k)
    B.add(nm+'g',box((.012,0,0),(.006,w*.79,h*.60)).tf(R@rot('y',-8),c),'glass',keep=k)
def roof(B,n):
    B.node='turret'
    # gunner's primary sight
    x0,x1,ya,yb=.06,.50,-1.13,-.49
    B.add('gps',cut(conv([(x1,ya,2.26),(x1,yb,2.26),(x0,ya,2.30),(x0,yb,2.30),(x1,ya+.02,2.515),(x1,yb-.02,2.515),(x0,ya+.02,2.545),(x0,yb-.02,2.545)]),
        box((x1,(ya+yb)/2-.11,2.415),(.16,.30,.155)),box((x1,(ya+yb)/2+.18,2.415),(.16,.17,.155))) if B.L<2 else conv([(x1,ya,2.26),(x1,yb,2.26),(x0,ya,2.30),(x0,yb,2.30),(x1,ya+.02,2.515),(x1,yb-.02,2.515),(x0,ya+.02,2.545),(x0,yb-.02,2.545)]),keep=3)
    B.add('gps_g1',box((.445,(ya+yb)/2-.11,2.415),(.008,.295,.15),rot('y',-10)),'glass',keep=1)
    B.add('gps_g2',box((.445,(ya+yb)/2+.18,2.415),(.008,.165,.15),rot('y',-10)),'glass',keep=1)
    B.add('gps_lid',conv([(x1+.05,ya,2.522),(x1+.05,yb,2.522),(x0-.02,ya,2.553),(x0-.02,yb,2.553),(x1+.05,ya+.01,2.537),(x1+.05,yb-.01,2.537),(x0-.02,ya+.01,2.568),(x0-.02,yb-.01,2.568)]),keep=1)
    for i,(y,w) in enumerate(((ya+.03,1),(yb-.03,-1))):
        B.add(f'gps_door{i}',cbox((x1+.075,y-.02*w,2.415),(.17,.016,.19),.004,rot('z',14*w)),keep=0)
    B.add('gps_skirt',cbox(((x0+x1)/2,(ya+yb)/2,2.305),(x1-x0+.09,yb-ya+.08,.05),.01,rot('y',5)),keep=0)
    B.bolts('gpb',[(x,y,2.560-.055*(x-x0)) for x in(.09,.28,.46) for y in(ya+.05,yb-.05)],(.06,0,1),.011,.010)
    # CITV: fixed pedestal; the head is its own part
    c=(.175,.68)
    B.add('citv_ring',lathe([(0,0),(.275,0),(.275,.045),(.262,.06),(0,.06)],n(36),(c[0],c[1],2.325)),keep=2)
    B.bolts('citvb',[(c[0]+.262*math.cos(a),c[1]+.262*math.sin(a),2.385) for a in np.arange(16)*math.pi/8],(0,0,1),.010,.009)
    B.node='citv'
    B.add('citv_base',lathe([(0,0),(.235,0),(.240,.02),(.240,.08),(.205,.15),(.165,.165),(.155,.175),(0,.175)],n(36),(c[0],c[1],2.385)),keep=3)
    hd=lathe([(0,0),(.155,0),(.158,.01),(.158,.265),(.145,.285),(0,.285)],n(32),(c[0],c[1],2.555))
    B.add('citv_head',cut(hd,box((c[0]+.14,c[1],2.70),(.20,.185,.175))) if B.L<2 else hd,keep=3)
    B.add('citv_g',box((c[0]+.075,c[1],2.70),(.008,.182,.172),rot('y',-6)),'glass',keep=1)
    if B.L>1: B.add('citv_gl',box((c[0]+.15,c[1],2.70),(.03,.185,.175)),'glass',keep=2)
    B.add('citv_hood',cbox((c[0]+.10,c[1],2.80),(.17,.23,.014),.004),keep=0)
    B.both('citv_rib',cbox((c[0]+.02,0,2.69),(.10,.02,.22),.005).tf(None,(0,c[1]+.162,0)),keep=0) if False else None
    for i,s in enumerate((-1,1)): B.add(f'citv_cheek{i}',cbox((c[0]+.085,c[1]+s*.108,2.70),(.17,.020,.20),.004),keep=0)
    B.node='turret'
    # commander's station
    c=np.array((-.76,-.48))
    B.add('cws_base',lathe([(0,0),(.565,0),(.565,.05),(.545,.075),(0,.075)],n(48),(c[0],c[1],2.35)),keep=2)
    B.bolts('cwsb',[(c[0]+.535*math.cos(a),c[1]+.535*math.sin(a),2.424) for a in np.arange(28)*2*math.pi/28],(0,0,1),.011,.010)
    o=[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),h) for r,h in((.475,2.42),(.445,2.585),(.415,2.60)) for a in np.arange(8)*math.pi/4+math.pi/8]
    B.add('cws_body',conv(o),keep=3,ang=20)
    for i in range(8):
        a=i*45; r=.418; peri(B,f'cws_p{i}',(c[0]+r*math.cos(math.radians(a)),c[1]+r*math.sin(math.radians(a)),2.505),a,.305,.125,n)
    B.add('cws_rim',lathe([(.36,0),(.395,0),(.395,.022),(.36,.022)],n(32),(c[0],c[1],2.598),closed=True),keep=0)
    B.add('cws_pit',cyl((c[0],c[1],2.597),(c[0],c[1],2.6015),.345,n(28)),'black',keep=1)
    B.node='hatch_commander'
    B.add('hatch_c',lathe([(0,0),(.350,0),(.365,.015),(.360,.035),(.30,.052),(.10,.060),(0,.060)],n(32),(c[0],c[1],2.605)),'nonskid',keep=2)
    B.add('hatch_ch',join([cbox((-1.13,-.48+y,2.625),(.12,.06,.05),.01) for y in(-.14,.14)]+[cyl((-1.145,-.66,2.615),(-1.145,-.30,2.615),.020,n(10))]),keep=1)
    B.add('hatch_cg',tube([(-.70,-.56,2.655),(-.70,-.56,2.70),(-.70,-.40,2.70),(-.70,-.40,2.655)],.009,n(7),round_=.02),keep=0)
    B.node='turret'
    # loader's hatch
    c=np.array((-.77,.47))
    B.add('ld_ring',lathe([(0,0),(.445,0),(.445,.035),(.425,.055),(0,.055)],n(44),(c[0],c[1],2.35)),keep=2)
    if B.L<2: B.add('ld_skate',lathe([(.405,0),(.435,0),(.435,.028),(.405,.028)],n(40),(c[0],c[1],2.404),closed=True),'gunmetal',keep=1)
    B.add('ld_pit',cyl((c[0],c[1],2.395),(c[0],c[1],2.4065),.365,n(28)),'black',keep=1)
    B.node='hatch_loader'
    B.add('hatch_l',lathe([(0,0),(.370,0),(.385,.015),(.380,.032),(.32,.048),(.12,.056),(0,.056)],n(36),(c[0],c[1],2.402)),'nonskid',keep=2)
    B.add('hatch_lh',join([cbox((-1.155,.47+y,2.425),(.12,.06,.05),.01) for y in(-.14,.14)]+[cyl((-1.17,.29,2.415),(-1.17,.65,2.415),.020,n(10))]),keep=1)
    peri(B,'ld_peri',(-.60,.47,2.492),0,.20,.085,n)
    B.add('ld_grab',tube([(-.90,.39,2.452),(-.90,.39,2.495),(-.90,.55,2.495),(-.90,.55,2.452)],.009,n(7),round_=.02),keep=0)
    B.node='turret'
    # small roof fittings
    B.add('dagr',join([cbox((-.30,.90,2.385),(.12,.12,.04),.008),lathe([(0,0),(.05,0),(.05,.03),(.03,.05),(0,.055)],n(14),(-.30,.90,2.40))]),'jug',keep=0)
    B.add('roof_step',cbox((.30,-.25,2.35),(.22,.11,.014),.004),keep=0)
    for i,(x,y) in enumerate(((.95,-.62),(.95,.45),(.72,.98))): B.add(f'roof_plug{i}',lathe([(0,0),(.035,0),(.035,.012),(.028,.018),(0,.018)],n(12),(x,y,2.288-.022*(x-.72)/.23*.9+.002)),keep=0)

# ------------------------------------------------------------------ MACHINE GUNS
def guns(B,n):
    # M2HB .50 on the commander's ring: 1.654 m long overall, 1.143 m barrel
    B.node='turret'
    B.add('mg_post',join([cbox((-.14,-.47,2.50),(.14,.16,.14),.015),cbox((-.10,-.47,2.66),(.10,.10,.26),.012)]),keep=3)
    B.add('mg_arm',join([cbox((-.25,-.47+s*.115,2.52),(.22,.022,.10),.006,rot('y',12)) for s in(-1,1)]),keep=0)
    B.node='mg_commander'; y=-.47; z=2.80
    B.add('m2_cradle',join([cbox((-.03,y,2.69),(.30,.085,.030),.006),cyl((-.05,y,2.60),(-.05,y,2.70),.032,n(12)),cbox((-.03,y+.055,2.735),(.28,.010,.085),.003),cbox((-.03,y-.055,2.735),(.28,.010,.085),.003)]),keep=1)
    B.add('m2_rec',cbox((-.02,y,2.79),(.50,.075,.125),.007),'gunmetal',keep=3)
    B.add('m2_cover',cbox((.02,y,2.862),(.38,.082,.032),.010),'gunmetal',keep=1)
    B.add('m2_coverh',join([cbox((-.06,y,2.882),(.10,.060,.016),.004),cbox((.17,y,2.880),(.05,.075,.02),.004)]),'gunmetal',keep=0)
    B.add('m2_trunn',cyl((.22,y,z),(.285,y,z),.044,n(14),b=.005),'gunmetal',keep=1)
    jk=lathe([(0,0),(.034,0),(.034,.235),(.030,.24),(0,.24)],n(16),(.28,y,z),(1,0,0))
    B.add('m2_jacket',jk,'gunmetal',keep=1)
    if B.L<0: B.det('m2_holes',join([cyl((.315+.042*i,y+.030*math.cos(a),z+.030*math.sin(a)),(.315+.042*i,y+.0352*math.cos(a),z+.0352*math.sin(a)),.011,14) for i in range(5) for a in np.arange(6)*math.pi/3+(i%2)*math.pi/6]),'black')
    B.add('m2_barrel',lathe([(0,0),(.0225,0),(.0225,.25),(.0185,.30),(.0175,.74),(.0185,.745),(.0185,.775),(.0062,.775),(.0062,.75),(0,.75)],n(14),(.515,y,z),(1,0,0)),'gunmetal',keep=3)
    if B.L>1: B.add('m2_jacket',cyl((.20,y,z),(.53,y,z),.034,n(16)),'gunmetal',keep=3)
    B.add('m2_bhandle',join([tube([(.62,y+.02,z),(.62,y+.055,z+.025),(.62,y+.055,z+.07)],.006,n(6)),cyl((.56,y+.055,z+.072),(.68,y+.055,z+.072),.013,n(8),b=.003)]),'gunmetal',keep=0)
    B.add('m2_back',cbox((-.285,y,2.79),(.030,.085,.135),.006),'gunmetal',keep=1)
    for s in(-1,1):
        B.add(f'm2_grip{s}',join([cyl((-.395,y+s*.075,2.735),(-.395,y+s*.075,2.845),.016,n(9),b=.004),tube([(-.29,y+s*.035,2.845),(-.395,y+s*.075,2.85)],.009,n(6)),tube([(-.29,y+s*.035,2.735),(-.395,y+s*.075,2.73)],.009,n(6))]),'gunmetal',keep=0)
    B.add('m2_charge',join([cbox((.02,y-.046,2.775),(.26,.018,.028),.004),cyl((.09,y-.05,2.775),(.09,y-.105,2.775),.010,n(8))]),'gunmetal',keep=0)
    B.add('m2_sightr',cbox((-.13,y,2.882),(.06,.045,.03),.005),'gunmetal',keep=0)
    B.add('m2_sightf',cbox((.245,y,2.865),(.022,.010,.040),.003),'gunmetal',keep=0)
    B.add('m2_can',cbox((.03,y+.225,2.735),(.30,.155,.185),.008),'green',keep=2)
    B.add('m2_canlid',cbox((.03,y+.225,2.832),(.31,.165,.016),.005),'green',keep=0)
    B.add('m2_tray',cbox((.03,y+.15,2.635),(.32,.32,.014),.004),keep=1)
    if B.L<1:
        bl=[]
        for i in range(7):
            t=i/6; p=np.array([.045,y+.20-.165*t,2.845+.025*math.sin(math.pi*t)]); bl.append(lathe([(0,0),(.0095,0),(.0095,.085),(.006,.10),(.0045,.115),(0,.135)],n(8,6),p-np.array([.06,0,0]),(1,0,0)))
        B.add('m2_belt',join(bl),'brass',keep=0)
    # M240 on the loader's skate
    B.node='turret'
    B.add('m240_post',join([cbox((-.345,.37,2.44),(.07,.10,.07),.01),cyl((-.345,.37,2.45),(-.345,.37,2.60),.020,n(10))]),keep=1)
    B.node='mg_loader'; y=.37; z=2.68
    B.add('m240_cradle',cbox((-.34,y,2.615),(.17,.055,.035),.005),keep=0)
    B.add('m240_rec',cbox((-.40,y,2.665),(.42,.058,.095),.006),'gunmetal',keep=2)
    B.add('m240_cover',cbox((-.36,y,2.725),(.27,.062,.030),.009),'gunmetal',keep=1)
    B.add('m240_barrel',lathe([(0,0),(.018,0),(.018,.18),(.0125,.20),(.011,.50),(.017,.505),(.017,.57),(.005,.57),(.005,.55),(0,.55)],n(12),(-.19,y,z),(1,0,0)),'gunmetal',keep=2)
    B.add('m240_gas',join([cyl((-.19,y,z-.040),(.13,y,z-.036),.012,n(8)),cbox((.14,y,z-.022),(.05,.028,.058),.004)]),'gunmetal',keep=0)
    B.add('m240_hand',cbox((-.10,y,z-.030),(.20,.050,.050),.010),'rubber',keep=0)
    B.add('m240_carry',tube([(-.12,y,z+.015),(-.12,y,z+.07),(-.02,y,z+.07)],.008,n(6),round_=.02),'gunmetal',keep=0)
    B.add('m240_back',join([cbox((-.62,y,2.665),(.03,.055,.085),.005)]+[cyl((-.685,y+s*.045,2.62),(-.685,y+s*.045,2.705),.013,n(8)) for s in(-1,1)]+[cbox((-.655,y,2.705),(.08,.11,.014),.004)]),'gunmetal',keep=0)
    B.add('m240_can',cbox((-.36,y+.115,2.645),(.24,.125,.15),.007),'green',keep=1)
    B.add('m240_sf',cbox((.335,y,z+.03),(.012,.008,.045),.002),'gunmetal',keep=0)

# ------------------------------------------------------------------ STOWAGE in the bustle rack
def stow(B,n):
    B.node='stowage'
    def wr(seed,amp,s):
        rng=np.random.RandomState(seed); K=rng.randn(7,3)*np.array([1,1,1])*9; ph=rng.rand(7)*6.28
        def f(V):
            d=sum(np.sin(V@K[i]/max(s)*.35*(1+i*.5)+ph[i])/(1+i*.4) for i in range(7)); return V*(1+amp*d)[:,None]
        return f
    nu,nv=(64,40) if B.L<0 else ((20,12) if B.L<1 else (12,7))
    # each: centre,size,exponent,material,yaw
    I=[((-3.26,-.62,2.155),(.68,.74,.36),.42,'canvas',0),((-3.28,.16,2.13),(.62,.62,.31),.38,'canvas_od',4),((-3.53,.72,2.11),(.28,.56,.28),.4,'canvas',0)]
    for i,(c,s,e,m,yaw) in enumerate(I):
        B.add(f'bag{i}',superell(c,s,e,nu,nv,rot('z',yaw),wr(i,.030,s)),m,keep=2,ang=70)
    roll=lambda c,L_,r,mat,nm,sd: B.add(nm,superell(c,(r*2,L_,r*2),.28,nu,nv,None,lambda V:wr(sd,.018,(r*2,L_,r*2))(np.stack([np.sign(V[:,0])*np.hypot(V[:,0],V[:,2])*np.abs(np.cos(np.arctan2(V[:,2],V[:,0]))),V[:,1],np.hypot(V[:,0],V[:,2])*np.sin(np.arctan2(V[:,2],V[:,0]))],1))),mat,keep=1,ang=70)
    roll((-3.12,-.58,2.40),1.02,.095,'canvas_od','roll0',5)
    roll((-3.36,-.52,2.395),.96,.085,'canvas','roll1',8)
    # straps over the bags
    for i,y in enumerate((-.88,-.38)):
        B.add(f'strap{i}',tube([(-2.95,y,2.06),(-2.94,y,2.33),(-3.03,y,2.49),(-3.14,y,2.505),(-3.30,y,2.49),(-3.46,y,2.44),(-3.58,y,2.26),(-3.61,y,2.06)],.009,n(6,4),round_=.05),'canvas_od',keep=0)
    B.add('can0',cbox((-3.45,.30,2.36),(.15,.29,.185),.006),'green',keep=1); B.add('can1',cbox((-3.27,.30,2.36),(.15,.29,.185),.006),'green',keep=1)
    B.add('canh',join([tube([(x,.22,2.45),(x,.22,2.475),(x,.38,2.475),(x,.38,2.45)],.005,n(5,4)) for x in(-3.45,-3.27)]),'green',keep=0)
    for i,y in enumerate((.60,.80)):
        B.add(f'jug{i}',join([superell((-3.52,y,2.33),(.175,.175,.34),.28,28 if B.L<0 else 12,16 if B.L<0 else 6),cyl((-3.47,y,2.50),(-3.47,y,2.535),.032,n(10),b=.004)]),'jug',keep=1)

# ------------------------------------------------------------------ RUNNING GEAR prototypes (axis = +Y, outboard face to +Y)
def running(B,n):
    B.node='roadwheel'; N=max(24,int(36*1.6)) if B.L<0 else [30,20,12,8][B.L]
    half=[(.255,.045),(.268,.050),(.268,.186),(.260,.190),(.250,.180),(.243,.122),(.225,.106),(.165,.088),(.108,.084),(.096,.096),(0,.096)]
    back=[(r,-h) for r,h in half[::-1]]
    if B.L>=0: back=[(0,-.096),(.225,-.106),(.262,-.190),(.262,-.045)]
    if B.L==1: half=[(.255,.045),(.268,.186),(.243,.122),(.165,.088),(0,.096)]
    if B.L>=2: half=[(.268,.186),(.235,.11),(0,.096)]; back=[(0,-.1),(.268,-.186)]
    Y=(0,1,0)
    B.add('rw_disc',lathe(back+half,N,axis=Y),keep=3,ang=32)
    ty=[(.262,.046),(.3095,.046),(.3175,.056),(.3175,.182),(.3095,.192),(.262,.190)] if B.L<0 else [(.262,.046),(.3175,.050),(.3175,.182),(.3095,.192),(.262,.190)] if B.L<1 else [(.262,.05),(.3175,.05),(.3175,.19),(.262,.19)]
    B.add('rw_tyre_o',lathe(ty,N,axis=Y,closed=True),'rubber',keep=3,ang=32); B.add('rw_tyre_i',lathe([(r,-h) for r,h in ty[::-1]],N,axis=Y,closed=True),'rubber',keep=2,ang=32)
    B.add('rw_hub',lathe([(0,0),(.066,0),(.066,.030),(.056,.046),(.030,.050),(.028,.062),(0,.064)],n(20),(0,.094,0),Y),'gunmetal',keep=1)
    if B.L<1 and B.L>=0: pass
    hb=[(.137*math.cos(a),.0855,.137*math.sin(a)) for a in np.arange(10)*math.pi/5]
    if B.L==0: B.add('rw_bolts',join([cyl(p,np.array(p)+(0,.020,0),.0125,6) for p in hb]),keep=0)
    elif B.L<0: B.add('rw_bolts',join([cyl(p,np.array(p)+(0,.020,0),.0125,6,b=.0015) for p in hb]),keep=0,ang=25); B.det('rw_wash',join([cyl(p,np.array(p)+(0,.004,0),.020,20,b=.001) for p in hb]))
    B.bolts('rw_ob',[(.212*math.cos(a),.1015,.212*math.sin(a)) for a in np.arange(8)*math.pi/4+.2],(0,1,0),.009,.010)
    B.bolts('rw_hb',[(.045*math.cos(a),.139,.045*math.sin(a)) for a in np.arange(6)*math.pi/3],(0,1,.0),.006,.006,mat='gunmetal')
    B.node='sprocket'
    T=11; pts=[]
    R=PITCH/(2*math.sin(math.pi/T))
    for i in range(T):
        a=2*math.pi*i/T; st=2*math.pi/T # valley at a, tooth at a+st/2
        pr=[(-.32,R-.028),(-.16,R-.042),(0,R-.046),(.16,R-.042),(.32,R-.028),(.40,R+.012),(.46,R+.030),(.54,R+.030),(.60,R+.012)] if B.L<2 else [(-.25,R-.045),(.25,R-.045),(.44,R+.03),(.56,R+.03)]
        pts+=[(r*math.cos(a+f*st),r*math.sin(a+f*st)) for f,r in pr]
    sl=[circ(.238*math.cos(2*math.pi*(i+.5)/T),.238*math.sin(2*math.pi*(i+.5)/T),.026,n(10)) for i in range(T)] if B.L<1 else ()
    for s,nm in((1,'o'),(-1,'i')):
        m=ext(pts,.262*s,.308*s,'xz',holes=[circ(0,0,.155,n(24))]+list(sl))
        B.add('sp_ring_'+nm,m,'steel',keep=3 if s>0 else 2)
    B.add('sp_drum',lathe([(0,-.25),(.19,-.25),(.19,-.262),(.19,.262),(.165,.262),(.160,.235),(.12,.215),(.10,.240),(0,.240)],n(28),axis=Y),keep=2,ang=32)
    B.add('sp_cap',lathe([(0,0),(.085,0),(.085,.045),(.070,.062),(.03,.066),(0,.066)],n(20),(0,.235,0),Y),keep=1)
    B.bolts('sp_b',[(.178*math.cos(a),.308,.178*math.sin(a)) for a in np.arange(22)*2*math.pi/22],(0,1,0),.009,.012)
    B.bolts('sp_b2',[(.062*math.cos(a),.2975,.062*math.sin(a)) for a in np.arange(8)*math.pi/4],(0,1,0),.009,.010)
    B.node='roller'
    B.add('ro',lathe([(0,-.15),(.05,-.15),(.05,-.13),(.11,-.13),(.11,-.04),(.06,-.035),(.06,.035),(.11,.04),(.11,.13),(.05,.13),(.05,.15),(0,.15)],n(20),axis=Y),'rubber',keep=1)
    # track shoe T158: x along the track, y across, +z = ground side. Joint with the next shoe at x=+PITCH/2
    B.node='link'; h=PITCH/2
    if B.L>=2:
        k=1 if B.L==2 else 2
        for dx in ([0] if k==1 else [0]):
            B.add('lk_box',conv([(x*h*k*.94,y*.3175,z) for x in(-1,1) for y in(-1,1) for z in(-.032,.045)]+[(x*h*k*.72,y*.26,.070) for x in(-1,1) for y in(-1,1)]) if B.L==2 else box((h,0,.018),(2*PITCH*.97,.635,.10)),'steel',keep=3)
        if B.L==2: B.add('lk_horn',conv([(h-.03,-.014,-.03),(h+.03,-.014,-.03),(h-.03,.014,-.03),(h+.03,.014,-.03),(h,0,-.135)]),'steel',keep=2)
    def link(dx,tag,keep):
        A=lambda nm,m,mat,k=keep,**kw: B.add(nm+tag,m.tf(None,(dx,0,0)),mat,keep=k,**kw)
        for s in(1,-1):
            A(f'lk_body{s}',cbox((0,s*.147,.002),(.166,.232,.064),.014) if B.L<1 else box((0,s*.147,.002),(.166,.232,.064)),'steel')
            A(f'lk_in{s}',cbox((0,s*.147,-.031),(.138,.205,.010),.004) if B.L<0 else box((0,s*.147,-.0315),(.138,.205,.009)),'rubber',min(keep,0))
            px,py=.076,.104; c=.030
            oc=[(px,-py+c),(px,py-c),(px-c,py),(-px+c,py),(-px,py-c),(-px,-py+c),(-px+c,-py),(px-c,-py)]
            A(f'lk_pad{s}',conv([(x,y+s*.147,.030) for x,y in oc]+[(x*.97,y*.975+s*.147,.062) for x,y in oc]+[(x*.90,y*.92+s*.147,.070) for x,y in oc]) if B.L<1 else conv([(x,y+s*.147,.030) for x,y in oc]+[(x*.92,y*.94+s*.147,.070) for x,y in oc]),'rubber')
            # end connector
            st=[(h+.054*math.cos(t)+(.0 if True else 0),.0305*math.sin(t)+.002) for t in np.linspace(0,2*math.pi,n(12,6),endpoint=False)]
            A(f'lk_end{s}',ext(st,s*.266,s*.3175),'steel')
            A(f'lk_wedge{s}',cbox((h,s*.292,.040),(.045,.036,.022),.005),'steel',min(keep,0))
            for q in(-1,1): A(f'lk_pin{s}{q}',cyl((h+q*.026,s*.26,.002),(h+q*.026,s*.3225,.002),.0125,n(8),b=.002),'steel',min(keep,-1 if B.L!=0 else -1)) if B.L<0 else None
        A('lk_mid',cbox((h,0,.008),(.105,.056,.060),.008) if B.L<1 else box((h,0,.008),(.105,.056,.060)),'steel')
        A('lk_horn',conv([(h+x,y,-.02) for x in(-.045,.045) for y in(-.020,.020)]+[(h+x,y,-.085) for x in(-.034,.034) for y in(-.015,.015)]+[(h+x,y,-.135) for x in(-.014,.014) for y in(-.008,.008)]),'steel')
        if B.L<1:
            for q in(-1,1): A(f'lk_rod{q}',cyl((q*.071,-.27,.002),(q*.071,.27,.002),.016,n(8)),'steel',min(keep,0))
    def link_lo():
        for s in(1,-1):
            px,py,c=.076,.104,.030
            if B.L==0:
                B.add(f'lk_body{s}',box((0,s*.147,.002),(.166,.232,.064)),'steel')
                oc=[(px,-py+c),(px,py-c),(px-c,py),(-px+c,py),(-px,py-c),(-px,-py+c),(-px+c,-py),(px-c,-py)]
                B.add(f'lk_pad{s}',conv([(x,y+s*.147,.030) for x,y in oc]+[(x*.95,y*.96+s*.147,.070) for x,y in oc]),'rubber')
                st=[(h+.054*math.cos(t),.0305*math.sin(t)+.002) for t in np.linspace(0,2*math.pi,8,endpoint=False)]
                B.add(f'lk_end{s}',ext(st,s*.266,s*.3175),'steel')
            else:
                B.add(f'lk_pad{s}',conv([(x*.083,y*.110+s*.147,-.030) for x in(-1,1) for y in(-1,1)]+[(x*.070,y*.098+s*.147,.070) for x in(-1,1) for y in(-1,1)]),'rubber')
                B.add(f'lk_end{s}',box((h,s*.292,.002),(.098,.051,.060)),'steel')
        if B.L==0:
            B.add('lk_mid',box((h,0,.008),(.105,.056,.060)),'steel')
            for q in(-1,1): B.add(f'lk_rod{q}',cyl((q*.071,-.27,.002),(q*.071,.27,.002),.016,6),'steel')
        B.add('lk_horn',conv([(h+x,y,-.02) for x in(-.045,.045) for y in(-.020,.020)]+[(h+x,y,-.135) for x in(-.018,.018) for y in(-.010,.010)]),'steel')
    if 0<=B.L<2: link_lo()
    if B.L<0:
        link(0,'',1)
        for d in(-2,-1,1,2): link(d*PITCH,f'#n{d}',-1)

SEED=3.
# texture density by part: small or shared parts can afford more
DENSITY=dict(roadwheel=1.35,sprocket=1.2,roller=.6,link=1.7,mg_commander=1.7,mg_loader=1.6,citv=1.2,stowage=.9,hatch_commander=1.1,hatch_loader=1.1)
HATCHES={'hatch_commander':['x',-95],'hatch_loader':['x',-95],'hatch_driver':['y',-75]}
def markings():
    L=lambda **k:dict(v=(0,0,1),**k); S=(-1,0,0),(1,0,0); m=[]
    for s in(1,-1):
        u=S[0] if s>0 else S[1]
        m.append(L(shape='chevron',o=(.86,s*1.83,1.07),u=u,h=.40,cls=0,a=.86,dep=.03))
        m.append(L(text='C-12',o=(-2.62,s*1.60,2.13),u=u,h=.15,cls=1,dep=.07))
        m.append(L(text='COLD HARBOR',o=(4.30,s*.10,1.895),u=u,h=.078,cls=1,dep=.05))
        m.append(L(text='LIFT',o=(2.36,s*1.83,1.00),u=u,h=.030,cls=0,dep=.03)); m.append(L(text='NO STEP',o=(-.63,s*1.60,1.93),u=u,h=.030,cls=1,dep=.06))
    f=unit((.425,0,.485)); 
    for t,y,h in(('7AD 3-41AR',-.45,.085),('C-12',.66,.085),('USA 9B4172',-.45,.045)): m.append(dict(text=t,o=(3.27 if h>.05 else 3.19,y,.99 if h>.05 else .90),u=(0,1,0),v=f,h=h,cls=0,dep=.05))
    for t,y in(('C-12',1.47),('3-41AR',-1.47)): m.append(L(text=t,o=(-4.30,y,1.345),u=(0,-1,0),h=.075,cls=0,dep=.03))
    m.append(dict(text='JP-8 ONLY',o=(-3.55,1.20,1.75),u=(0,-1,0),v=(1,0,0),h=.035,cls=0,dep=.03)); m.append(dict(text='NO STEP',o=(-1.96,.42,2.41),u=(0,-1,0),v=(1,0,0),h=.05,cls=1,dep=.04))
    return m
def collision():
    tub=[(3.42,1.18),(2.98,.66),(2.72,.48),(-4.00,.48),(-4.40,.93),(-4.40,1.745),(-2.73,1.745),(-1.50,1.50),(1.55,1.49)]
    hull=[conv([(x,y,z) for x,z in tub[:5]+[(-4.40,1.50),(1.55,1.49)] for y in(-1.05,1.05)]),conv([(x,y,z) for x,z in((3.43,1.2),(2.55,1.44),(1.5,1.49),(-1.5,1.50),(-2.73,1.745),(-4.40,1.745),(-4.40,1.1),(3.35,1.15)) for y in(-1.829,1.829)])]
    for s in(1,-1): hull.append(conv([(x,s*y,z) for x,z in((3.28,1.2),(3.05,.75),(1.95,.0),(-2.85,.0),(-3.95,.65),(-4.0,1.2)) for y in(1.105,1.829)]))
    hull.append(box((1.70,0,1.53),(.8,.95,.14)))
    pts=[R_T1,R_T2,R_B1,R_B2,L_T1,L_T2,L_B1,L_B2,(-.35,-1.655,1.70),(-.35,1.655,1.70),(-2.72,-1.55,1.83),(-2.72,1.55,1.83),(-2.72,-1.5,2.40),(-2.72,1.5,2.40),(-.35,-1.58,2.40),(-.35,1.58,2.40),(.9,0,1.57),(-1.7,.9,1.58),(-1.7,-.9,1.58)]
    tur=[conv(pts),box((-3.24,0,2.14),(.98,2.14,.42)),cbox((-.76,-.48,2.53),(1.0,1.0,.24),.2),box((.27,-.81,2.45),(.5,.66,.25)),cbox((.175,.68,2.60),(.46,.46,.50),.1)]
    gn=[conv([(1.24,-.385,1.66),(1.24,.255,1.66),(1.24,-.385,2.2),(1.24,.255,2.2),(1.92,-.385,1.8),(1.92,.255,1.8),(1.84,-.385,2.1),(1.84,.255,2.1)]),cyl((1.9,0,1.89),(MUZZLE_X,0,1.89),.125,8)]
    return dict(hull=hull,turret=tur,gun=gn)
