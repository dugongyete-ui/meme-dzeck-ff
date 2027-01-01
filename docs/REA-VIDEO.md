# Uji rea-video (2027-01-01)

Repo JuneYaooo/rea-video diuji membedah referensi v5 TRIO APANIH.
Hasilnya: 48 shot, musik 167 BPM, tapi klasifikasi live/AI/3D salah untuk
gameplay (keyakinan 44%) dan stiker/SFX cuma ketemu masing-masing 1,
jauh di bawah audit per frame kita (550 event). Jadi rea-video tidak
dipasang ke engine.

Yang diambil cuma idenya yang berguna: daftar shot + BPM otomatis,
ditulis ulang ringan di `tools/shot_list.py`.
Verifikasi: v5 ketemu 45 shot (rea-video 48), rata-rata 1,27 dtk/shot,
BPM ~172 (rea-video 167). v2: 37 shot, BPM ~117,5.
