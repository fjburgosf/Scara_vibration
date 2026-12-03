import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rutas import *
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from estilo import *
import numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
import json
from PIL import Image
fig=plt.figure(figsize=(17.5*CM,17.4*CM))
gt=fig.add_gridspec(1,2,wspace=0.03,left=0.01,right=0.99,top=0.94,bottom=0.495)
gs=fig.add_gridspec(1,2,width_ratios=[1,1],left=0.015,right=0.99,top=0.44,bottom=0.02)
# a: robot completo (vista oblicua)
ax=fig.add_subplot(gt[0,0])
ro=Image.open(os.path.join(FIGS,"foto_robot.jpg")); k=ro.size[0]/1233; R0=130  # coordenadas en px de una imagen de 1233 px de ancho
ro=ro.crop((0,round(R0*k),ro.size[0],ro.size[1]))
ax.imshow(np.asarray(ro)); ax.axis("off"); panel(ax,"a",-0.01)
kw=dict(fontsize=6.8,ha="center",va="center",bbox=dict(boxstyle="square,pad=0.3",fc="white",ec="black",lw=0.6),
        arrowprops=dict(arrowstyle="-",color="black",lw=0.8,shrinkA=0,shrinkB=0),zorder=6)
P=lambda x,y:(x*k,(y-R0)*k)
ax.annotate("X-Y five-bar\nmechanism",xy=P(520,470),xytext=P(330,200),**kw)
ax.annotate("Z axis",xy=P(905,380),xytext=P(1080,170),**kw)
ax.annotate("Gripper",xy=P(880,1010),xytext=P(1090,1150),**kw)
ax.annotate("Integrated\nservomotors",xy=P(560,640),xytext=P(230,1170),**kw)
# b: foto cenital con la IMU en el distal derecho y recuadro del montaje
ax=fig.add_subplot(gt[0,1]); Y0,Y1=150,3060
im=Image.open(os.path.join(FIGS,"foto_cenital.jpg")); im=im.crop((0,Y0,im.size[0],Y1))
ax.imshow(np.asarray(im)); ax.axis("off"); panel(ax,"b",-0.01)
ix,iy=json.load(open(os.path.join(FIGS,"foto_cenital.json")))["imu_px"]; iy-=Y0
ax.add_patch(Circle((ix,iy),100,fc="none",ec="black",lw=1.1,zorder=5))
ax.annotate("BNO055 IMU\n(right distal link)",xy=(ix+85,iy-50),xytext=(ix+640,iy-560),fontsize=6.8,ha="center",va="center",
            bbox=dict(boxstyle="square,pad=0.3",fc="white",ec="black",lw=0.6),arrowprops=dict(arrowstyle="-",color="black",lw=0.8,shrinkA=0,shrinkB=0),zorder=6)
# recuadro: primer plano de la IMU en el bolsillo de la cara inferior del distal derecho (foto desde abajo)
ins=ax.inset_axes([0.0,0.0,0.52,0.40]); c=Image.open(os.path.join(FIGS,"foto_imu.jpg")).crop((330,230,1250,780))
ins.imshow(np.asarray(c)); ins.set_xticks([]); ins.set_yticks([])
for s in ins.spines.values(): s.set_color("white"); s.set_linewidth(1.5)
ins.annotate("BNO055, underside\nof the link",xy=(255,265),xytext=(470,80),fontsize=6.4,ha="center",va="center",
             bbox=dict(boxstyle="square,pad=0.25",fc="white",ec="black",lw=0.5),arrowprops=dict(arrowstyle="->",color="black",lw=0.8,shrinkA=0,shrinkB=2))
# c: esquema del cinco barras
ax=fig.add_subplot(gs[0,0]); ax.set_aspect("equal")
L1=L4=120; L2=L3=180; D=150
E=np.array([75.,215.])
def codo(base,Lp,Ld,E,signo):
    d=np.hypot(*(E-base)); a=(Lp**2-Ld**2+d**2)/(2*d); h=np.sqrt(Lp**2-a**2); u=(E-base)/d; n=np.array([-u[1],u[0]])
    return base+a*u+signo*h*n
A1=np.array([0,0.]); A2=np.array([D,0.]); B1=codo(A1,L1,L2,E,+1); B2=codo(A2,L4,L3,E,-1)
G="#9a9a9a"
ax.plot([-25,175],[0,0],color=G,lw=0.8)
for p,q,lw,c in ((A1,B1,3.2,"#555555"),(A2,B2,3.2,"#555555"),(B1,E,2.4,"#888888"),(B2,E,2.4,"#888888")): ax.plot([p[0],q[0]],[p[1],q[1]],color=c,lw=lw,solid_capstyle="round",zorder=3)
for p in (A1,A2): ax.add_patch(Circle(p,5,fc="white",ec=INK,lw=0.9,zorder=4))
for p in (B1,B2): ax.add_patch(Circle(p,3.5,fc="white",ec=INK,lw=0.8,zorder=4))
ax.add_patch(Circle(E,6,fc=INK,ec=INK,zorder=5))
# IMU en el distal derecho a 33.5 mm del efector
u=(B2-E)/np.hypot(*(B2-E)); I=E+33.5*u
ax.add_patch(FancyBboxPatch((I[0]-6,I[1]-4),12,8,boxstyle="round,pad=0.5",fc="black",ec="none",zorder=6))
ax.annotate("BNO055 IMU\n(gz, ax, ay)",xy=I,xytext=(190,160),fontsize=6.8,color=INK,arrowprops=dict(arrowstyle="-",color=MUTED,lw=0.6),ha="center")
# tareas
ax.plot([25,125,125,25,25],[240,240,140,140,240],color="black",lw=0.8,ls=(0,(3,2)),zorder=2)
th=np.linspace(0,2*np.pi,200); ax.plot(75+50*np.cos(th),190+50*np.sin(th),color="black",lw=0.8,ls=(0,(1,1.5)),zorder=2)
for p in ((0,180),(150,250)): ax.plot(*p,marker="x",color="black",ms=5,mew=1.1,zorder=6)
ax.annotate("",xy=(150,250),xytext=(0,180),arrowprops=dict(arrowstyle="<->",color="black",lw=0.8),zorder=2)
ax.text(-30,180,"pick\n(0, 180)",ha="right",va="center",fontsize=6.8); ax.text(178,238,"place\n(150, 250)",ha="left",va="center",fontsize=6.8)
ax.text(75,245,"square 100 mm",ha="center",fontsize=6.6); ax.text(75,134,"circle r = 50 mm",ha="center",va="top",fontsize=6.6)
ax.text(A1[0],-12,"motor 1\n$q_1$",ha="center",va="top",fontsize=6.8); ax.text(A2[0],-12,"motor 2\n$q_2$",ha="center",va="top",fontsize=6.8)
ax.text(B1[0]-6,B1[1],"$L_1$=120",ha="right",fontsize=6.4,color=MUTED); ax.text(B2[0]+6,B2[1],"$L_4$=120",ha="left",fontsize=6.4,color=MUTED)
ax.text(75,8,"D = 150 mm",ha="center",fontsize=6.4,color=MUTED); ax.text(E[0]-12,E[1]+4,"E",fontsize=7.5,fontweight="bold",ha="right")
ax.set_xlim(-92,228); ax.set_ylim(-45,275); ax.axis("off"); panel(ax,"c",0.0)
# d: cadena de latencias
ax=fig.add_axes([0.70,0.085,0.28,0.355])
filas=[("Planner tick\n(IK, 250 Hz)",0,4,"bound"),("IMU sample + EKF\n(100 Hz; EKF ≤ 1.9 ms)",0,11.9,"bound"),
       ("Servo, motor 2\n(pulse → motion)",22.9,(21.6,26.6),"meas"),("Servo, motor 1\n(pulse → motion)",29.8,(28.2,31.3),"meas")]
ys=[]; labs=[]
for k,(lab,v,ext,tipo) in enumerate(filas):
    y=len(filas)-1-k; ys.append(y); labs.append(lab)
    if tipo=="bound":
        ax.barh(y,ext,left=0,height=0.45,color="#d9d9d9",edgecolor="black",lw=0.7); ax.text(ext+0.6,y,"≤ %g ms"%ext,va="center",fontsize=7)
    else:
        ax.plot([ext[0],ext[1]],[y,y],color=INK,lw=1.4); ax.plot(v,y,"o",color=INK,ms=5); ax.text(ext[1]+0.8,y,"%.1f ms"%v,va="center",fontsize=7)
ax.axvline(25.7,color="black",lw=0.8,ls=(0,(4,2))); ax.text(26.2,3.55,"identified τ\n= 25.7 ms",color=INK,fontsize=6.8,va="center")
ax.set_ylim(-0.6,3.9); ax.set_xlim(0,40); ax.set_yticks(ys); ax.set_yticklabels(labs,fontsize=6.6); ax.tick_params(axis="y",length=0)
ax.set_xlabel("Delay (ms)"); None; ax.grid(axis="x"); ax.set_axisbelow(True); panel(ax,"d",-0.62)
None
fig.savefig(os.path.join(FIGS,"fig1_plataforma.png")); fig.savefig(os.path.join(FIGS,"fig1_plataforma.pdf"))
