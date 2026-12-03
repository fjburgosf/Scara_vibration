import matplotlib as mpl
mpl.rcParams.update({"font.family":["Liberation Sans","Arial","DejaVu Sans"],"font.size":8,"axes.titlesize":8.5,"axes.labelsize":8,"xtick.labelsize":7.5,"ytick.labelsize":7.5,
 "legend.fontsize":7.5,"axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":0.6,"xtick.major.width":0.6,"ytick.major.width":0.6,
 "axes.edgecolor":"black","axes.labelcolor":"black","xtick.color":"black","ytick.color":"black","text.color":"black",
 "grid.color":"#e6e6e6","grid.linewidth":0.5,"axes.grid":False,"savefig.dpi":300,"figure.dpi":150,"pdf.fonttype":42,"lines.linewidth":1.2})
COL={"A":"#000000","B":"#d62728","C":"#1f77b4","D":"#2ca02c"}
MK={"A":"o","B":"s","C":"^","D":"D"}
NOM={"A":"A  baseline","B":"B  feedforward","C":"C  IMU damping","D":"D  FF + IMU"}
INK="black"; MUTED="#666666"
CM=1/2.54
def panel(ax,letra,dx=-0.13): ax.text(dx,1.04,letra,transform=ax.transAxes,fontsize=10,fontweight="bold",va="bottom")
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
def logticks(ax,ticks):
    ax.yaxis.set_major_locator(FixedLocator(ticks)); ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p: ("%g"%v)))
