from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, FrameBreak, KeepTogether
)
from pathlib import Path

OUT = Path(__file__).with_name("Engineering-Equations-A4.pdf")
FONT_DIR = Path(r"C:\Windows\Fonts")
pdfmetrics.registerFont(TTFont("DVS", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVS-B", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVS-M", str(FONT_DIR / "DejaVuSansMono.ttf")))

W, H = A4
NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#1F6F8B")
CYAN = colors.HexColor("#DCEFF4")
PALE = colors.HexColor("#F4F7F9")
INK = colors.HexColor("#17212B")
MUTED = colors.HexColor("#566573")
RULE = colors.HexColor("#A9BBC6")
ACCENT = colors.HexColor("#B24A3B")

styles = getSampleStyleSheet()
TITLE = ParagraphStyle("title", fontName="DVS-B", fontSize=20, leading=23, textColor=NAVY, spaceAfter=4)
SUBTITLE = ParagraphStyle("subtitle", fontName="DVS", fontSize=9.3, leading=12, textColor=MUTED, spaceAfter=0)
H1 = ParagraphStyle("h1", fontName="DVS-B", fontSize=12.0, leading=14.5, textColor=colors.white,
                    backColor=BLUE, borderPadding=(4,5,4,5), spaceBefore=7, spaceAfter=5)
H2 = ParagraphStyle("h2", fontName="DVS-B", fontSize=10.8, leading=13.4, textColor=NAVY, spaceBefore=7, spaceAfter=3)
BODY = ParagraphStyle("body", fontName="DVS", fontSize=10.0, leading=14.2, textColor=INK, spaceAfter=3.2)
EQ = ParagraphStyle("eq", fontName="DVS", fontSize=10.5, leading=15.7, textColor=INK, leftIndent=4, spaceAfter=3.8)
SMALL = ParagraphStyle("small", fontName="DVS", fontSize=8.8, leading=11.8, textColor=INK)
NOTE = ParagraphStyle("note", fontName="DVS", fontSize=8.8, leading=12.2, textColor=MUTED, backColor=PALE,
                      borderColor=RULE, borderWidth=.45, borderPadding=4, spaceBefore=4, spaceAfter=4)

def P(text, style=BODY):
    return Paragraph(text, style)

def E(text):
    return Paragraph(text, EQ)

def section(title, items):
    return [P(title, H1)] + items

def sub(title, items):
    return [P(title, H2)] + items

def tbl(rows, widths=None, header=True, font=5.65):
    t = Table([[P(str(x), SMALL) for x in r] for r in rows], colWidths=widths, repeatRows=1 if header else 0, hAlign='LEFT')
    cmds = [
        ('VALIGN',(0,0),(-1,-1),'TOP'), ('GRID',(0,0),(-1,-1),.25,RULE),
        ('LEFTPADDING',(0,0),(-1,-1),3.2), ('RIGHTPADDING',(0,0),(-1,-1),3.2),
        ('TOPPADDING',(0,0),(-1,-1),3.7), ('BOTTOMPADDING',(0,0),(-1,-1),3.7),
    ]
    if header:
        cmds += [('BACKGROUND',(0,0),(-1,0),CYAN), ('FONTNAME',(0,0),(-1,0),'DVS-B')]
    for i in range(1 if header else 0, len(rows)):
        if i % 2 == 0: cmds.append(('BACKGROUND',(0,i),(-1,i),PALE))
    t.setStyle(TableStyle(cmds))
    t.rows=rows; t.widths=widths
    return t

def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE); canvas.setLineWidth(.45)
    canvas.line(12*mm, H-11*mm, W-12*mm, H-11*mm)
    canvas.setFont('DVS-B', 8); canvas.setFillColor(NAVY)
    canvas.drawString(12*mm, H-8.2*mm, "ENGINEERING QUICK REFERENCE")
    canvas.setFont('DVS', 7.5); canvas.setFillColor(MUTED)
    canvas.drawRightString(W-12*mm, H-8.2*mm, "EM • MATH • SIGNALS • CIRCUITS")
    canvas.line(12*mm, 10*mm, W-12*mm, 10*mm)
    canvas.drawString(12*mm, 6.8*mm, "SI units unless noted • RMS phasors unless noted")
    canvas.drawRightString(W-12*mm, 6.8*mm, f"{doc.page} / 8")
    canvas.restoreState()

margin = 12*mm; gutter = 6*mm; top = 14*mm; bottom = 13*mm
fw = (W - 2*margin - gutter)/2
title_h = 25*mm
content_top = H - top - title_h - 2*mm
content_h = content_top - bottom
pages=[]
def page(title, subtitle):
    global story
    story=[]
    pages.append((title,subtitle,story))

# PAGE 1
page("1. Electromagnetic fields & Maxwell equations", "Field quantities, sources, fluxes and the four laws in differential and integral form")
story += section("Field quantities and material parameters", [
    tbl([
        ["Symbol", "Name", "SI unit / meaning"],
        ["E", "electric field intensity", "V/m = N/C; force per charge, F = qE"],
        ["D", "electric displacement / flux density", "C/m²; free-charge bookkeeping, ∮D·dA = Q<sub>free</sub>"],
        ["H", "magnetic field intensity", "A/m; free-current bookkeeping"],
        ["B", "magnetic flux density", "T = Wb/m²; magnetic force qv×B"],
        ["ρ<sub>v</sub>", "volume charge density", "C/m³"],
        ["ρ<sub>s</sub> or σ<sub>s</sub>", "surface charge density", "C/m² (do not confuse with conductivity σ)"],
        ["J", "current density", "A/m²; I = ∫J·dA"],
        ["P", "polarization", "C/m²; electric dipole moment per volume"],
        ["M", "magnetization", "A/m; magnetic dipole moment per volume"],
        ["ε", "permittivity", "F/m; ε = ε₀ε<sub>r</sub>"],
        ["μ", "permeability", "H/m; μ = μ₀μ<sub>r</sub>"],
        ["σ", "conductivity", "S/m; J<sub>c</sub> = σE"],
    ], [17*mm, 31*mm, 42*mm]),
])
story += sub("Constants and force laws", [
    E("ε₀ = 8.854 187 8128×10<super>-12</super> F/m   •   μ₀ ≈ 1.256 637 062×10<super>-6</super> H/m"),
    E("c₀ = 1/√(μ₀ε₀) = 299 792 458 m/s   •   η₀ = √(μ₀/ε₀) ≈ 376.73 Ω"),
    E("Lorentz force:  F = q(E + v×B)   •   force density: f = ρ<sub>v</sub>E + J×B"),
])
story.append(None)
story += section("Maxwell equations - differential form", [
    tbl([
        ["Law", "Equation", "Interpretation"],
        ["Gauss (electric)", "∇·D = ρ<sub>free</sub>", "free charge is the source/sink of D"],
        ["Gauss (magnetic)", "∇·B = 0", "no magnetic monopoles; B lines close"],
        ["Faraday", "∇×E = -∂B/∂t", "changing B creates circulating E"],
        ["Ampère-Maxwell", "∇×H = J<sub>free</sub> + ∂D/∂t", "conduction + displacement current create H"],
    ], [30*mm, 27*mm, 33*mm]),
    P("Charge continuity follows: <b>∇·J + ∂ρ/∂t = 0</b>. In steady DC, ∇·J = 0.", NOTE)
])
story += section("Maxwell equations - integral form", [
    E("∮<sub>S</sub> D·dA = Q<sub>free,encl</sub>   •   ∮<sub>S</sub> B·dA = 0"),
    E("∮<sub>C</sub> E·dl = - d/dt ∫<sub>S</sub> B·dA = -dΦ<sub>B</sub>/dt"),
    E("∮<sub>C</sub> H·dl = ∫<sub>S</sub> J<sub>free</sub>·dA + d/dt ∫<sub>S</sub> D·dA"),
    P("Orientation: positive line direction and surface normal obey the right-hand rule. Closed surface: ∮; closed contour: ∮.", NOTE),
])
story += sub("Flux, potentials and useful definitions", [
    E("Φ<sub>E</sub> = ∫E·dA  [V·m]   •   Ψ = ∫D·dA  [C]   •   Φ<sub>B</sub> = ∫B·dA  [Wb]"),
    E("B = ∇×A   •   E = -∇φ - ∂A/∂t   •   electrostatics: E = -∇φ"),
    E("V<sub>ab</sub> = φ(a)-φ(b) = -∫<sub>b</sub><super>a</super> E·dl   •   W = qV"),
])


# PAGE 2
page("2. Materials, electrostatics & boundaries", "Polarization and magnetization context; Poisson/Laplace equations; interface conditions")
story += section("Constitutive relations", [
    E("D = ε₀E + P   •   P = ε₀χ<sub>e</sub>E   ⇒   D = εE,  ε = ε₀(1+χ<sub>e</sub>) = ε₀ε<sub>r</sub>"),
    E("B = μ₀(H + M)   •   M = χ<sub>m</sub>H   ⇒   B = μH,  μ = μ₀(1+χ<sub>m</sub>) = μ₀μ<sub>r</sub>"),
    E("J<sub>c</sub> = σE   •   generalized current: J<sub>total</sub> = σE + ∂D/∂t"),
    P("Linear isotropic materials use scalar ε, μ, σ. Anisotropic media require tensors; dispersive/lossy media use frequency-dependent complex parameters.", NOTE),
])
story += sub("Polarization charge and dielectric response", [
    E("bound volume charge: ρ<sub>b</sub> = -∇·P   •   bound surface charge: σ<sub>b</sub> = P·n̂"),
    E("total charge: ρ = ρ<sub>free</sub> + ρ<sub>b</sub>   •   ∇·E = ρ/ε₀   •   ∇·D = ρ<sub>free</sub>"),
    P("D separates the applied/free charge from material polarization. P is dipole moment per volume; D does not replace E and does not alone determine force.", NOTE),
])
story += section("Electrostatics", [
    E("∇×E = 0  ⇒  E = -∇φ   •   Gauss: ∇·(εE) = ρ<sub>free</sub>"),
    E("Poisson: ∇·(ε∇φ) = -ρ<sub>free</sub>; if ε constant: ∇²φ = -ρ<sub>free</sub>/ε"),
    E("Laplace (charge-free): ∇²φ = 0"),
    E("point charge: E = q/(4πεr²) r̂   •   φ = q/(4πεr)   •   Coulomb: F = q₁q₂/(4πεr²) r̂"),
    E("continuous charge: φ(r) = (1/4πε) ∫ ρ(r′)/|r-r′| dV′"),
])
story.append(None)
story += sub("Capacitance and electric energy", [
    E("C = Q/V   •   parallel plates: C = εA/d   •   series: 1/C<sub>eq</sub>=Σ1/C<sub>k</sub>   •   parallel: C<sub>eq</sub>=ΣC<sub>k</sub>"),
    E("W<sub>e</sub> = ½CV² = Q²/(2C) = ½∫ E·D dV   •   u<sub>e</sub> = ½E·D"),
    E("electrostatic pressure at conductor in dielectric: p = ½εE² (normal to surface)"),
])
story += section("Boundary conditions at interface 1 → 2", [
    tbl([
        ["Component", "General boundary condition", "Special case / note"],
        ["tangential E", "n̂×(E₂-E₁)=0", "electrostatics; φ is continuous"],
        ["normal D", "n̂·(D₂-D₁)=ρ<sub>s,free</sub>", "if no free sheet charge: D<sub>1n</sub>=D<sub>2n</sub>"],
        ["tangential H", "n̂×(H₂-H₁)=J<sub>s,free</sub>", "J<sub>s</sub> in A/m"],
        ["normal B", "n̂·(B₂-B₁)=0", "B normal is continuous"],
    ], [23*mm, 36*mm, 31*mm]),
    P("n̂ points from medium 1 to medium 2. Perfect conductor (static): E = 0 inside, φ constant; E<sub>t</sub>=0 at surface; D<sub>n,out</sub>=ρ<sub>s</sub>; fields meet surface normally.", NOTE),
])
story += sub("Uniqueness and boundary data", [
    P("Dirichlet: specify φ. Neumann: specify ∂φ/∂n (or normal flux); solution is unique up to a constant if only Neumann data are used. Superposition applies to linear media.")
])


# PAGE 3
page("3. Waves, power & transmission lines", "Uniform plane waves, propagation, reflection, energy flow and distributed circuits")
story += section("Sinusoidal steady-state wave relations", [
    E("phasor convention e<super>jωt</super>:  ∇×E = -jωB   •   ∇×H = J + jωD"),
    E("wave equation (source-free): ∇²E - με ∂²E/∂t² = 0   •   v = 1/√(με)"),
    E("lossless: β = ω√(με) = 2π/λ   •   λ = v/f   •   η = √(μ/ε)"),
    E("uniform plane wave: H = (1/η) k̂×E   •   E = -η k̂×H   •   E, H and k̂ are mutually perpendicular"),
    E("lossy medium: γ = α+jβ = √[jωμ(σ+jωε)]   •   η = √[jωμ/(σ+jωε)]"),
    E("good conductor: α≈β≈√(πωμσ);  δ = 1/α = √[2/(ωμσ)]  (skin depth)"),
])
story += sub("Poynting vector and energy", [
    E("instantaneous power density: S = E×H  [W/m²]"),
    E("time-average (peak phasors): ⟨S⟩ = ½ Re{E×H*}; with RMS phasors: Re{E×H*}"),
    E("u = ½(E·D + B·H)  (instantaneous nondispersive energy density)"),
    E("Poynting theorem: ∇·S + ∂u/∂t + J·E = 0"),
])
story.append(None)
story += section("Normal incidence and standing waves", [
    E("field reflection: Γ = (η₂-η₁)/(η₂+η₁)   •   E transmission: τ = 1+Γ = 2η₂/(η₁+η₂)"),
    E("power reflection R = |Γ|²   •   lossless power transmission T = (η₁/η₂)|τ|² = 1-R"),
    E("VSWR = (1+|Γ|)/(1-|Γ|)   •   |Γ| = (VSWR-1)/(VSWR+1)"),
])
story += section("Transmission-line essentials", [
    E("telegrapher: ∂V/∂z = -RI - L∂I/∂t   •   ∂I/∂z = -GV - C∂V/∂t"),
    E("γ = √[(R+jωL)(G+jωC)]   •   Z₀ = √[(R+jωL)/(G+jωC)]"),
    E("lossless: Z₀=√(L/C),  v<sub>p</sub>=1/√(LC),  β=ω√(LC)"),
    E("Γ<sub>L</sub> = (Z<sub>L</sub>-Z₀)/(Z<sub>L</sub>+Z₀)   •   Γ(z)=Γ<sub>L</sub>e<super>2γz</super> for z measured toward load with load at 0"),
    E("Z<sub>in</sub> = Z₀ (Z<sub>L</sub>+Z₀ tanh γℓ)/(Z₀+Z<sub>L</sub> tanh γℓ)"),
    E("lossless: Z<sub>in</sub> = Z₀ (Z<sub>L</sub>+jZ₀tan βℓ)/(Z₀+jZ<sub>L</sub>tan βℓ)"),
])
story += sub("Special lengths and matching", [
    E("quarter wave (ℓ=λ/4): Z<sub>in</sub>=Z₀²/Z<sub>L</sub>   •   match real Z<sub>L</sub> with Z₀=√(Z<sub>S</sub>Z<sub>L</sub>)"),
    E("half wave (ℓ=λ/2): Z<sub>in</sub>=Z<sub>L</sub>   •   shorted stub: Z<sub>in</sub>=jZ₀tan βℓ"),
    E("open stub: Z<sub>in</sub>=-jZ₀cot βℓ   •   matched line: Z<sub>L</sub>=Z₀ ⇒ Γ=0"),
])
story += section("Wave checklist", [
    tbl([
        ["Quantity", "Lossless medium", "Direction / unit"],
        ["phase velocity", "v<sub>p</sub>=ω/β=1/√(με)", "m/s"],
        ["group velocity", "v<sub>g</sub>=dω/dβ", "envelope/information velocity"],
        ["wave impedance", "η=|E|/|H|=√(μ/ε)", "Ω"],
        ["intensity", "⟨S⟩=E<sub>rms</sub>²/η=ηH<sub>rms</sub>²", "W/m² along k̂"],
    ], [24*mm, 35*mm, 31*mm]),
])


# PAGE 4
page("4. Vector calculus in Cartesian coordinates", "Operators, physical meaning, integral theorems and identities; x,y,z coordinates")
story += section("Core operators", [
    tbl([
        ["Operator", "Cartesian formula", "Physical meaning"],
        ["gradient", "∇f = x̂∂f/∂x + ŷ∂f/∂y + ẑ∂f/∂z", "steepest-increase direction; magnitude = max slope"],
        ["divergence", "∇·A = ∂A<sub>x</sub>/∂x+∂A<sub>y</sub>/∂y+∂A<sub>z</sub>/∂z", "local outward flux density; source (+), sink (-)"],
        ["curl", "∇×A = x̂(∂A<sub>z</sub>/∂y-∂A<sub>y</sub>/∂z)+ŷ(∂A<sub>x</sub>/∂z-∂A<sub>z</sub>/∂x)+ẑ(∂A<sub>y</sub>/∂x-∂A<sub>x</sub>/∂y)", "local circulation / twice rigid-body angular velocity"],
        ["scalar Laplacian", "∇²f = ∂²f/∂x²+∂²f/∂y²+∂²f/∂z²", "curvature; divergence of gradient"],
        ["directional derivative", "D<sub>u</sub>f = û·∇f", "rate of change along unit direction û"],
    ], [24*mm, 41*mm, 25*mm]),
])
story += sub("Curl determinant mnemonic", [
    E("∇×A = | x̂  ŷ  ẑ ;  ∂/∂x  ∂/∂y  ∂/∂z ;  A<sub>x</sub>  A<sub>y</sub>  A<sub>z</sub> |"),
    P("Expand across the first row with alternating signs. This mnemonic is convenient; the component formula above is the definition in Cartesian coordinates.", NOTE),
])
story.append(None)
story += section("Integral theorems", [
    E("Fundamental theorem for line integrals: ∫<sub>a</sub><super>b</super> ∇f·dl = f(b)-f(a)"),
    E("Divergence (Gauss): ∫<sub>V</sub> ∇·A dV = ∮<sub>∂V</sub> A·n̂ dS"),
    E("Stokes: ∫<sub>S</sub> (∇×A)·n̂ dS = ∮<sub>∂S</sub> A·dl"),
    P("Gauss converts volume divergence to closed-surface flux. Stokes converts surface curl to boundary circulation. Boundary orientation follows the right-hand rule.", NOTE),
])
story += section("High-value identities", [
    E("∇×(∇f)=0   •   ∇·(∇×A)=0   •   ∇²f=∇·∇f"),
    E("∇·(fA)=f∇·A + A·∇f   •   ∇×(fA)=f∇×A + ∇f×A"),
    E("∇·(A×B)=B·(∇×A)-A·(∇×B)"),
    E("∇×(A×B)=A(∇·B)-B(∇·A)+(B·∇)A-(A·∇)B"),
    E("∇×(∇×A)=∇(∇·A)-∇²A"),
    E("∇(A·B)=(A·∇)B+(B·∇)A+A×(∇×B)+B×(∇×A)"),
])
story += sub("Dot/cross products and differentials", [
    E("A·B=A<sub>x</sub>B<sub>x</sub>+A<sub>y</sub>B<sub>y</sub>+A<sub>z</sub>B<sub>z</sub>=|A||B|cosθ"),
    E("A×B = determinant[x̂,ŷ,ẑ; A<sub>x</sub>,A<sub>y</sub>,A<sub>z</sub>; B<sub>x</sub>,B<sub>y</sub>,B<sub>z</sub>]"),
    E("dl=x̂dx+ŷdy+ẑdz   •   dV=dx dy dz   •   dA<sub>x</sub>=x̂ dy dz (cyclic)"),
])
story += section("Interpretation shortcuts", [
    tbl([
        ["Condition", "Consequence (simply connected region)"],
        ["∇×A=0", "A is conservative: A=∇f; closed-loop integral is zero"],
        ["∇·A=0", "A is solenoidal: A=∇×B locally; net closed-surface flux is zero"],
        ["∇²f=0", "f is harmonic; no interior maxima/minima unless constant"],
    ], [27*mm, 63*mm]),
])


# PAGE 5
page("5. Derivatives & integrals", "Common rules, standard forms, multivariable calculus and differential equations")
story += section("Derivative rules", [
    tbl([
        ["Rule", "Formula"],
        ["linearity", "d(af+bg)/dx = af′+bg′"],
        ["product", "(fg)′ = f′g+fg′"],
        ["quotient", "(f/g)′ = (f′g-fg′)/g²"],
        ["chain", "d f(g(x))/dx = f′(g(x))g′(x)"],
        ["inverse", "(f<super>-1</super>)′(y)=1/f′(x), y=f(x)"],
        ["implicit", "F(x,y)=0 ⇒ dy/dx = -F<sub>x</sub>/F<sub>y</sub>"],
        ["Leibniz", "d/dx ∫<sub>a(x)</sub><super>b(x)</super>f(x,t)dt = f(x,b)b′-f(x,a)a′+∫<sub>a</sub><super>b</super>∂f/∂x dt"],
    ], [26*mm, 64*mm]),
])
story += sub("Common derivatives", [
    E("d(x<super>n</super>)/dx=nx<super>n-1</super>   •   d(e<super>ax</super>)/dx=ae<super>ax</super>   •   d(a<super>x</super>)/dx=a<super>x</super>ln a"),
    E("d(ln x)/dx=1/x   •   d(log<sub>a</sub>x)/dx=1/(x ln a)"),
    E("d(sin ax)/dx=a cos ax   •   d(cos ax)/dx=-a sin ax   •   d(tan x)/dx=sec²x"),
    E("d(arcsin x)/dx=1/√(1-x²)   •   d(arctan x)/dx=1/(1+x²)"),
])
story += section("Integration rules and standard forms", [
    E("Fundamental theorem: ∫<sub>a</sub><super>b</super> f(x)dx = F(b)-F(a), where F′=f"),
    E("substitution: ∫f(g(x))g′(x)dx = ∫f(u)du"),
    E("parts: ∫u dv = uv - ∫v du"),
    E("∫x<super>n</super>dx=x<super>n+1</super>/(n+1)+C (n≠-1)   •   ∫dx/x=ln|x|+C"),
    E("∫e<super>ax</super>dx=e<super>ax</super>/a+C   •   ∫sin(ax)dx=-cos(ax)/a+C   •   ∫cos(ax)dx=sin(ax)/a+C"),
    E("∫dx/(x²+a²)=arctan(x/a)/a+C   •   ∫dx/√(a²-x²)=arcsin(x/a)+C"),
    E("∫<sub>-∞</sub><super>∞</super>e<super>-ax²</super>dx=√(π/a), a&gt;0   •   ∫<sub>0</sub><super>∞</super>x<super>n</super>e<super>-ax</super>dx=n!/a<super>n+1</super>"),
])
story.append(None)
story += sub("Useful trig and symmetry", [
    E("sin²x=(1-cos2x)/2   •   cos²x=(1+cos2x)/2   •   sin x cos x=½sin2x"),
    E("even f: ∫<sub>-a</sub><super>a</super>f dx=2∫<sub>0</sub><super>a</super>f dx   •   odd f: ∫<sub>-a</sub><super>a</super>f dx=0"),
])
story += section("Multivariable calculus", [
    E("total differential: df = f<sub>x</sub>dx + f<sub>y</sub>dy + f<sub>z</sub>dz"),
    E("chain rule: dz/dt = (∂z/∂x)(dx/dt)+(∂z/∂y)(dy/dt)"),
    E("double integral transform: ∬<sub>R</sub> f(x,y)dxdy = ∬<sub>S</sub> f(x(u,v),y(u,v)) |∂(x,y)/∂(u,v)| dudv"),
    E("polar: x=r cosθ, y=r sinθ, dA=r dr dθ   •   cylindrical dV=r dr dθ dz"),
    E("spherical: dV=r²sinθ dr dθ dφ;  dA on sphere=r²sinθ dθ dφ"),
])
story += section("ODE quick forms", [
    E("first-order linear: y′+p(x)y=q(x); IF = e<super>∫pdx</super>; y=IF<super>-1</super>[∫IF·q dx+C]"),
    E("constant coefficients: ay″+by′+cy=0 ⇒ ar²+br+c=0"),
    E("roots r₁,r₂: y=C₁e<super>r₁x</super>+C₂e<super>r₂x</super>; repeated r: y=(C₁+C₂x)e<super>rx</super>"),
    E("r=α±jβ: y=e<super>αx</super>(C₁cosβx+C₂sinβx)"),
])


# PAGE 6
page("6. Series, complex numbers & phasors", "Approximations, convergence, Euler relations and sinusoidal circuit representation")
story += section("Sequences and series", [
    E("arithmetic: a<sub>n</sub>=a₁+(n-1)d   •   Σ<sub>k=1</sub><super>n</super>a<sub>k</sub>=n(a₁+a<sub>n</sub>)/2"),
    E("geometric: Σ<sub>k=0</sub><super>n</super>ar<super>k</super>=a(1-r<super>n+1</super>)/(1-r);  Σ<sub>k=0</sub><super>∞</super>ar<super>k</super>=a/(1-r), |r|&lt;1"),
    E("p-series Σ1/n<super>p</super> converges iff p&gt;1   •   harmonic Σ1/n diverges"),
])
story += sub("Convergence tests", [
    tbl([
        ["Test", "Criterion"],
        ["nth term", "if Σa<sub>n</sub> converges, then a<sub>n</sub>→0 (converse false)"],
        ["ratio", "L=lim|a<sub>n+1</sub>/a<sub>n</sub>|: L&lt;1 converge; L&gt;1 diverge"],
        ["root", "L=limsup |a<sub>n</sub>|<super>1/n</super>: L&lt;1 converge; L&gt;1 diverge"],
        ["alternating", "decreasing b<sub>n</sub>→0 ⇒ Σ(-1)<super>n</super>b<sub>n</sub> converges"],
    ], [24*mm, 66*mm]),
])
story += section("Taylor and Maclaurin", [
    E("f(x)=Σ<sub>n=0</sub><super>∞</super> f<super>(n)</super>(a)(x-a)<super>n</super>/n!   •   remainder R<sub>n</sub>=f<super>(n+1)</super>(ξ)(x-a)<super>n+1</super>/(n+1)!"),
    E("e<super>x</super>=1+x+x²/2!+x³/3!+⋯"),
    E("sin x=x-x³/3!+x⁵/5!-⋯   •   cos x=1-x²/2!+x⁴/4!-⋯"),
    E("ln(1+x)=x-x²/2+x³/3-⋯, |x|&lt;1 (x=1 conditional)"),
    E("(1+x)<super>α</super>=1+αx+α(α-1)x²/2!+⋯, |x|&lt;1"),
    P("Small-signal: sin x≈x, cos x≈1-x²/2, e<super>x</super>≈1+x, ln(1+x)≈x for |x|≪1.", NOTE),
])
story.append(None)
story += section("Complex numbers", [
    E("j²=-1   •   z=a+jb=re<super>jθ</super>=r(cosθ+j sinθ)"),
    E("r=|z|=√(a²+b²)   •   θ=arg z=atan2(b,a)   •   z*=a-jb   •   zz*=|z|²"),
    E("Euler: e<super>jθ</super>=cosθ+j sinθ   •   cosθ=(e<super>jθ</super>+e<super>-jθ</super>)/2   •   sinθ=(e<super>jθ</super>-e<super>-jθ</super>)/(2j)"),
    E("multiply: r₁r₂∠(θ₁+θ₂)   •   divide: (r₁/r₂)∠(θ₁-θ₂)   •   z<super>n</super>=r<super>n</super>e<super>jnθ</super>"),
    E("n-th roots: z<super>1/n</super>=r<super>1/n</super>e<super>j(θ+2πk)/n</super>, k=0,…,n-1"),
])
story += section("Phasors and sinusoidal steady state", [
    E("x(t)=X<sub>m</sub>cos(ωt+φ)=Re{X<sub>m</sub>e<super>jφ</super>e<super>jωt</super>}   ↔   X=X<sub>m</sub>∠φ (peak)"),
    E("RMS phasor: X=X<sub>rms</sub>∠φ,  X<sub>rms</sub>=X<sub>m</sub>/√2   •   d/dt ↔ jω   •   ∫dt ↔ 1/(jω)"),
    E("Ohm: V=ZI   •   Z<sub>R</sub>=R   •   Z<sub>L</sub>=jωL   •   Z<sub>C</sub>=1/(jωC)"),
    E("complex power (RMS): S=VI*=P+jQ   •   P=VI cosφ   •   Q=VI sinφ   •   |S|=VI"),
    E("power factor PF=P/|S|=cosφ; lagging = inductive, leading = capacitive"),
])


# PAGE 7
page("7. Fourier series & transforms", "Frequency-domain representations, standard pairs, properties, sampling and spectral interpretation")
story += section("Fourier series - period T₀, ω₀=2π/T₀", [
    E("trigonometric: x(t)=a₀/2 + Σ<sub>n=1</sub><super>∞</super>[a<sub>n</sub>cos(nω₀t)+b<sub>n</sub>sin(nω₀t)]"),
    E("a<sub>n</sub>=(2/T₀)∫<sub>T₀</sub>x(t)cos(nω₀t)dt   •   b<sub>n</sub>=(2/T₀)∫<sub>T₀</sub>x(t)sin(nω₀t)dt"),
    E("complex: x(t)=Σ<sub>k=-∞</sub><super>∞</super>c<sub>k</sub>e<super>jkω₀t</super>   •   c<sub>k</sub>=(1/T₀)∫<sub>T₀</sub>x(t)e<super>-jkω₀t</super>dt"),
    E("Parseval: (1/T₀)∫<sub>T₀</sub>|x(t)|²dt = Σ|c<sub>k</sub>|²"),
    P("Real x: c<sub>-k</sub>=c<sub>k</sub>* (conjugate symmetry). Even x → cosine terms only; odd x → sine terms only.", NOTE),
])
story += section("Continuous-time Fourier transform (angular frequency)", [
    E("X(ω)=∫<sub>-∞</sub><super>∞</super>x(t)e<super>-jωt</super>dt   •   x(t)=(1/2π)∫<sub>-∞</sub><super>∞</super>X(ω)e<super>jωt</super>dω"),
    E("frequency f in Hz: X(f)=∫x(t)e<super>-j2πft</super>dt   •   x(t)=∫X(f)e<super>j2πft</super>df"),
])
story += sub("Standard transform pairs (ω convention)", [
    tbl([
        ["x(t)", "X(ω)"],
        ["δ(t)", "1"],
        ["1", "2πδ(ω)"],
        ["e<super>jω₀t</super>", "2πδ(ω-ω₀)"],
        ["cosω₀t", "π[δ(ω-ω₀)+δ(ω+ω₀)]"],
        ["sinω₀t", "jπ[δ(ω+ω₀)-δ(ω-ω₀)]"],
        ["e<super>-at</super>u(t), a&gt;0", "1/(a+jω)"],
        ["e<super>-a|t|</super>, a&gt;0", "2a/(a²+ω²)"],
        ["rect(t/T)", "T sinc(ωT/2), sinc x=sin x/x"],
        ["tri(t/T)", "T sinc²(ωT/2)"],
        ["Σδ(t-nT<sub>s</sub>)", "(2π/T<sub>s</sub>)Σδ(ω-kω<sub>s</sub>)"],
    ], [42*mm, 48*mm]),
])
story.append(None)
story += section("Properties", [
    tbl([
        ["Operation in time", "Operation in frequency"],
        ["ax(t)+by(t)", "aX(ω)+bY(ω)"],
        ["x(t-t₀)", "e<super>-jωt₀</super>X(ω)"],
        ["e<super>jω₀t</super>x(t)", "X(ω-ω₀)"],
        ["x(at)", "X(ω/a)/|a|"],
        ["x(-t)", "X(-ω)"],
        ["dx/dt", "jωX(ω)"],
        ["t x(t)", "j dX/dω"],
        ["x*y (convolution)", "X(ω)Y(ω)"],
        ["x(t)y(t)", "(1/2π)(X*Y)(ω)"],
        ["x*(t)", "X*(-ω)"],
    ], [42*mm, 48*mm]),
])
story += sub("Energy, LTI systems and sampling", [
    E("Parseval: ∫|x(t)|²dt = (1/2π)∫|X(ω)|²dω"),
    E("LTI: y=x*h  ↔  Y=XH   •   H(ω)=Y(ω)/X(ω)   •   phase delay=-∠H/ω   •   group delay=-d∠H/dω"),
    E("Nyquist: f<sub>s</sub>&gt;2f<sub>max</sub> (bandlimited signal); spectral replicas spaced by f<sub>s</sub>; anti-alias before sampling"),
])


# PAGE 8
page("8. Laplace transforms & engineering essentials", "One-sided Laplace tools, circuits, resonance, decibels, noise and selected SI constants")
story += section("Laplace transform", [
    E("unilateral: X(s)=∫<sub>0⁻</sub><super>∞</super>x(t)e<super>-st</super>dt,  s=σ+jω   •   inverse: x(t)=ℒ<super>-1</super>{X(s)}"),
    E("transfer function (zero initial conditions): H(s)=Y(s)/X(s)   •   poles: denominator roots   •   zeros: numerator roots"),
    P("ROC matters for bilateral transforms. For causal rational systems, ROC lies right of the rightmost pole; BIBO stable causal system requires poles strictly in the left half-plane.", NOTE),
])
story += sub("Common unilateral pairs", [
    tbl([
        ["x(t), t≥0", "X(s)"],
        ["δ(t)", "1"],
        ["1", "1/s"],
        ["t<super>n</super>", "n!/s<super>n+1</super>"],
        ["e<super>at</super>", "1/(s-a)"],
        ["sinωt", "ω/(s²+ω²)"],
        ["cosωt", "s/(s²+ω²)"],
        ["e<super>-at</super>sinωt", "ω/[(s+a)²+ω²]"],
        ["e<super>-at</super>cosωt", "(s+a)/[(s+a)²+ω²]"],
    ], [44*mm, 46*mm]),
])
story += sub("Properties and theorems", [
    E("ℒ{ax+by}=aX+bY   •   ℒ{x(t-a)u(t-a)}=e<super>-as</super>X(s)"),
    E("ℒ{e<super>at</super>x(t)}=X(s-a)   •   ℒ{x(at)}=(1/a)X(s/a), a&gt;0"),
    E("ℒ{x′}=sX-x(0⁻)   •   ℒ{x″}=s²X-sx(0⁻)-x′(0⁻)"),
    E("ℒ{∫<sub>0</sub><super>t</super>x(τ)dτ}=X(s)/s   •   ℒ{t x(t)}=-dX/ds   •   ℒ{x*y}=XY"),
    E("initial value: x(0⁺)=lim<sub>s→∞</sub>sX(s)   •   final value: x(∞)=lim<sub>s→0</sub>sX(s)"),
    P("Final-value theorem requires all poles of sX(s) in the open left half-plane, except possibly a simple pole at s=0.", NOTE),
])
story.append(None)
story += section("Circuit essentials", [
    E("KCL: Σ currents at node = 0   •   KVL: Σ voltages around loop = 0   •   V=IR"),
    E("capacitor: i=C dv/dt, W=½Cv²   •   inductor: v=L di/dt, W=½Li²"),
    E("series: Z add   •   parallel: Y=1/Z add   •   voltage divider V<sub>o</sub>=V<sub>i</sub>Z₂/(Z₁+Z₂)"),
    E("RC/RL first order: x(t)=x(∞)+[x(0⁺)-x(∞)]e<super>-t/τ</super>; τ<sub>RC</sub>=R<sub>th</sub>C, τ<sub>RL</sub>=L/R<sub>th</sub>"),
    E("resonance: ω₀=1/√(LC), f₀=ω₀/(2π)   •   series RLC: Q=ω₀L/R=1/(ω₀CR), Δω=ω₀/Q"),
    E("Thevenin: V<sub>th</sub>=V<sub>oc</sub>, Z<sub>th</sub>=V<sub>oc</sub>/I<sub>sc</sub>   •   Norton: I<sub>N</sub>=I<sub>sc</sub>, Z<sub>N</sub>=Z<sub>th</sub>"),
])
story += section("Decibels and thermal noise", [
    E("power ratio: L<sub>dB</sub>=10log₁₀(P₂/P₁)   •   equal-impedance amplitude ratio: 20log₁₀(V₂/V₁)"),
    E("P[dBm]=10log₁₀(P/1 mW)   •   P[dBW]=10log₁₀(P/1 W)   •   gains/losses add in dB"),
    E("Johnson noise: v<sub>n,rms</sub>=√(4k<sub>B</sub>TRB)   •   available noise power N=k<sub>B</sub>TB"),
    E("noise figure: F=SNR<sub>in</sub>/SNR<sub>out</sub>; NF=10log₁₀F   •   Friis: F=F₁+(F₂-1)/G₁+…"),
])
story += sub("Selected constants and prefixes", [
    tbl([
        ["Constant", "Value", "Prefixes"],
        ["elementary charge e", "1.602 176 634×10<super>-19</super> C", "p 10<super>-12</super>, n 10<super>-9</super>, μ 10<super>-6</super>, m 10<super>-3</super>"],
        ["Boltzmann k<sub>B</sub>", "1.380 649×10<super>-23</super> J/K", "k 10³, M 10⁶, G 10⁹, T 10¹²"],
        ["Planck h", "6.626 070 15×10<super>-34</super> J·s", "room temp ≈ 290-300 K"],
        ["electron volt", "1 eV = 1.602 176 634×10<super>-19</super> J", "20°C ≈ 293.15 K"],
    ], [27*mm, 34*mm, 29*mm]),
])

from reportlab.pdfgen.canvas import Canvas
from types import SimpleNamespace
c=Canvas(str(OUT),pagesize=A4)
c.setTitle("Engineering equations | Fields, mathematics, signals and circuits")
def layout(items,fs):
    SMALL.fontSize=fs*.91
    SMALL.leading=fs*1.32
    result=[]
    for item in items:
        if isinstance(item,Table):
            import re
            limit=min([14]+[(w-7)/pdfmetrics.stringWidth(word,"DVS",1)
                      for row in item.rows for cell,w in zip(row,item.widths)
                      for word in re.findall(r"[A-Za-z]{4,}",re.sub("<.*?>","",cell))])
            SMALL.fontSize=min(fs*.91,limit,11.3)
            SMALL.leading=SMALL.fontSize*1.48
            a=tbl(item.rows,item.widths)
            gap=5
        else:
            st=item.style
            size={H1:min(fs*1.11,12.5),H2:fs,BODY:fs,EQ:fs,NOTE:fs*.9}.get(st,fs)
            st.fontSize=size
            st.leading=size*1.43
            a=P(item.text,st)
            gap=12 if st in (NOTE,H1) else 4
        h=a.wrap(fw,2000)[1]
        result.append((a,h,gap))
    return result,sum(h+g for a,h,g in result)
for n,(title,subtitle,items) in enumerate(pages,1):
    header_footer(c,SimpleNamespace(page=n))
    TITLE.fontSize=min(20,(W-2*margin)/pdfmetrics.stringWidth(title,'DVS-B',1))
    for txt,style,y in [(title,TITLE,H-43),(subtitle,SUBTITLE,H-69)]:
        a=P(txt,style)
        h=a.wrap(W-2*margin,150)[1]
        a.drawOn(c,margin,y-h)
    k=items.index(None)
    cols=[items[:k],items[k+1:]]
    for j,col in enumerate(cols):
        for i in range(135,64,-1):
            rows,total=layout(col,i/10)
            if total<708: break
        assert total<708
        print(n,j,i,total)
        y=H-93
        for a,h,g in rows:
            y-=g/2+h
            a.drawOn(c,margin+j*(fw+gutter),y)
            y-=g/2+min(10,(708-total)/len(rows))
    c.showPage()
c.save()
