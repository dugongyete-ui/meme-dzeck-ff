"""Library preset efek meme untuk ffmpeg.

Setiap fungsi mengembalikan potongan filter video (string) yang bisa
digabung dengan koma ke rantai filter segmen gameplay 1280x960/960x720.
Waktu `t0` adalah detik di dalam segmen (output time), bukan waktu sumber.
Daftar target lengkap: DAFTAR-EFEK-TARGET.md
"""

# ---------- Flash & Light ----------
def flash(color="white", t0=0.0, peak=0.72):
    """Flash blitz: meledak lalu meluruh 0,15 dtk (3 tingkat alpha)."""
    steps = [(0.00, peak), (0.05, peak * 0.62), (0.10, peak * 0.30)]
    return ",".join(
        f"drawbox=x=0:y=0:w=iw:h=ih:color={color}@{a:.2f}:t=fill:"
        f"enable='between(t,{t0+dt:.2f},{t0+dt+0.05:.2f})'" for dt, a in steps)

def red_flash_smooth(t0=0.0):
    """Layar merah naik-turun halus 0,35 dtk (kena hit)."""
    return ",".join(
        f"drawbox=x=0:y=0:w=iw:h=ih:color=red@{a}:t=fill:"
        f"enable='between(t,{t0+i*0.07:.2f},{t0+(i+1)*0.07:.2f})'"
        for i, a in enumerate([0.10, 0.20, 0.30, 0.20, 0.10]))

def strobe(t0=0.0, dur=0.6, color="white"):
    return (f"drawbox=x=0:y=0:w=iw:h=ih:color={color}@0.55:t=fill:"
            f"enable='between(t,{t0},{t0+dur})*lt(mod(t*10,1),0.5)'")

def exposure_flicker(t0=0.0, dur=0.8):
    return f"eq=brightness='0.18*sin(t*55)*between(t,{t0},{t0+dur})':eval=frame"

def vignette(angle="PI/4.2"):
    return f"vignette=angle={angle}"

def border_flash(t0=0.0, color="white"):
    return (f"drawbox=x=0:y=0:w=iw:h=ih:color={color}@0.9:t=26:"
            f"enable='between(t,{t0},{t0+0.16})'")

# ---------- Camera ----------
def shake_burst(times, amp_x=17, amp_y=12, decay=7):
    """Crop goyang hanya di momen t0, amplitudo meluruh eksponensial.
    Pasang pada sumber 960x720 sebelum scale ke 1280x960."""
    xs = "+".join(f"{amp_x}*sin((t-{t0})*75)*exp(-{decay}*max(t-{t0},0))*gt(t,{t0})" for t0 in times)
    ys = "+".join(f"{amp_y}*cos((t-{t0})*63)*exp(-{decay}*max(t-{t0},0))*gt(t,{t0})" for t0 in times)
    return f"crop=880:660:x='40+{xs}':y='30+{ys}',scale=1280:960"

def bass_shake(times):
    return shake_burst(times, amp_x=22, amp_y=16, decay=5)

def zoom_punch(amount=0.55, dur=0.35, w=1280, h=960):
    p = f"min(in_time/{dur},1)"
    return (f"zoompan=z='1+{amount}*({p}*{p}*(3-2*{p}))'"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps=30")

def crash_zoom(t0=0.5, amount=0.9, w=960, h=720):
    return (f"zoompan=z='1+{amount}*exp(-pow((in_time-{t0})/0.14,2))'"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps=30")

def whip_blur(t0=0.5, dur=0.3):
    return f"boxblur=10:2:enable='between(t,{t0},{t0+dur})'"

def spin(t0=0.5, dur=0.5):
    return (f"rotate=a='6.283*(min(max((t-{t0})/{dur},0),1))':ow=iw:oh=ih:c=black:"
            f"enable='between(t,{t0},{t0+dur})'")

def rotate_warp(t0=0.5):
    return f"rotate=a='0.05*sin((t-{t0})*22)*exp(-6*max(t-{t0},0))*gt(t,{t0})':ow=iw:oh=ih:c=black"

# ---------- Comedy / Cartoon ----------
def squash(times, base_w=1450, base_h=1088, out_w=1280, out_h=960):
    sx = "+".join(f"0.10*exp(-9*max(t-{t0},0))*sin(28*(t-{t0}))*gt(t,{t0})" for t0 in times)
    sy = "+".join(f"0.13*exp(-9*max(t-{t0},0))*sin(28*(t-{t0}))*gt(t,{t0})" for t0 in times)
    return f"scale=w='{base_w}*(1+{sx})':h='{base_h}*(1-{sy})':eval=frame,crop={out_w}:{out_h}"

def deep_fried():
    return "eq=saturation=2.6:contrast=1.45:brightness=0.06,noise=alls=28:allf=t,unsharp=5:5:1.6"

def low_quality():
    return "scale=320:240,scale=1280:960:flags=neighbor,eq=saturation=1.5"

# ---------- Glitch & Digital ----------
def rgb_split(t0=0.5, dur=0.4, shift=14):
    return f"rgbashift=rh={shift}:bh=-{shift}:enable='between(t,{t0},{t0+dur})'"

def glitch_shake(t0=0.5, dur=0.4):
    return (f"crop=iw-40:ih-30:x='20+16*sin(t*95)*between(t,{t0},{t0+dur})'"
            f":y='15+7*cos(t*80)*between(t,{t0},{t0+dur})',"
            f"hue=h='35*sin(t*70)*between(t,{t0},{t0+dur})'")

def pixelate(t0=0.5, dur=0.6, w=1280, h=960):
    # scale tidak mendukung timeline; pixelate berlaku sepanjang segmen,
    # potong segmennya pendek bila hanya untuk momen singkat.
    return f"scale=160:120,scale={w}:{h}:flags=neighbor"

def scanline_noise():
    return "noise=alls=18:allf=t,drawgrid=w=iw:h=4:t=1:c=black@0.25"

def static_noise(t0=0.5, dur=0.4):
    return f"noise=alls=90:allf=t:enable='between(t,{t0},{t0+dur})'"

# ---------- Distortion ----------
def fisheye():
    return "lenscorrection=cx=0.5:cy=0.5:k1=-0.35:k2=0.12"

def ripple():
    return ("geq=r='p(X+9*sin(Y/16+N/4),Y)':g='p(X+9*sin(Y/16+N/4),Y)'"
            ":b='p(X+9*sin(Y/16+N/4),Y)'")

def mirror_kaleidoscope():
    return "crop=iw/2:ih:0:0,split[a][b];[b]hflip[c];[a][c]hstack"

def negative_flash(t0=0.5, dur=0.18):
    return f"negate=enable='between(t,{t0},{t0+dur})'"

def grayscale_flash(t0=0.5, dur=0.3):
    return f"hue=s=0:enable='between(t,{t0},{t0+dur})'"

def thermal():
    return "format=gray,pseudocolor=preset=turbo"

def night_vision():
    return "format=gray,colorchannelmixer=rr=0:rg=0:rb=0:gr=0.4:gg=1:gb=0.4:br=0:bg=0:bb=0,noise=alls=14:allf=t"

# ---------- Speed & Motion ----------
def echo_trail(frames=5):
    return f"tmix=frames={frames}:weights='1 1 1 1 1'"

def stutter(fps=8):
    return f"fps={fps},fps=30"

def black_bars(bar=90):
    return (f"drawbox=x=0:y=0:w=iw:h={bar}:color=black:t=fill,"
            f"drawbox=x=0:y=ih-{bar}:w=iw:h={bar}:color=black:t=fill")

def film_grain():
    return "noise=alls=10:allf=t,eq=saturation=0.85:contrast=1.08"

# ---------- Typography ----------
def slam_text(text, t0=0.5, font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size=84):
    p = f"min(max((t-{t0})/0.22,0),1)"
    ease = f"({p}*{p}*(3-2*{p}))"
    return (f"drawtext=fontfile={font}:text='{text}':fontsize='{size}*(1.7-0.7*{ease})'"
            f":fontcolor=white:borderw=6:bordercolor=black"
            f":x=(w-text_w)/2:y=(h-text_h)/2+5*cos(t*43)"
            f":enable='between(t,{t0},{t0+1.6})'")

# ---------- Audio-reactive (timestamp manual dari SFX/beat) ----------
def beat_flash(beat_times, color="white"):
    return ",".join(flash(color, t0, peak=0.45) for t0 in beat_times)

def vine_boom_impact(t0=0.5):
    """Flash + border + exposure spike; pasangkan SFX vine-boom di t0."""
    return ",".join([flash("white", t0), border_flash(t0), exposure_flicker(t0, 0.3)])
