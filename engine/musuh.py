"""Cari posisi musuh di frame gameplay, untuk momen "tunjuk" otomatis (tidak perlu koordinat manual).
Cara: nama musuh di Free Fire berwarna MERAH (nama rekan biru/hijau). Dicari kumpulan piksel merah
berbentuk teks di area bermain (HUD dibuang), lalu dipilih yang paling dekat tengah layar.
Kalau tidak ada nama yang kelihatan: pakai tengah layar (musuh yang baru ditembak pasti di bidikan).
  python3 engine/musuh.py gameplay.mp4 120 300 450   -> gambar hasil ke musuh.jpg
cari_musuh(bgr) -> (x, y, skor, sumber); x,y = 0..1 (posisi badan musuh)"""
import cv2, numpy as np

def cari_musuh(bgr):
    h, w = bgr.shape[:2]; s = 960 / w
    a = cv2.resize(bgr, (960, round(h * s)), interpolation=cv2.INTER_AREA) if abs(s - 1) > .01 else bgr
    H, W = a.shape[:2]; b, g, r = (a[..., i].astype(int) for i in range(3))
    merah = (r > 150) & (g < 95) & (b < 95) & (r - g > 75) & (r - b > 75)
    area = np.zeros_like(merah)                      # area bermain: tanpa banner atas, HP/ammo bawah, minimap kiri, senjata kanan
    area[int(H * .10):int(H * .86), int(W * .05):int(W * .90)] = True
    n, _, st, _ = cv2.connectedComponentsWithStats((merah & area).astype(np.uint8), 8)
    huruf = sorted([list(map(int, st[i])) for i in range(1, n) if 6 <= st[i][3] <= 30 and st[i][4] >= 12], key=lambda k: k[0])
    kata = []                                        # gabung huruf yang sebaris menjadi satu nama
    for k in huruf:
        for kd in kata:
            if abs(k[1] + k[3] / 2 - (kd[1] + kd[3] / 2)) < 9 and -4 <= k[0] - (kd[0] + kd[2]) < 16:
                x0, y0 = min(k[0], kd[0]), min(k[1], kd[1]); kd[:] = [x0, y0, max(k[0] + k[2], kd[0] + kd[2]) - x0, max(k[1] + k[3], kd[1] + kd[3]) - y0, kd[4] + k[4]]
                break
        else: kata.append(list(k))
    nama = [k for k in kata if 34 <= k[2] <= 170 and 8 <= k[3] <= 26 and k[4] / (k[2] * k[3]) > .12]   # bentuk seperti nama
    if not nama: return .5, .5, 0.0, "tengah"
    def skor(k):
        cx, cy = (k[0] + k[2] / 2) / W, (k[1] + k[3] / 2) / H
        return 1.6 * (1 - min(1.0, np.hypot(cx - .5, cy - .5) * 1.5)) + min(k[4], 500) / 1000
    k = max(nama, key=skor)
    return float((k[0] + k[2] / 2) / W), float(min(.95, (k[1] + k[3] / 2) / H + .07)), round(float(skor(k)), 2), "nama-merah"

if __name__ == "__main__":
    import sys
    cap = cv2.VideoCapture(sys.argv[1]); tiles = []
    for f in map(int, sys.argv[2:]):
        cap.set(1, f); ok, a = cap.read()
        if not ok: continue
        x, y, sk, sumber = cari_musuh(a); h, w = a.shape[:2]
        cv2.circle(a, (int(x * w), int(y * h)), 46, (0, 0, 255), 3); cv2.putText(a, f"f{f} {sumber} {sk:.2f}", (6, 22), 0, .6, (0, 255, 255), 2)
        tiles.append(cv2.resize(a, (640, 480)))
    while len(tiles) % 3: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite("musuh.jpg", np.vstack([np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)])); print("lihat musuh.jpg")
