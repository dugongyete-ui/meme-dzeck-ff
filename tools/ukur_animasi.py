#!/usr/bin/env python3
"""Ukur parameter animasi video referensi PER FRAME (bukan cuma frekuensi).
  python3 tools/ukur_animasi.py referensi/bgas/*.mp4 referensi/referensi-v3-skorp-mode.mp4
  -> data/animasi_referensi.json + ringkasan tercetak.

Yang diukur (semua pada gambar 320x240, lalu diskalakan ke lebar 1280):
  bekukan   : run frame yang tidak berubah sama sekali (game selalu bergerak -> diam = beku)
  gepeng    : bilah hitam atas+bawah (layar memendek); lama & tinggi
  kilat     : lonjakan terang -> berapa frame sampai meluruh
  goyang    : pergeseran seluruh layar antar frame (phase correlation) -> amplitudo & lama
  stiker    : kotak yang berubah lalu stabil -> LAMA MASUK (frame sampai 90% cocok dengan
              bentuk akhir), TIPE (skala / meluncur arah / pudar), OVERSHOOT, GETAR saat diam
              (posisi kotak per frame), LAMA KELUAR & tipe keluar.
Deteksi otomatis bisa salah (gerak game, teks HUD). Pakai angkanya sebagai rentang, bukan exact.
"""
import sys, json, os, numpy as np, cv2

SW, SH = 320, 240
G = lambda f: cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32)

def runs(mask, minlen):
    out = []; i = 0; n = len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j + 1 < n and mask[j + 1]: j += 1
            if j - i + 1 >= minlen: out.append((i, j - i + 1))
            i = j + 1
        else: i += 1
    return out

def comps(mask, minarea, maxarea):
    m = (mask * 255).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    out = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if minarea <= a <= maxarea: out.append((int(x), int(y), int(w), int(h), int(a)))
    return out

def ukur(path):
    cap = cv2.VideoCapture(path); fps = cap.get(5) or 30
    frames = []
    while True:
        ok, f = cap.read()
        if not ok: break
        frames.append(G(f))
    n = len(frames); F = np.stack(frames); R = {"frame": n, "fps": fps}
    # ---------- bekukan
    d = np.zeros(n); d[1:] = np.abs(F[1:] - F[:-1]).mean(axis=(1, 2))
    R["beku"] = [(a, l) for a, l in runs(d < .45, 4)]
    # ---------- gepeng (bilah hitam atas & bawah)
    row = F.mean(axis=2)                                  # n x SH
    atas = (row[:, :40] < 14).mean(axis=1); bawah = (row[:, -40:] < 14).mean(axis=1)
    bars = atas > .9; bars &= bawah > .9
    R["gepeng"] = [(a, l) for a, l in runs(bars, 4)]
    # ---------- kilat
    br = F.mean(axis=(1, 2)); base = np.median(br)
    fl = np.zeros(n, bool); i = 0
    while i < n:
        if br[i] > base + 55 and br[i] - br[max(0, i - 2)] > 35:
            j = i
            while j + 1 < n and br[j + 1] > base + 12: j += 1
            fl[i:j + 1] = True; i = j + 1
        else: i += 1
    R["kilat"] = [(a, l) for a, l in runs(fl, 1)]
    # ---------- goyang
    dx = np.zeros(n); dy = np.zeros(n)
    for i in range(1, n):
        if d[i] < 25:
            try: (sx, sy), _ = cv2.phaseCorrelate(F[i - 1], F[i]); dx[i], dy[i] = sx, sy
            except Exception: pass
    amp = np.hypot(dx, dy)
    R["goyang"] = [(a, l, float(amp[a:a + l].max())) for a, l in runs(amp > 1.2, 2)]
    # ---------- stiker: masuk
    stik = []
    K = 6; thr_ch, thr_st = 10.0, 4.5
    last_box = None; busy_until = -1
    for t in range(1, n - K - 14):
        if t < busy_until: continue
        ch = np.abs(F[t] - F[t - 1]) > thr_ch
        st = np.ones((SH, SW), bool)
        for i in range(1, K + 1): st &= np.abs(F[t + i] - F[t]) < thr_st
        cand = ch & st
        if cand.sum() < SW * SH * .004 or cand.sum() > SW * SH * .45: continue
        cs = comps(cand, SW * SH * .004, SW * SH * .45)
        if not cs: continue
        x, y, w, h, a = max(cs, key=lambda c: c[4])
        pad = 6; x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(SW, x + w + pad), min(SH, y + h + pad)
        ref = F[t + K]
        # masa stabil: berapa lama kotak ini tetap ada
        life = 0
        for i in range(K + 1, min(n - t, 90)):
            if np.abs(F[t + i, y0:y1, x0:x1] - ref[y0:y1, x0:x1]).mean() < 6: life += 1
            else: break
        if life < 6: continue
        # masuk: bandingkan frame sebelum t dengan bentuk akhir di dalam kotak
        seq = []
        for i in range(max(0, t - 10), t + K + 1):
            dif = np.abs(F[i, y0:y1, x0:x1] - ref[y0:y1, x0:x1])
            cocok = (dif < 14).mean(); seq.append((i, float(dif.mean()), float(cocok)))
        full = seq[-1][2]
        if full < .5: continue
        masuk = 0
        for i, m, c in reversed(seq[:-1]):
            if c >= .9 * full: masuk += 1
            else: break
        # tipe: di frame tengah masuk, piksel yang cocok apakah menumpuk di satu sisi (meluncur) / tengah (skala) / merata (pudar)
        mid = seq[max(0, len(seq) - 1 - masuk // 2)]
        tipe = "pudar"
        tengah = None
        if masuk >= 1:
            i_mid = mid[0]; m_ok = (np.abs(F[i_mid, y0:y1, x0:x1] - ref[y0:y1, x0:x1]) < 14)
            if m_ok.sum() > 20:
                ys, xs = np.nonzero(m_ok); cx, cy = xs.mean() / max(1, x1 - x0), ys.mean() / max(1, y1 - y0)
                cx0, cy0 = .5, .5
                if abs(cx - cx0) > .22 or abs(cy - cy0) > .22:
                    tipe = "kiri" if cx < .35 else "kanan" if cx > .65 else "atas" if cy < .35 else "bawah"
                else: tipe = "skala"
                if mid[1] < 18 and mid[2] < .55 * full: tipe = "pudar"     # bedanya kecil di mana-mana = memudar
                tengah = [round(cx, 2), round(cy, 2)]
        # getar saat diam: posisi kotok per frame dengan template matching
        tmpl = ref[y0:y1, x0:x1].astype(np.float32)
        pos = []
        for i in range(t + K, min(n - 1, t + K + life)):
            sx0, sy0 = max(0, x0 - 10), max(0, y0 - 10); win = F[i, sy0:min(SH, y1 + 10), sx0:min(SW, x1 + 10)]
            r = cv2.matchTemplate(win, tmpl, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
            if mx > .6: pos.append((loc[0] - (x0 - sx0), loc[1] - (y0 - sy0)))
        pos = np.array(pos) if len(pos) > 3 else np.zeros((1, 2))
        jitter = float(np.percentile(np.hypot(pos[:, 0] - np.median(pos[:, 0]), pos[:, 1] - np.median(pos[:, 1])), 90)) if len(pos) > 3 else 0.0
        # keluar: setelah masa stabil, seluruh kotak berubah kuat -> berapa frame sampai 50% berubah & arahnya
        te = t + K + life; keluar = 0; tkel = "tak-terlihat"
        gif = bool(np.abs(F[min(n - 1, t + K + 6), y0:y1, x0:x1] - ref[y0:y1, x0:x1]).mean() > 6)   # isinya bergerak = GIF
        if te + 8 < n and not gif:
            kuat = [np.abs(F[i, y0:y1, x0:x1] - ref[y0:y1, x0:x1]).mean() > 25 for i in range(te, min(n, te + 4))]
            if sum(kuat) >= 2:                                    # memang keluar (bukan noise)
                for i in range(te, min(n, te + 20)):
                    if (np.abs(F[i, y0:y1, x0:x1] - ref[y0:y1, x0:x1]) > 14).mean() < .5: keluar += 1
                    else: break
                im = min(n - 1, te + max(1, keluar // 2)); df = np.abs(F[im, y0:y1, x0:x1] - ref[y0:y1, x0:x1]); ok = df < 14
                if ok.sum() > 20:
                    ys, xs = np.nonzero(ok); fx, fy = xs.mean() / (x1 - x0), ys.mean() / (y1 - y0)
                    if abs(fx - .5) > .25: tkel = "geser"
                    elif abs(fy - .5) > .25: tkel = "jatuh" if fy > .5 else "terbang"
                    elif ok.mean() > .4 and df[~ok].mean() < 28: tkel = "pudar"
                    elif ok.mean() > .4: tkel = "kecil"
                    else: tkel = "potong"
        stik.append(dict(t=t, kotak=[x0, y0, x1 - x0, y1 - y0], masuk=masuk, tipe=tipe, tengah=tengah, diam=life, gif=gif,
                         getar=round(jitter * 4, 1), keluar=keluar, tkel=tkel))   # *4 = ke lebar 1280
        busy_until = t + K + life + keluar + 2
    R["stiker"] = stik
    return R

if __name__ == "__main__":
    out = {}
    for p in sys.argv[1:]:
        if not os.path.exists(p): continue
        r = ukur(p); out[os.path.basename(p)] = r
        print(f"{os.path.basename(p):36s} {r['frame']/r['fps']:5.1f}s beku {len(r['beku']):2d} gepeng {len(r['gepeng']):2d} kilat {len(r['kilat']):2d} goyang {len(r['goyang']):2d} stiker {len(r['stiker']):2d}", flush=True)
    os.makedirs("data", exist_ok=True); json.dump(out, open("data/animasi_referensi.json", "w"), ensure_ascii=False)
    # ---------- ringkasan
    menit = sum(r["frame"] / r["fps"] for r in out.values()) / 60
    beku = [l for r in out.values() for a, l in r["beku"]]
    gep = [l for r in out.values() for a, l in r["gepeng"]]
    kil = [l for r in out.values() for a, l in r["kilat"]]
    goy = [(l, a) for r in out.values() for a, l, a in [(a, l, a) for a, l, a in r["goyang"]]]
    st = [s for r in out.values() for s in r["stiker"]]
    q = lambda v, p: float(np.percentile(v, p)) if len(v) else 0
    print(f"\nTOTAL {menit:.1f} menit dari {len(out)} video")
    print(f"BEKUKAN   : {len(beku)/menit:.1f}/menit | lama frame median {q(beku,50):.0f} p25 {q(beku,25):.0f} p75 {q(beku,75):.0f} p95 {q(beku,95):.0f}")
    print(f"GEPENG    : {len(gep)/menit:.1f}/menit | lama frame median {q(gep,50):.0f} p75 {q(gep,75):.0f} p95 {q(gep,95):.0f}")
    print(f"KILAT     : {len(kil)/menit:.1f}/menit | lama frame median {q(kil,50):.0f} p75 {q(kil,75):.0f} p95 {q(kil,95):.0f}")
    if goy: print(f"GOYANG    : {len(goy)/menit:.1f}/menit | lama frame median {q([l for l,a in goy],50):.0f} p90 {q([l for l,a in goy],90):.0f} | amplitudo p50 {q([a for l,a in goy],50):.1f} p90 {q([a for l,a in goy],90):.1f} px")
    if st:
        m = [s["masuk"] for s in st]; dm = [s["diam"] for s in st]; gt = [s["getar"] for s in st]; kl = [s["keluar"] for s in st]
        from collections import Counter
        print(f"STIKER    : {len(st)/menit:.1f}/menit | MASUK frame median {q(m,50):.0f} p25 {q(m,25):.0f} p75 {q(m,75):.0f} p95 {q(m,95):.0f}")
        print(f"            tipe masuk: {dict(Counter(s['tipe'] for s in st).most_common())}")
        print(f"            DIAM frame median {q(dm,50):.0f} p25 {q(dm,25):.0f} p75 {q(dm,75):.0f} | GETAR p50 {q(gt,50):.1f} p75 {q(gt,75):.1f} p90 {q(gt,90):.1f} px (lebar 1280)")
        statis = [s for s in st if not s["gif"]]
        kl = [s["keluar"] for s in statis if s["keluar"] >= 1]
        print(f"            {len(statis)/len(st)*100:.0f}% stiker statis (sisanya GIF bergerak) | tahan statis frame median {q([s['diam'] for s in statis],50):.0f} p75 {q([s['diam'] for s in statis],75):.0f}")
        print(f"            KELUAR frame median {q(kl,50):.0f} p25 {q(kl,25):.0f} p75 {q(kl,75):.0f} (n={len(kl)}) | tipe keluar: {dict(Counter(s['tkel'] for s in statis).most_common())}")
        w = [s["kotak"][2] * 4 for s in st]; print(f"            lebar kotak median {q(w,50):.0f} px (p25 {q(w,25):.0f}, p75 {q(w,75):.0f}) dari 1280")
