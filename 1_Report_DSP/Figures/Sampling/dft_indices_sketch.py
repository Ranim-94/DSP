# Sketches for "Examining indices in DFT" (sampling.tex). Vector PDF output.
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"serif","mathtext.fontset":"cm","font.size":11,"pdf.fonttype":42})
N0=8
def base(F): return np.exp(-(F/2.2)**2)*(1+0.35*F/2.2)      # one copy of the spectrum (asymmetric to see copies)
def per(F):  return sum(base(F-m*N0) for m in range(-3,4))    # periodic spectrum, period N0 (= Fs in units of F0)
k=np.arange(-N0,2*N0); Fc=np.linspace(-N0-.5,2*N0-.5,3000)
BLUE="#2a6fdb"; RED="#d9534f"; GREY="#9aa0a6"; GREEN="#3c763d"
def stems(a,ks,c):
    a.vlines(ks,0,per(ks),color=c,lw=1.6); a.plot(ks,per(ks),"o",color=c,ms=5)
def axes_common(a,ylo):
    a.plot(Fc,per(Fc),color=GREY,lw=1,ls="--",label=r"$X_s(F)$, periodic with period $F_s=N_0F_0$")
    a.set_xticks(k); a.set_xlim(-N0-.5,2*N0-.5); a.set_ylim(ylo,1.6); a.set_yticks([])
    for s in ["top","right","left"]: a.spines[s].set_visible(False)
# Figure 1: |F| <= Fs/2  <=>  |k| <= N0/2
fig,a=plt.subplots(figsize=(10,3.6)); axes_common(a,0)
a.axvspan(-N0/2,N0/2,color=BLUE,alpha=.08)
m=(k>=-N0/2)&(k<=N0/2); stems(a,k[m],BLUE); stems(a,k[~m],GREY)
for x,t in [(-N0/2,r"$k=-\frac{N_0}{2}\ \leftrightarrow\ F=-\frac{F_s}{2}$"),(N0/2,r"$k=\frac{N_0}{2}\ \leftrightarrow\ F=\frac{F_s}{2}$")]:
    a.axvline(x,color=BLUE,lw=1); a.text(x,1.42,t,ha="center",color=BLUE)
a.text(0,1.13,r"$X(F)=T_s\,X_s(F)$ valid for $|F|\leq\frac{F_s}{2}\ \Leftrightarrow\ |k|\leq\frac{N_0}{2}$",ha="center")
a.set_xlabel(r"index $k$  (frequency $F=k\,F_0$),  example $N_0=8$")
a.legend(loc="upper right",frameon=False,fontsize=9,bbox_to_anchor=(1,1.02))
plt.tight_layout(); plt.savefig("dft_indices_range.pdf"); plt.savefig("dft_indices_range.png",dpi=110)
# Figure 2: X_{-m} = X_{N0-m}
fig,a=plt.subplots(figsize=(10,4.0)); axes_common(a,-.38)
a.axvspan(-.5,N0-.5,color=GREEN,alpha=.08)
for kk in k:
    c=RED if (-N0/2<kk<0) or (N0/2<kk<N0) else (BLUE if 0<=kk<=N0/2 else GREY); stems(a,np.array([kk]),c)
for mm in [1,2,3]:
    a.annotate("",xy=(N0-mm,per(N0-mm)+.08),xytext=(-mm,per(-mm)+.08),
               arrowprops=dict(arrowstyle="->",color=RED,lw=1.2,connectionstyle="arc3,rad=-0.3"))
a.text(N0/2-.5,1.40,r"$X_{-m}=X_{-m+N_0}=X_{N_0-m}$  (periodicity with $k=-m$):  $-1\to7,\ -2\to6,\ -3\to5$",ha="center",color=RED)
a.text(N0/2-.5,-.30,r"DFT indices $k=0,1,\dots,N_0-1$",ha="center",color=GREEN)
a.set_xlabel(r"index $k$,  example $N_0=8$")
plt.tight_layout(); plt.savefig("dft_indices_wrap.pdf"); plt.savefig("dft_indices_wrap.png",dpi=110)
