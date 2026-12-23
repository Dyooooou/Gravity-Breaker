# Gravity Breaker

[Main di browser](https://dyooooou.github.io/Gravity-Breaker/) · [C / Raylib](https://dyooooou.github.io/Gravity-Breaker/play.html?engine=c) · [Python / Pygame](https://dyooooou.github.io/Gravity-Breaker/play.html?engine=py)

Game aksi roguelike 2D dalam dua bahasa pemrograman. Bawa satu pesawat menembus tiga sektor, tarik musuh ke dalam medan gravitasi, lalu lepaskan ledakan sebelum terkepung.

**Mulai bermain** — Pilih **Play C** atau **Play Python**. Gunakan keyboard dan mouse. Versi Python memuat Pyodide dan pygame-ce dari jsDelivr saat dibuka. Pemutaran pertama memerlukan koneksi internet. Tekan Enter dua kali untuk mencoba Vega dan Pulse. Tekan F agar pesawat membidik otomatis, lalu fokus menghindar dan mengatur medan. Saat musuh mengelompok, tahan tombol kanan di depan mereka. Pusat medan akan tetap di lokasi itu meskipun kursor bergerak.

Gunakan **Versions** untuk kembali ke pemilihan versi. Keduanya berbagi progres permanen di penyimpanan lokal browser yang sama. Beralih versi akan mengakhiri misi aktif. Untuk layar penuh, gunakan tombol **Full screen**. F11 juga tersedia jika browser meneruskan tombol itu ke game.

![Arena dengan medan gravitasi aktif](arena.png)

| Kontrol | Fungsi |
|---|---|
| WASD, Spasi | Bergerak dan melesat. Jika diam, dash mengikuti arah bidik. |
| Klik kiri, F | Tembak ke kursor, aktifkan atau matikan tembak otomatis ke lawan terdekat. Bidikan manual diutamakan. |
| Tahan lalu lepas klik kanan | Tarik musuh kecil dan belokkan lintasan peluru kedua pihak. Medan meledak otomatis saat penuh. |
| 1, 2, 3 atau klik | Pilih pilot atau kartu. Panah kiri dan kanan mengganti senjata. |
| R saat memilih buff | Acak ulang dengan 35 kredit. Biaya bertambah 25 setiap kali mengacak tawaran yang sama. |
| C, lalu A atau D | Buka Codex, telusuri buff, lalu lihat resep evolusi di halaman terakhir. |
| N | Buka Lab untuk membandingkan metode numerik. Simulasi dijeda. |
| Esc, P | Esc untuk jeda, kembali, atau keluar dari menu utama. P membuka jeda saat bertempur. |
| M, F11 | Suara dan layar penuh. |

## 1. Sistem buff

Musuh yang kalah memberi EXP dan kredit secara otomatis. Tiap kenaikan level menawarkan tiga kartu berbeda. Pilih satu. Beberapa kartu bisa ditumpuk hingga batasnya, termasuk Kinetic Force yang dapat diambil enam kali untuk tambahan 90% daya peluru. Kartu yang mendekatkan pemain ke evolusi diberi bobot lebih besar.

| Kelangkaan | Warna | Bobot dasar per kartu | Contoh |
|---|---|---:|---|
| Common | Putih | 13 | Kinetic Force |
| Uncommon | Hijau | 10 | Temporal Boost |
| Rare | Biru | 7 | Binary Star |
| Epic | Ungu | 4 | Event Horizon |
| Legendary | Emas | 2 | Supernova |
| Cursed | Merah | 4 | Unstable Core |

Bobot bersifat relatif. Peluang berubah saat kartu terkunci, mencapai batas tumpukan atau berpeluang melengkapi evolusi. Med Kit hanya ditawarkan jika HP yang hilang lebih dari 10.

## 2. Kategori dan isi 40 buff

Serangan mengubah tembakan atau hadiah dari musuh. Pertahanan menjaga HP dan perisai. Mobilitas mengubah gerakan dan dash. Gravitasi mengatur medan dan satelit. Numerik mencakup perhitungan simulasi dan bonus belajar. Kutukan memberi kemampuan kuat dengan konsekuensi yang berlaku hingga akhir misi.

| Buff | Kategori | Kelangkaan | Batas | Efek per pilihan |
|---|---|---|---:|---|
| Kinetic Force | Serangan | Common | 6 | +15% damage peluru |
| Temporal Boost | Mobilitas | Uncommon | 4 | Jeda medan dan dash -15% |
| Binary Star | Gravitasi | Rare | 1 | Buat dua pusat gravitasi |
| Event Horizon | Gravitasi | Epic | 1 | Serap peluru lawan jadi amunisi |
| Supernova | Gravitasi | Legendary | 1 | Ledakan kedua saat medan pecah |
| Unstable Core | Kutukan | Cursed | 1 | Damage x2, HP maks -40% |
| Extra Dash | Mobilitas | Uncommon | 2 | +1 cadangan dash |
| Electrical Trail | Mobilitas | Rare | 3 | Dash menyetrum jalur yang dilewati |
| Orbital Bullets | Gravitasi | Rare | 3 | +3 peluru yang mengorbit |
| Multishot | Serangan | Rare | 3 | +1 peluru per tembakan |
| Precision Core | Numerik | Uncommon | 1 | Aktifkan RK4 dan +1 tembus |
| Critical Overload | Serangan | Uncommon | 5 | +15% peluang kritis |
| Blood Pact | Kutukan | Cursed | 1 | +60% damage, tiap kill -0.5 HP |
| Piercing Rounds | Serangan | Common | 4 | Peluru menembus +1 target |
| Rapid Cycle | Serangan | Common | 5 | Laju tembak +18% |
| Seeker | Serangan | Epic | 1 | Peluru membelok ke target |
| Shrapnel | Serangan | Epic | 1 | Musuh mati melepas 4 serpihan |
| Execution | Serangan | Rare | 1 | Damage x2 saat HP lawan <30% |
| Titan Plating | Pertahanan | Common | 6 | HP maks dan HP saat ini +25 |
| Repair Drone | Pertahanan | Uncommon | 4 | Pulihkan 0.6 HP per detik |
| Aegis | Pertahanan | Rare | 4 | Perisai regeneratif +20 |
| Vampire | Pertahanan | Epic | 2 | Pulihkan 0.8 HP per kill |
| Med Kit | Pertahanan | Common | 99 | Pulihkan 45 HP sekarang |
| Ion Engine | Mobilitas | Common | 5 | Kecepatan gerak +12% |
| Blink Drive | Mobilitas | Uncommon | 3 | Jarak dash +25% |
| Phase Shift | Mobilitas | Rare | 3 | Kebal +0.35 s setelah dash |
| Dense Matter | Gravitasi | Common | 4 | Kekuatan tarikan +30% |
| Wide Lens | Gravitasi | Uncommon | 4 | Radius medan +25 px |
| Polarity | Gravitasi | Rare | 1 | Pantulkan peluru saat meledak |
| Flux Cell | Gravitasi | Common | 5 | Damage ledakan +40% |
| Adaptive Clock | Numerik | Rare | 1 | Setengah langkah di dalam medan |
| Integral Reactor | Numerik | Rare | 1 | Simpson aktif, +2 damage per J |
| Fine Mesh | Numerik | Uncommon | 3 | Interval energi x2, radius +15 px |
| Fast Charge | Gravitasi | Uncommon | 3 | Pengisian medan +25% |
| Salvager | Serangan | Uncommon | 1 | Kredit dari kill x2 |
| Scholar | Numerik | Uncommon | 3 | EXP +25% |
| Cryo Shot | Serangan | Rare | 1 | Tembakan memperlambat lawan |
| Chain Arc | Serangan | Epic | 1 | Kritis menyambar target lain |
| Redline | Kutukan | Cursed | 1 | Laju tembak x2, gerak -25% |
| Void Crown | Kutukan | Cursed | 1 | Radius +90 px, damage diterima x2 |

## 3. Dua topik komputasi numerik

Modul 5 dan 7 diterapkan di kedua versi. Fungsi di `c/numeric.h` dan `py/numeric.py` dipakai dalam permainan, layar Lab, dan uji unit. Tekan N untuk masuk atau keluar. Konfigurasi awal memakai Simpson 1/3 dengan empat interval dan RK4 dengan langkah 1/60 s.

![Laboratorium komputasi numerik](lab.png)

### Modul 5 — energi dan kerusakan ledakan

Untuk waktu pengisian T dari 0 sampai 2 detik, daya P(t) = 8 + 6t² watt. Fungsi `energy` mengintegrasikan sampel dengan lebar h = T/n. Trapesium memakai bobot ujung 1, interior 2 dan faktor h/2. Simpson 1/3 memakai bobot ujung 1, interior bergantian 4 dan 2, serta faktor h/3. Hasilnya E joule. Setiap inti memberi kerusakan dasar 3E poin kepada tiap musuh dalam jangkauan.

**Demo.** Tanpa buff, tekan T di Lab untuk memilih trapesium. Gunakan I untuk memilih n = 2. Keluar dari Lab, tahan klik kanan selama 2 detik, lalu buka Lab untuk melihat ledakan terakhir. Ulangi dengan n = 4 tanpa mengubah metode. Uji Simpson pada n yang sama. Acuan eksak E = 8T + 2T³.

| Metode | n | E pada T = 2 s | Galat mutlak | Kerusakan dasar |
|---|---:|---:|---:|---:|
| Trapesium | 2 | 34 J | 2 J | 102 |
| Trapesium | 4 | 32,5 J | 0,5 J | 97,5 |
| Simpson 1/3 | 2 atau 4 | 32 J | 0 J | 96 |

Trapesium melebihkan luas karena kurva daya cembung. Simpson tepat untuk fungsi kuadrat ini. Integral Reactor mengunci Simpson dan mengubah pengali menjadi 5E. Fine Mesh menggandakan n setiap tumpukan. Fast Charge mempercepat jam pengisian virtual. Nilai di Lab untuk ledakan terakhir adalah kerusakan per inti sebelum ledakan tambahan.

### Modul 7 — posisi dan kecepatan peluru

Di dalam satu medan, keadaan y = (r, v) memiliki turunan f(y) = (v, k(c − r)). Posisi r dan pusat c dalam piksel, kecepatan v dalam piksel/s, dan k = 16 s⁻² tanpa penguat. Di luar medan percepatan nol. Ini model tarikan linier untuk game. Medan ganda menjumlahkan percepatan. Fungsi `integrate` memperbarui posisi dan kecepatan sebelum pemeriksaan tabrakan.

- Euler eksplisit memakai satu kemiringan awal. RK4 menggabungkan empat kemiringan dengan bobot 1, 2, 2, 1 lalu membagi dengan 6.
- Tekan R di Lab untuk mengganti metode, H untuk mengganti langkah. Precision Core mengunci RK4. Adaptive Clock membagi dua langkah saat peluru mengalami tarikan.
- Bandingkan dua baris Euler dengan x awal 50 px, v awal nol, c = 0 dan t akhir 1 s. Acuan x(t) = 50 cos(4t). Galat turun dari sekitar 4,9053 px pada 60 langkah menjadi 2,3116 px pada 120 langkah.
- Kolom `us/uji` adalah waktu rata-rata dalam mikrodetik untuk satu lintasan dari 256 pengulangan, diperbarui setiap detik. Nilainya bergantung pada komputer. Tabel memakai kasus acuan tetap agar perbandingan adil. Pengaturan di bawahnya berlaku untuk peluru dalam misi.

## 4. Sinergi dan evolusi

Ketiga komponen cukup dimiliki satu kali dalam misi yang sama. Evolusi aktif otomatis. Codex mewarnai komponen aktif dan menandai evolusi yang pernah ditemukan.

| Evolusi | Tiga komponen | Efek |
|---|---|---|
| Singularity Collapse | Binary Star + Event Horizon + Supernova | Dua inti menyatu dan meledak x3 |
| Lightning Phantom | Extra Dash + Temporal Boost + Electrical Trail | Dash meledak, kill mengisi dash |
| Planetary System | Orbital Bullets + Multishot + Precision Core | 24 satelit menembak serentak |
| Death Star | Unstable Core + Critical Overload + Blood Pact | HP rendah memperkuat ledakan peluru |
| Ion Storm | Critical Overload + Chain Arc + Rapid Cycle | Semua tembakan memicu petir |
| Iron Citadel | Titan Plating + Aegis + Repair Drone | Perisai pulih 12 poin per detik |
| Time Lock | Dense Matter + Cryo Shot + Adaptive Clock | Medan membekukan gerak musuh |
| Solar Flare | Integral Reactor + Flux Cell + Fast Charge | Ledakan memuntahkan 32 peluru |

Untuk mencoba build gravitasi, incar Binary Star, Event Horizon dan Supernova. Pasang dua inti di tengah rentetan peluru. Selama pengisian, inti mendekat dan menyerap peluru. Saat dilepas, keduanya meledak, memicu ledakan gabungan dan melontarkan amunisi yang terserap.

## 5. Alur misi dan progres permanen

Setiap sektor berisi empat gelombang berdurasi 75 detik per gelombang. Bertahan sampai batas waktu untuk membersihkan arena. Bos harus dikalahkan, tanpa batas waktu.

1. Gelombang pertama memberi satu pilihan buff tambahan saat selesai.
2. Gelombang kedua memunculkan Bastion elite pada detik ke-32. Setelah itu, beli satu kartu di bengkel atau lewati dengan Esc.
3. Setelah gelombang ketiga, kapsul darurat menawarkan pemulihan 45 HP, penukaran 20 HP untuk pilihan buff, atau 50 kredit.
4. Gelombang keempat diikuti bos. Mengalahkan bos pertama dan kedua memulihkan hingga 45 HP dan memberi pilihan buff saat memasuki sektor berikutnya. Mengalahkan bos ketiga memenangkan misi.

| Sektor | Bos dan pola serangan | Terbuka permanen |
|---|---|---|
| Orbit Aruna | Argus menembakkan cincin dan tembakan terarah | Atlas, Lance, Chain Arc, Void Crown |
| Sabuk Nadir | Helix memutar rentetan peluru dengan jeda pendek | Vortex, Redline, Seeker |
| Inti Umbra | Eclipse memadukan rentetan rapat, bidikan langsung dan drone | Nyx, Nova |

HP habis mengakhiri misi. Level, kredit dan penguat direset pada awal misi baru. Pada versi desktop, `gravity.sav` di sebelah program menyimpan rekor sektor, total kill, riwayat buff dan evolusi. Akses pilot, senjata, dan kartu dihitung dari rekor sektor. Menutup aplikasi mengakhiri misi yang sedang berlangsung.

## 6. Isi permainan dan pengujian

- **3 pilot.** Vega memiliki 110 HP dan dua dash. Atlas memiliki 160 HP dan perisai 30 poin. Nyx memiliki 90 HP dan bonus laju tembak 35%.
- **5 senjata.** Pulse untuk tembakan beruntun, Scatter untuk lima peluru menyebar, Lance untuk penetrasi, Vortex untuk peluru pencari, Nova untuk ledakan area.
- **8 musuh biasa.** Drone mengejar, Gunner menjaga jarak, Ram menerjang, Bastion menyebar peluru, Weaver bergerak zigzag, Mine meledak saat dekat, Sniper menandai garis tembak, Wisp mengejar dengan cepat.
- **3 bos, 40 kartu, 8 evolusi, 2 modul dan 4 metode utama.** Target durasi misi berhasil 15–20 menit waktu aktif. Jeda, pemilihan kartu dan waktu membaca tidak dihitung.

## Menjalankan proyek lokal

Jalankan perintah berikut dari folder utama repositori di PowerShell.

### Python dan Pygame

Versi desktop diuji dengan Python 3.14 dan pygame-ce 2.5.8. Seluruh simulasi, filter input, antarmuka, dan audio berjalan di Python. Posisi dan kecepatan disimpan sebagai bilangan kompleks dengan sumbu x dan y pada bagian riil dan imajiner.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r py/requirements.txt
.\.venv\Scripts\python.exe py/test_game.py -v
.\.venv\Scripts\python.exe py/main.py
```

### C dan Raylib

Gunakan GCC dan Make dengan header serta pustaka Raylib 5.5 di jalur pencarian kompiler.

```powershell
make -C c
make -C c test
.\c\GravityBreaker.exe
```

### Web

Folder `docs/` berisi situs statis untuk GitHub Pages. Untuk menguji build yang sudah tersedia, jalankan perintah berikut lalu buka [situs lokal](http://127.0.0.1:8792/).

```powershell
python -m http.server 8792 --bind 127.0.0.1 --directory docs
```

Setelah mengubah sumber Python, jalankan `.\web\build.ps1 -PythonOnly` untuk memperbarui arsip. Untuk kedua versi, jalankan `.\web\build.ps1 -RaylibRoot C:\raylib` dengan Raylib 5.5, `libraylib.web.a` dan Emscripten 3.1.71. Skrip menghasilkan WebAssembly untuk C dan mengemas kode serta aset Python. Browser menjalankan Python melalui Pyodide 0.29.3 dengan pygame-ce 2.5.6.dev2. Commit berkas sumber dan hasil build yang berubah di `docs/` untuk memperbarui situs.

### Verifikasi dan struktur

Uji numerik membandingkan hasil dengan hitungan manual serta solusi analitik. Uji permainan mencakup pengaturan peluru dan energi, pilihan kartu, evolusi, toko, kegagalan, serta tiga misi penuh dengan benih 143–145. Bot memakai Vega dan Pulse. C memakai presisi tunggal untuk gerak dan Python memakai presisi ganda. Urutan simulasi dan hasil misi dapat berbeda.

| Bagian | C | Python |
|---|---|---|
| Loop, input, audio, penyimpanan | `c/main.c` | `py/main.py` |
| Pertempuran dan progres | `c/game.h` | `py/game.py` |
| Kartu dan resep | `c/content.h` | `py/content.py` |
| Grafis dan layar permainan | `c/art.h`, `c/ui.h` | `py/art.py`, `py/ui.py` |
| Uji | `c/test_numeric.c`, `c/test_game.c` | `py/test_game.py` |

Proyek menggunakan [Raylib 5.5](c/raylib-license.txt) karya Ramon Santamaria dan [Anonymous Pro](py/font-license.txt) karya Mark Simonson. Latar belakang Python dan situs dihasilkan dari fungsi `backdrop` di `c/art.h`.
