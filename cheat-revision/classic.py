from pathlib import Path
src=r"""
@Electromagnetic fields and Maxwell's equations
#Fields and sources
Electric field (V/m)| \mathbf F=q\mathbf E ; \mathbf D=\varepsilon_0\mathbf E+\mathbf P\quad[\mathrm{C/m^2}]
Magnetic field (A/m)| \mathbf B=\mu_0(\mathbf H+\mathbf M)\quad[\mathrm T=\mathrm{Wb/m^2}]
Charge and current| \rho_v\ [\mathrm{C/m^3}],\quad\rho_s\ [\mathrm{C/m^2}],\quad I=\int_S\mathbf J\cdot d\mathbf A
!Polarization $\mathbf P$ (C/m$^2$) and magnetization $\mathbf M$ (A/m) measure dipole moment per volume.
Material parameters|\varepsilon=\varepsilon_0\varepsilon_r\ [\mathrm{F/m}] ; \mu=\mu_0\mu_r\ [\mathrm{H/m}] ; \mathbf J_c=\sigma\mathbf E,\quad\sigma\ [\mathrm{S/m}]
#Maxwell's equations in differential and integral form
Electric Gauss law|\nabla\cdot\mathbf D=\rho_{\rm free} ; \oint_S\mathbf D\cdot d\mathbf A=Q_{\rm free,encl}
Magnetic Gauss law|\nabla\cdot\mathbf B=0 ; \oint_S\mathbf B\cdot d\mathbf A=0
Faraday|\nabla\times\mathbf E=-\frac{\partial\mathbf B}{\partial t} ; \oint_C\mathbf E\cdot d\mathbf l=-\frac{d}{dt}\int_S\mathbf B\cdot d\mathbf A=-\frac{d\Phi_B}{dt}
Ampère--Maxwell|\nabla\times\mathbf H=\mathbf J_f+\frac{\partial\mathbf D}{\partial t} ; \oint_C\mathbf H\cdot d\mathbf l=\int_S\mathbf J_f\cdot d\mathbf A+\frac{d}{dt}\int_S\mathbf D\cdot d\mathbf A
!$\mathbf J_f$ is free current density. For fixed surfaces, orient contour and normal by the right-hand rule.
Charge continuity|\nabla\cdot\mathbf J+\frac{\partial\rho}{\partial t}=0 ; \nabla\cdot\mathbf J=0\quad\text{(steady DC)}
#Flux, potentials and forces
Flux|\Phi_E=\int_S\mathbf E\cdot d\mathbf A\ [\mathrm{V\,m}] ; \Psi=\int_S\mathbf D\cdot d\mathbf A\ [\mathrm C] ; \Phi_B=\int_S\mathbf B\cdot d\mathbf A\ [\mathrm{Wb}]
Potentials|\mathbf B=\nabla\times\mathbf A ; \mathbf E=-\nabla\varphi-\frac{\partial\mathbf A}{\partial t}
Electrostatic voltage|V_{ab}=\varphi(a)-\varphi(b)=-\int_b^a\mathbf E\cdot d\mathbf l ; W=qV
Lorentz force|\mathbf F=q(\mathbf E+\mathbf v\times\mathbf B) ; \mathbf f=\rho_v\mathbf E+\mathbf J\times\mathbf B
#Vacuum constants
|\varepsilon_0\simeq8.854\,187\,8128\times10^{-12}\ \mathrm{F/m} ; \mu_0\simeq1.256\,637\,062\times10^{-6}\ \mathrm{H/m}
|c_0=\frac1{\sqrt{\mu_0\varepsilon_0}}=299\,792\,458\ \mathrm{m/s} ; \eta_0=\sqrt{\frac{\mu_0}{\varepsilon_0}}\simeq376.73\ \Omega
@Materials, electrostatics and boundaries
#Constitutive relations and polarization
Electric response|\mathbf P=\varepsilon_0\chi_e\mathbf E ; \mathbf D=\varepsilon\mathbf E ; \varepsilon=\varepsilon_0(1+\chi_e)=\varepsilon_0\varepsilon_r
Magnetic response|\mathbf M=\chi_m\mathbf H ; \mathbf B=\mu\mathbf H ; \mu=\mu_0(1+\chi_m)=\mu_0\mu_r
Total current|\mathbf J_{\rm total}=\sigma\mathbf E+\frac{\partial\mathbf D}{\partial t}
!Linear isotropic media use scalar parameters. Anisotropy requires tensors. Loss and dispersion can require complex frequency-dependent parameters.
Bound charge|\rho_b=-\nabla\cdot\mathbf P ; \sigma_b=\mathbf P\cdot\hat{\mathbf n} ; \rho=\rho_{\rm free}+\rho_b
Gauss laws|\nabla\cdot\mathbf E=\frac{\rho}{\varepsilon_0} ; \nabla\cdot\mathbf D=\rho_{\rm free}
#Electrostatics
Conservative field|\nabla\times\mathbf E=0\implies\mathbf E=-\nabla\varphi ; \nabla\cdot(\varepsilon\mathbf E)=\rho_{\rm free}
Poisson|\nabla\cdot(\varepsilon\nabla\varphi)=-\rho_{\rm free} ; \nabla^2\varphi=-\frac{\rho_{\rm free}}{\varepsilon}\quad(\varepsilon\text{ constant})
Laplace|\nabla^2\varphi=0\quad(\rho_{\rm free}=0,\ \varepsilon\text{ constant})
Point charges|\mathbf E=\frac{q\hat{\mathbf r}}{4\pi\varepsilon r^2} ; \varphi=\frac{q}{4\pi\varepsilon r} ; \mathbf F=\frac{q_1q_2\hat{\mathbf r}}{4\pi\varepsilon r^2}
Continuous charge|\varphi(\mathbf r)=\frac1{4\pi\varepsilon}\int_V\frac{\rho(\mathbf r')}{\lvert\mathbf r-\mathbf r'\rvert}\,dV'
#Capacitance and energy
Parallel plates|C=\frac QV=\frac{\varepsilon A}{d} ; \frac1{C_{\rm series}}=\sum_k\frac1{C_k} ; C_{\rm parallel}=\sum_k C_k
Stored energy|W_e=\frac12 CV^2=\frac{Q^2}{2C}=\frac12\int_V\mathbf E\cdot\mathbf D\,dV
Energy and pressure|u_e=\frac12\mathbf E\cdot\mathbf D ; p=\frac12\varepsilon E^2\quad\text{(normal to conductor)}
#Interface conditions
!The unit normal $\hat{\mathbf n}$ points from medium 1 to medium 2. Surface current is measured in A/m.
Tangential fields|\hat{\mathbf n}\times(\mathbf E_2-\mathbf E_1)=0 ; \hat{\mathbf n}\times(\mathbf H_2-\mathbf H_1)=\mathbf J_{s,\rm free}
Normal fields|\hat{\mathbf n}\cdot(\mathbf D_2-\mathbf D_1)=\rho_{s,\rm free} ; \hat{\mathbf n}\cdot(\mathbf B_2-\mathbf B_1)=0
Ideal conductor (DC)|\mathbf E_{\rm inside}=0 ; \varphi=\mathrm{const} ; E_t=0 ; D_{n,\rm out}=\rho_s
!Dirichlet data specify $\varphi$. Neumann data specify $\partial\varphi/\partial n$ or normal flux and leave an additive constant if used alone. Linear solutions obey superposition.
@Waves, power and transmission lines
#Plane waves with the $e^{j\omega t}$ convention
Phasors|\nabla\times\mathbf E=-j\omega\mathbf B ; \nabla\times\mathbf H=\mathbf J+j\omega\mathbf D
Source-free, lossless|\nabla^2\mathbf E-\mu\varepsilon\frac{\partial^2\mathbf E}{\partial t^2}=0 ; v=\frac1{\sqrt{\mu\varepsilon}} ; \beta=\omega\sqrt{\mu\varepsilon}=\frac{2\pi}{\lambda} ; \lambda=\frac vf
Uniform plane wave|\mathbf H=\frac1\eta\hat{\mathbf k}\times\mathbf E ; \mathbf E=-\eta\hat{\mathbf k}\times\mathbf H ; \eta_{\rm lossless}=\sqrt{\frac\mu\varepsilon}
Lossy medium|\gamma=\alpha+j\beta=\sqrt{j\omega\mu(\sigma+j\omega\varepsilon)} ; \eta=\sqrt{\frac{j\omega\mu}{\sigma+j\omega\varepsilon}}
Good conductor|\alpha\simeq\beta\simeq\sqrt{\frac{\omega\mu\sigma}{2}} ; \delta=\frac1\alpha\simeq\sqrt{\frac2{\omega\mu\sigma}}
Wave speeds|v_p=\frac{\omega}{\beta} ; v_g=\frac{d\omega}{d\beta}
#Poynting vector and energy
Instantaneous|\mathbf S=\mathbf E\times\mathbf H\ [\mathrm{W/m^2}] ; u=\tfrac12(\mathbf E\cdot\mathbf D+\mathbf B\cdot\mathbf H)
Mean power flux|\langle\mathbf S\rangle=\tfrac12\operatorname{Re}(\mathbf E_{\rm pk}\times\mathbf H_{\rm pk}^*)=\operatorname{Re}(\mathbf E_{\rm rms}\times\mathbf H_{\rm rms}^*)
Conservation|\nabla\cdot\mathbf S+\frac{\partial u}{\partial t}+\mathbf J\cdot\mathbf E=0 ; \langle S\rangle=\frac{E_{\rm rms}^2}{\eta}=\eta H_{\rm rms}^2\quad\text{(lossless plane wave)}
#Normal incidence between lossless media
Field coefficients|\Gamma=\frac{\eta_2-\eta_1}{\eta_2+\eta_1} ; \tau=1+\Gamma=\frac{2\eta_2}{\eta_1+\eta_2}
Power coefficients|R=|\Gamma|^2 ; T=\frac{\eta_1}{\eta_2}|\tau|^2=1-R
Standing waves|\mathrm{VSWR}=\frac{1+|\Gamma|}{1-|\Gamma|} ; |\Gamma|=\frac{\mathrm{VSWR}-1}{\mathrm{VSWR}+1}
#Transmission lines and matching
Telegrapher equations|\frac{\partial V}{\partial z}=-RI-L\frac{\partial I}{\partial t} ; \frac{\partial I}{\partial z}=-GV-C\frac{\partial V}{\partial t}
Line parameters|\gamma=\sqrt{(R+j\omega L)(G+j\omega C)} ; Z_0=\sqrt{\frac{R+j\omega L}{G+j\omega C}}
Lossless line|Z_0=\sqrt{\frac LC} ; v_p=\frac1{\sqrt{LC}} ; \beta=\omega\sqrt{LC}
Load at $z=0$|\Gamma_L=\frac{Z_L-Z_0}{Z_L+Z_0} ; \Gamma(z)=\Gamma_L e^{2\gamma z}
Input impedance|Z_{\rm in}=Z_0\frac{Z_L+Z_0\tanh(\gamma\ell)}{Z_0+Z_L\tanh(\gamma\ell)} ; Z_{\rm in,lossless}=Z_0\frac{Z_L+jZ_0\tan(\beta\ell)}{Z_0+jZ_L\tan(\beta\ell)}
Quarter and half wave|Z_{\rm in}(\lambda/4)=\frac{Z_0^2}{Z_L} ; Z_0=\sqrt{Z_SZ_L}\ \text{(real match)} ; Z_{\rm in}(\lambda/2)=Z_L
Lossless stubs|Z_{\rm short}=jZ_0\tan(\beta\ell) ; Z_{\rm open}=-jZ_0\cot(\beta\ell) ; Z_L=Z_0\implies\Gamma_L=0
@Vector calculus in Cartesian coordinates
#Differential operators
Gradient|\nabla f=\hat{\mathbf x}\frac{\partial f}{\partial x}+\hat{\mathbf y}\frac{\partial f}{\partial y}+\hat{\mathbf z}\frac{\partial f}{\partial z}
Directional derivative|D_{\mathbf u}f=\hat{\mathbf u}\cdot\nabla f ; \max_{\hat{\mathbf u}}D_{\mathbf u}f=|\nabla f|
Divergence|\nabla\cdot\mathbf A=\frac{\partial A_x}{\partial x}+\frac{\partial A_y}{\partial y}+\frac{\partial A_z}{\partial z}
Curl|\nabla\times\mathbf A=\hat{\mathbf x}\left(\frac{\partial A_z}{\partial y}-\frac{\partial A_y}{\partial z}\right)+\hat{\mathbf y}\left(\frac{\partial A_x}{\partial z}-\frac{\partial A_z}{\partial x}\right)+\hat{\mathbf z}\left(\frac{\partial A_y}{\partial x}-\frac{\partial A_x}{\partial y}\right)
Scalar Laplacian|\nabla^2 f=\frac{\partial^2f}{\partial x^2}+\frac{\partial^2f}{\partial y^2}+\frac{\partial^2f}{\partial z^2}=\nabla\cdot\nabla f
!The gradient points uphill. Divergence measures outward flux per volume. Curl measures local circulation and equals twice the angular velocity for rigid rotation.
#Products and differential elements
Dot product|\mathbf A\cdot\mathbf B=A_xB_x+A_yB_y+A_zB_z=|\mathbf A||\mathbf B|\cos\theta
Determinants|\nabla\times\mathbf A=\begin{vmatrix}\hat x&\hat y&\hat z\\\partial_x&\partial_y&\partial_z\\A_x&A_y&A_z\end{vmatrix} ; \mathbf A\times\mathbf B=\begin{vmatrix}\hat x&\hat y&\hat z\\A_x&A_y&A_z\\B_x&B_y&B_z\end{vmatrix}
Elements|d\mathbf l=\hat x\,dx+\hat y\,dy+\hat z\,dz ; dV=dx\,dy\,dz ; d\mathbf A_x=\hat x\,dy\,dz\quad\text{(cyclic)}
#Integral theorems
Gradient theorem|\int_a^b\nabla f\cdot d\mathbf l=f(b)-f(a)
Gauss|\int_V\nabla\cdot\mathbf A\,dV=\oint_{\partial V}\mathbf A\cdot\hat{\mathbf n}\,dS
Stokes|\int_S(\nabla\times\mathbf A)\cdot\hat{\mathbf n}\,dS=\oint_{\partial S}\mathbf A\cdot d\mathbf l
!Use outward normals for closed surfaces and the right-hand rule for oriented boundaries.
#Vector identities
Zero identities|\nabla\times(\nabla f)=0 ; \nabla\cdot(\nabla\times\mathbf A)=0
Product rules|\nabla\cdot(f\mathbf A)=f\nabla\cdot\mathbf A+\mathbf A\cdot\nabla f ; \nabla\times(f\mathbf A)=f\nabla\times\mathbf A+\nabla f\times\mathbf A
Divergence|\nabla\cdot(\mathbf A\times\mathbf B)=\mathbf B\cdot(\nabla\times\mathbf A)-\mathbf A\cdot(\nabla\times\mathbf B)
Curl|\nabla\times(\mathbf A\times\mathbf B)=\mathbf A(\nabla\cdot\mathbf B)-\mathbf B(\nabla\cdot\mathbf A)+(\mathbf B\cdot\nabla)\mathbf A-(\mathbf A\cdot\nabla)\mathbf B
Double curl|\nabla\times(\nabla\times\mathbf A)=\nabla(\nabla\cdot\mathbf A)-\nabla^2\mathbf A
Gradient|\nabla(\mathbf A\cdot\mathbf B)=(\mathbf A\cdot\nabla)\mathbf B+(\mathbf B\cdot\nabla)\mathbf A+\mathbf A\times(\nabla\times\mathbf B)+\mathbf B\times(\nabla\times\mathbf A)
!On a simply connected domain, curl-free fields are conservative. Divergence-free fields are locally curls. A nonconstant harmonic function has no interior maximum or minimum.
@Derivatives and integrals
#Differentiation
Linear and product|(af+bg)'=af'+bg' ; (fg)'=f'g+fg' ; \left(\frac fg\right)'=\frac{f'g-fg'}{g^2}
Chain and inverse|\frac{d}{dx}f(g(x))=f'(g(x))g'(x) ; (f^{-1})'(y)=\frac1{f'(x)},\quad y=f(x)
Implicit|F(x,y)=0\implies\frac{dy}{dx}=-\frac{F_x}{F_y}
Leibniz|\frac d{dx}\int_{a(x)}^{b(x)}f(x,t)\,dt=f(x,b)b'-f(x,a)a'+\int_a^b\frac{\partial f}{\partial x}\,dt
Powers and logs|(x^n)'=nx^{n-1} ; (e^{ax})'=ae^{ax} ; (a^x)'=a^x\ln a ; (\ln x)'=\frac1x ; (\log_a x)'=\frac1{x\ln a}
Trigonometric|(\sin ax)'=a\cos ax ; (\cos ax)'=-a\sin ax ; (\tan x)'=\sec^2x
Inverse functions|(\arcsin x)'=\frac1{\sqrt{1-x^2}} ; (\arctan x)'=\frac1{1+x^2}
#Integration
Fundamental theorem|\int_a^b f(x)\,dx=F(b)-F(a),\quad F'=f
Substitution and parts|\int f(g(x))g'(x)\,dx=\int f(u)\,du ; \int u\,dv=uv-\int v\,du
Power and log|\int x^n\,dx=\frac{x^{n+1}}{n+1}+C\quad(n\ne-1) ; \int\frac{dx}x=\ln|x|+C
Common forms|\int e^{ax}\,dx=\frac{e^{ax}}a+C ; \int\sin(ax)\,dx=-\frac{\cos(ax)}a+C ; \int\cos(ax)\,dx=\frac{\sin(ax)}a+C
Inverse forms ($a>0$)|\int\frac{dx}{x^2+a^2}=\frac1a\arctan\frac xa+C ; \int\frac{dx}{\sqrt{a^2-x^2}}=\arcsin\frac xa+C
Definite ($a>0$)|\int_{-\infty}^\infty e^{-ax^2}\,dx=\sqrt{\frac\pi a} ; \int_0^\infty x^n e^{-ax}\,dx=\frac{n!}{a^{n+1}},\quad n=0,1,\ldots
Symmetry|\int_{-a}^a f\,dx=2\int_0^a f\,dx\ \text{(even)} ; \int_{-a}^a f\,dx=0\ \text{(odd)}
Trig identities|\sin^2x=\tfrac12(1-\cos2x) ; \cos^2x=\tfrac12(1+\cos2x) ; \sin x\cos x=\tfrac12\sin2x
#Several variables
Differentials|df=f_x\,dx+f_y\,dy+f_z\,dz ; \frac{dz}{dt}=\frac{\partial z}{\partial x}\frac{dx}{dt}+\frac{\partial z}{\partial y}\frac{dy}{dt}
Jacobian|\iint_R f(x,y)\,dx\,dy=\iint_S f(x(u,v),y(u,v))\left|\frac{\partial(x,y)}{\partial(u,v)}\right|du\,dv
Polar and cylindrical|x=r\cos\theta ; y=r\sin\theta ; dA=r\,dr\,d\theta ; dV=r\,dr\,d\theta\,dz
Spherical|dV=r^2\sin\theta\,dr\,d\theta\,d\varphi ; dA=r^2\sin\theta\,d\theta\,d\varphi
#Ordinary differential equations
First order|y'+p(x)y=q(x) ; M=e^{\int p\,dx} ; y=M^{-1}\left(\int Mq\,dx+C\right)
Constant coefficients|ay''+by'+cy=0\implies ar^2+br+c=0
Distinct or repeated|y=C_1e^{r_1x}+C_2e^{r_2x} ; y=(C_1+C_2x)e^{rx}\quad(r_1=r_2=r)
Complex roots|r=\alpha\pm j\beta\implies y=e^{\alpha x}(C_1\cos\beta x+C_2\sin\beta x)
@Series, complex numbers and phasors
#Sequences and convergence
Arithmetic|a_n=a_1+(n-1)d ; \sum_{k=1}^na_k=\frac n2(a_1+a_n)
Geometric|\sum_{k=0}^nar^k=a\frac{1-r^{n+1}}{1-r}\quad(r\ne1) ; \sum_{k=0}^\infty ar^k=\frac a{1-r}\quad(|r|<1)
The $p$-series|\sum_{n=1}^\infty\frac1{n^p}\ \text{converges iff }p>1 ; \sum_{n=1}^\infty\frac1n\ \text{diverges}
Necessary condition|\sum a_n\ \text{converges}\implies a_n\to0\quad\text{(converse false)}
Ratio and root tests|L=\lim_{n\to\infty}\left|\frac{a_{n+1}}{a_n}\right|\quad\text{or}\quad L=\limsup_{n\to\infty}\sqrt[n]{|a_n|}
!$L<1$ gives absolute convergence. $L>1$ gives divergence. $L=1$ is inconclusive. If $b_n$ decreases to zero, $\sum(-1)^n b_n$ converges.
#Taylor and Maclaurin expansions
Taylor polynomial|P_n(x)=\sum_{k=0}^n\frac{f^{(k)}(a)}{k!}(x-a)^k ; R_n=\frac{f^{(n+1)}(\xi)}{(n+1)!}(x-a)^{n+1}
Exponential|e^x=1+x+\frac{x^2}{2!}+\frac{x^3}{3!}+\cdots
Sine and cosine|\sin x=x-\frac{x^3}{3!}+\frac{x^5}{5!}-\cdots ; \cos x=1-\frac{x^2}{2!}+\frac{x^4}{4!}-\cdots
Logarithm|\ln(1+x)=x-\frac{x^2}2+\frac{x^3}3-\cdots,\quad -1<x\le1\quad\text{(conditional at 1)}
Binomial|(1+x)^\alpha=1+\alpha x+\frac{\alpha(\alpha-1)}{2!}x^2+\cdots,\quad |x|<1
Small $\lvert x\rvert$|\sin x\simeq x ; \cos x\simeq1-x^2/2 ; e^x\simeq1+x ; \ln(1+x)\simeq x
#Complex numbers
Euler|j^2=-1 ; z=a+jb=re^{j\theta}=r(\cos\theta+j\sin\theta)
Polar form|r=|z|=\sqrt{a^2+b^2} ; \theta=\operatorname{atan2}(b,a) ; z^*=a-jb ; zz^*=|z|^2
Exponential forms|\cos\theta=\frac{e^{j\theta}+e^{-j\theta}}2 ; \sin\theta=\frac{e^{j\theta}-e^{-j\theta}}{2j}
Products and ratios|z_1z_2=r_1r_2\angle(\theta_1+\theta_2) ; \frac{z_1}{z_2}=\frac{r_1}{r_2}\angle(\theta_1-\theta_2)
Powers and roots|z^n=r^ne^{jn\theta} ; z_k^{\phantom n}=\sqrt[n]r\,e^{j(\theta+2\pi k)/n},\quad k=0,\ldots,n-1,\quad z_k^n=z
#Phasors and sinusoidal steady state
Peak convention|x(t)=X_m\cos(\omega t+\varphi)=\operatorname{Re}(X_me^{j\varphi}e^{j\omega t}) ; X_{\rm pk}=X_m\angle\varphi
RMS convention|X=\frac{X_m}{\sqrt2}\angle\varphi ; \frac d{dt}\leftrightarrow j\omega ; \int dt\leftrightarrow\frac1{j\omega}
Impedance|V=ZI ; Z_R=R ; Z_L=j\omega L ; Z_C=\frac1{j\omega C}
Complex power|S=VI^*=P+jQ ; P=|V||I|\cos\varphi ; Q=|V||I|\sin\varphi ; |S|=|V||I|
Power factor|\mathrm{PF}=\frac{P}{|S|}=\cos\varphi\quad\text{(lagging inductive, leading capacitive)}
@Fourier series and transforms
#Periodic signals with $\omega_0=2\pi/T_0$
Trigonometric series|x(t)=\frac{a_0}2+\sum_{n=1}^\infty[a_n\cos(n\omega_0t)+b_n\sin(n\omega_0t)]
Coefficients|a_n=\frac2{T_0}\int_{T_0}x(t)\cos(n\omega_0t)\,dt ; b_n=\frac2{T_0}\int_{T_0}x(t)\sin(n\omega_0t)\,dt
Complex series|x(t)=\sum_{k=-\infty}^{\infty}c_ke^{jk\omega_0t} ; c_k=\frac1{T_0}\int_{T_0}x(t)e^{-jk\omega_0t}\,dt
Parseval|\frac1{T_0}\int_{T_0}|x(t)|^2\,dt=\sum_k|c_k|^2
!Integrate over one period. Real signals have $c_{-k}=c_k^*$. Even signals use cosines and odd signals use sines.
#Continuous Fourier transform
Angular frequency|X(\omega)=\int_{-\infty}^\infty x(t)e^{-j\omega t}\,dt ; x(t)=\frac1{2\pi}\int_{-\infty}^\infty X(\omega)e^{j\omega t}\,d\omega
Frequency in Hz|X(f)=\int_{-\infty}^\infty x(t)e^{-j2\pi ft}\,dt ; x(t)=\int_{-\infty}^\infty X(f)e^{j2\pi ft}\,df
#Transform pairs in angular frequency
Impulse and DC|\delta(t)\leftrightarrow1 ; 1\leftrightarrow2\pi\delta(\omega) ; e^{j\omega_0t}\leftrightarrow2\pi\delta(\omega-\omega_0)
Cosine|\cos(\omega_0t)\leftrightarrow\pi[\delta(\omega-\omega_0)+\delta(\omega+\omega_0)]
Sine|\sin(\omega_0t)\leftrightarrow j\pi[\delta(\omega+\omega_0)-\delta(\omega-\omega_0)]
Decay ($a>0$)|e^{-at}u(t)\leftrightarrow\frac1{a+j\omega} ; e^{-a|t|}\leftrightarrow\frac{2a}{a^2+\omega^2}
Pulses|\operatorname{rect}(t/T)\leftrightarrow T\operatorname{sinc}(\omega T/2) ; \operatorname{tri}(t/T)\leftrightarrow T\operatorname{sinc}^2(\omega T/2) ; \operatorname{sinc}x=\frac{\sin x}x
Impulse train|\sum_n\delta(t-nT_s)\leftrightarrow\frac{2\pi}{T_s}\sum_k\delta(\omega-k\omega_s) ; \omega_s=\frac{2\pi}{T_s}
#Properties and sampling
Linearity|ax(t)+by(t)\leftrightarrow aX(\omega)+bY(\omega)
Shifts|x(t-t_0)\leftrightarrow e^{-j\omega t_0}X(\omega) ; e^{j\omega_0t}x(t)\leftrightarrow X(\omega-\omega_0)
Scaling and reversal|x(at)\leftrightarrow\frac1{|a|}X(\omega/a) ; x(-t)\leftrightarrow X(-\omega) ; x^*(t)\leftrightarrow X^*(-\omega)
Derivatives|\frac{dx}{dt}\leftrightarrow j\omega X(\omega) ; tx(t)\leftrightarrow j\frac{dX}{d\omega}
Convolution|(x*y)(t)\leftrightarrow X(\omega)Y(\omega) ; x(t)y(t)\leftrightarrow\frac1{2\pi}(X*Y)(\omega)
Parseval|\int_{-\infty}^{\infty}|x(t)|^2\,dt=\frac1{2\pi}\int_{-\infty}^{\infty}|X(\omega)|^2\,d\omega
LTI systems|y=x*h\leftrightarrow Y=XH ; H=\frac YX ; \tau_p=-\frac{\angle H}{\omega} ; \tau_g=-\frac{d\angle H}{d\omega}
!For a bandlimited baseband signal, choose $f_s>2f_{\max}$. Filter before sampling. Spectral copies repeat every $f_s$.
@Laplace transforms and engineering essentials
#Unilateral Laplace transform
Definition|X(s)=\int_{0^-}^\infty x(t)e^{-st}\,dt ; s=\sigma+j\omega ; x(t)=\mathcal L^{-1}\{X(s)\}
Zero initial data|H(s)=\frac{Y(s)}{X(s)}\quad\text{(poles from denominator, zeros from numerator after cancellation)}
!For causal rational systems the region of convergence lies right of the rightmost pole. BIBO stability requires all poles in the open left half-plane.
Impulse, step, power|\delta(t)\leftrightarrow1 ; 1\leftrightarrow\frac1s ; t^n\leftrightarrow\frac{n!}{s^{n+1}} ; e^{at}\leftrightarrow\frac1{s-a}
Sinusoids|\sin\omega t\leftrightarrow\frac\omega{s^2+\omega^2} ; \cos\omega t\leftrightarrow\frac s{s^2+\omega^2}
Damped sinusoids|e^{-at}\sin\omega t\leftrightarrow\frac\omega{(s+a)^2+\omega^2} ; e^{-at}\cos\omega t\leftrightarrow\frac{s+a}{(s+a)^2+\omega^2}
#Operations and limiting values
Linearity and delay|\mathcal L\{ax+by\}=aX+bY ; \mathcal L\{x(t-a)u(t-a)\}=e^{-as}X(s),\quad a\ge0
Shift and scaling|\mathcal L\{e^{at}x(t)\}=X(s-a) ; \mathcal L\{x(at)\}=\frac1aX(s/a),\quad a>0
Derivatives|\mathcal L\{x'\}=sX-x(0^-) ; \mathcal L\{x''\}=s^2X-sx(0^-)-x'(0^-)
Integration|\mathcal L\left\{\int_0^t x(\tau)\,d\tau\right\}=\frac{X(s)}s ; \mathcal L\{tx(t)\}=-\frac{dX}{ds} ; \mathcal L\{x*y\}=XY
Initial and final values|x(0^+)=\lim_{s\to\infty}sX(s) ; x(\infty)=\lim_{s\to0}sX(s)
!For the rational final-value theorem, all poles of $sX(s)$ must lie strictly in the left half-plane.
#Circuits and resonance
Kirchhoff and Ohm|\sum_{\rm node}I_k=0 ; \sum_{\rm loop}V_k=0 ; V=IR
Energy storage|i_C=C\frac{dv_C}{dt} ; W_C=\frac12Cv_C^2 ; v_L=L\frac{di_L}{dt} ; W_L=\frac12Li_L^2
Combinations|Z_{\rm series}=\sum Z_k ; Y_{\rm parallel}=\sum\frac1{Z_k} ; V_o=V_i\frac{Z_2}{Z_1+Z_2}
First order|x(t)=x(\infty)+[x(0^+)-x(\infty)]e^{-t/\tau} ; \tau_{RC}=R_{\rm th}C ; \tau_{RL}=\frac L{R_{\rm th}}
Series RLC|\omega_0=\frac1{\sqrt{LC}} ; f_0=\frac{\omega_0}{2\pi} ; Q=\frac{\omega_0L}R=\frac1{\omega_0CR} ; \Delta\omega=\frac{\omega_0}Q
Thévenin and Norton|V_{\rm th}=V_{\rm oc} ; I_N=I_{\rm sc} ; Z_N=Z_{\rm th}=\frac{V_{\rm oc}}{I_{\rm sc}}
#Decibels and thermal noise
Equal impedances|L_{\rm dB}=10\log_{10}\frac{P_2}{P_1}=20\log_{10}\left|\frac{V_2}{V_1}\right| ; P_{\rm dBm}=10\log_{10}\frac P{1\,\mathrm{mW}}=P_{\rm dBW}+30
Johnson noise|v_{n,\rm rms}=\sqrt{4k_BTRB} ; N=k_BTB ; F=\frac{\mathrm{SNR}_{\rm in}}{\mathrm{SNR}_{\rm out}}
Noise and Friis|\mathrm{NF}=10\log_{10}F ; F=F_1+\frac{F_2-1}{G_1}+\frac{F_3-1}{G_1G_2}+\cdots
#Constants and prefixes
|e=1.602\,176\,634\times10^{-19}\,\mathrm C ; k_B=1.380\,649\times10^{-23}\,\mathrm{J/K} ; h=6.626\,070\,15\times10^{-34}\,\mathrm{J\,s}
|1\,\mathrm{eV}=1.602\,176\,634\times10^{-19}\,\mathrm J ; 20^\circ\mathrm C=293.15\,\mathrm K ; T_{\rm room}\simeq290\text{--}300\,\mathrm K
!SI prefixes in steps of $10^3$ from $10^{-12}$ to $10^{12}$ are p, n, $\mu$, m, unity, k, M, G and T.
"""
tex=r"""\documentclass{article}
\usepackage{amsmath,amssymb,graphicx,xcolor,geometry}
\geometry{a4paper,margin=13mm}
\pagestyle{empty}\parindent=0pt
\definecolor{blueink}{HTML}{135B71}
\definecolor{ink}{HTML}{122A40}
\newbox\rowbox\newbox\pagebox
\newcommand{\row}[2]{\setbox\rowbox=\hbox{\strut$\displaystyle #2$}
\hbox to\hsize{\ifx\relax#1\relax\hfil\else\makebox[114pt][l]{\color{blueink}\small #1}\fi
\ifdim\wd\rowbox>\linewidth\typeout{WIDE \the\wd\rowbox}\resizebox{\linewidth}{!}{\box\rowbox}\else\box\rowbox\fi\hfil}}
\begin{document}\color{ink}
"""
for i,part in enumerate(src.strip().split('@')[1:],1):
    title,*lines=part.strip().splitlines()
    w=[408,425,453,425,490,480,460,515][i-1]
    tex+=r'\vbox to\textheight{\hbox to\textwidth{\small\color{blueink} ENGINEERING QUICK REFERENCE\hfil SI UNITS \quad / \quad '+str(i)+r' OF 8}\vskip 6pt{\LARGE\bfseries '+title+r'\par}\vskip 9pt'+'\n'
    tex+=r'\setbox\pagebox=\vbox{\hsize='+str(w)+r'pt\offinterlineskip'+'\n'
    for l in lines:
        if l.startswith('#'):
            tex+=r'\vskip 5pt\hbox{\color{blueink}\large\bfseries '+l[1:]+r'}\vskip 3pt\hrule height .35pt\vskip 2pt'
        elif l.startswith('!'):
            tex+=r'\vbox{\normalbaselines\small\itshape '+l[1:]+r'\par}'
        else:
            a,b=l.split('|',1)
            tex+=r'\linewidth='+str(w-114 if a else w)+r'pt\row{'+a+'}{'+b.replace(' ; ',r'\qquad ')+'}'
        tex+='\\vskip '+str([7.5,7,4.7,5.2,4.25,4,4.9,4.45][i-1])+'pt\n'
    tex+=r'}\typeout{HEIGHT '+str(i)+r' \the\ht\pagebox}\hbox to\textwidth{\hfil\resizebox{\textwidth}{!}{\box\pagebox}\hfil}\vss}\newpage'+'\n'
Path('Classic.tex').write_text(tex+r'\end{document}',encoding='utf8')


