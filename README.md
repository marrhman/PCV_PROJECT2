# Pengukuran Melalui Stereo Camera

> **hasil uji coba pertama**
> Proyek ini merupakan implementasi awal sistem pengukuran dimensi objek
> menggunakan stereo vision dengan dua kamera. Nilai pengukuran pada uji
> coba pertama belum dapat dianggap akurat dan masih memerlukan evaluasi
> serta perbaikan kalibrasi dan proses rekonstruksi 3D.

## 1. Deskripsi Proyek

Program menggunakan dua kamera (kamera kiri dan kanan) untuk memperoleh
pasangan citra/video stereo. Dengan memanfaatkan perbedaan posisi objek
pada kedua citra (_disparity_), sistem memperkirakan informasi kedalaman
dan menghitung jarak antara dua titik yang dipilih pada citra.

Target pengukuran saat ini: 
- Tinggi seseorang. 
- Panjang objek.
- Lebar objek.
- Tinggi objek.

Pengembangan menggunakan Python dengan library OpenCV dan NumPy.

## 2. Struktur Direktori

Struktur proyek yang digunakan:

```text
pcv_stereo/
├── calibration/
│   └── stereo_calibration.yaml
├── calibration_images/
│   ├── left/
│   └── right/
├── videos/
│   ├── left.mp4
│   └── right.mp4
├── src/
│   ├── capture_chessboard.py
│   ├── calibration.py
│   ├── rectification.py
│   ├── disparity.py
│   ├── measurement.py
│   ├── measurement_logger.py
│   ├── record_stereo.py
│   └── main.py
├── output/
│   ├── rectification/
│   ├── disparity/
│   └── measurements/
│       └── measurements.csv
├── requirements.txt
└── README.md
```

Nama atau susunan file dapat berubah mengikuti perkembangan implementasi.

## 3. Persyaratan

- Python 3
- Dua kamera/webcam serupa
- Tripod 2 kamera sejajar
- Chessboard untuk kalibrasi stereo
- OpenCV Contrib
- NumPy

Instalasi dependensi:

```bash
pip install opencv-contrib-python numpy
```

Jika instalasi OpenCV sebelumnya menimbulkan konflik, pastikan hanya
satu distribusi OpenCV yang terpasang di environment Python yang
digunakan.

Periksa instalasi:

```bash
python -c "import cv2; print(cv2.__version__); print(hasattr(cv2, 'ximgproc'))"
```

Hasil `True` menunjukkan modul `ximgproc` tersedia.

## 4. Alur Penggunaan

### 4.1 Mengambil pasangan gambar kalibrasi

Jalankan:

```bash
python src/capture_chessboard.py
```

Program membuka dua webcam dan menampilkan preview kamera kiri serta kanan. 
Agar program dapat langsung digunakan, perlu dipastikan bahwa kamera kiri berindeks 1 dan kamera kanan berindeks 2.

- Program akan mengambil gambar setiap 5 detik.
- Saat timer habis, gambar akan disimpan dan timer akan diulang.
- Ubah posisi dan orientasi chessboard di antara pengambilan gambar.
- Tekan `Q` untuk keluar.

Pasangan gambar disimpan dengan nama yang sama di folder
`calibration_images/left/` dan `calibration_images/right/`.

Usahakan mengambil banyak variasi pose chessboard, termasuk posisi
tengah, tepi, dekat, jauh, dan kemiringan yang berbeda. Pastikan pola
terlihat jelas pada kedua kamera.

### 4.2 Melakukan stereo calibration

Jalankan:

```bash
python src/calibration.py
```

Program menggunakan pasangan gambar chessboard untuk memperkirakan
parameter intrinsik dan ekstrinsik kedua kamera, kemudian menghitung
parameter rectification dan matriks `Q`.

Hasil kalibrasi disimpan sebagai:

```text
calibration/stereo_calibration.yaml
```

Ukuran kotak chessboard (`SQUARE_SIZE`) dan jumlah sudut bagian dalam
(`CHESSBOARD_SIZE`) pada konfigurasi program harus sesuai dengan
chessboard yang benar-benar digunakan.

Satuan hasil rekonstruksi 3D mengikuti satuan `SQUARE_SIZE`. Jika ukuran
kotak dimasukkan dalam cm, hasil koordinat 3D dan jarak pengukuran juga
berada dalam cm.

### 4.3 Merekam video stereo

Jalankan:

```bash
python src/record_stereo.py
```

Program merekam kedua webcam dan menyimpan video ke:

```text
videos/left.mp4
videos/right.mp4
```

Tekan `Q` untuk menghentikan perekaman.

Kedua kamera sebaiknya tidak berubah posisi setelah kalibrasi. Gunakan
resolusi yang sama dengan resolusi kalibrasi.

**Catatan sinkronisasi:** implementasi perekaman menggunakan `grab()`
pada kedua kamera sebelum `retrieve()`. Cara ini membantu mengurangi
jeda pembacaan, tetapi tidak menjamin sinkronisasi hardware yang
sempurna. Kamera USB biasa dapat memiliki perbedaan waktu pengambilan
frame atau FPS aktual.

### 4.4 Menjalankan pengukuran

Jalankan:

```bash
python src/main.py
```

Program membaca video kiri dan kanan, melakukan rectification,
menghitung disparity, dan merekonstruksi informasi 3D. Pengguna memilih
dua titik pada citra kiri yang telah di-rectify untuk memperoleh jarak
3D antara kedua titik tersebut.

Contoh video yang digunakan: <https://drive.google.com/drive/folders/1kXGoiebkDeXjMNIUBrI3cjBP4b-nowjD?usp=sharing "Video">

Tombol yang tersedia pada implementasi saat ini:

| Tombol | Fungsi                     |
| ------ | -------------------------- |
| `H`    | Mengukur tinggi manusia    |
| `L`    | Mengukur panjang objek     |
| `W`    | Mengukur lebar objek       |
| `V`    | Mengukur tinggi objek      |
| `P`    | Pause / resume video       |
| `C`    | Menghapus hasil pengukuran |
| `Q`    | Keluar                     |

Setelah memilih mode, klik dua titik pada gambar kiri (window atas) untuk diukur dan disimpan jaraknya oleh program.

hasilnya secara otomatis ke:

```text
output/measurements/measurements.csv
```

## 5. Hasil Uji Coba Pertama

### 5.1 Kalibrasi stereo

| Parameter        | Hasil                |
| ---------------- | -------------------- |
| Stereo RMS error | 2.5892669508375703   |
| Baseline         | 10.50836646547443 cm |

Nilai baseline merupakan estimasi jarak antara pusat optik kedua kamera
berdasarkan hasil kalibrasi.

Stereo RMS error sebesar 2.5893 dicatat sebagai hasil awal. Nilai ini
perlu dievaluasi lebih lanjut bersama kualitas deteksi sudut chessboard
dan hasil rectification. RMS saja tidak cukup untuk menyimpulkan akurasi
pengukuran akhir.

### 5.2 Perekaman video

| Parameter   | Hasil       |
| ----------- | ----------- |
| Total frame | 1.437       |
| Durasi      | 48,70 detik |
| Average FPS | 29,50       |

Perekaman uji coba menghasilkan dua video dengan jumlah frame yang
dilaporkan sebanyak 1.437 dan durasi sekitar 48,70 detik.

### 5.3 Hasil pengukuran

Objek uji: kotak Khong Guan.

Dimensi aktual yang digunakan sebagai acuan:

- Panjang: 16,5 cm
- Lebar: 14 cm
- Tinggi: 23,5 cm

| Objek/Dimensi | Hasil program | Dimensi aktual |
| ------------- | ------------- | -------------- |
| Tinggi orang  | 3.528,64 cm   | 164.5 cm       |
| Panjang kotak | 466,82 cm     | 16,5 cm        |
| Lebar kotak   | 18,12 cm      | 14 cm          |
| Tinggi kotak  | 290,79 cm     | 23,5 cm        |

Hasil pengukuran pertama menunjukkan bahwa beberapa estimasi jarak masih
jauh dari dimensi aktual. Pengukuran lebar kotak menghasilkan 18,12 cm,
sedangkan panjang dan tinggi kotak serta tinggi orang menunjukkan
penyimpangan yang sangat besar.

Karena itu, hasil ini belum layak digunakan sebagai hasil pengukuran
final. Data dicatat sebagai baseline pengujian awal untuk membantu
proses debugging.

## 6. Catatan Evaluasi dan Pekerjaan Berikutnya

Prioritas pemeriksaan berikutnya:

1.  **Validasi kalibrasi**
    - Pastikan pasangan gambar kiri dan kanan benar-benar berasal dari
      pose chessboard yang sama.
    - Periksa jumlah pasangan gambar dan variasi posisi chessboard.
    - Pastikan ukuran kotak dan jumlah inner corners pada konfigurasi
      sesuai dengan papan yang digunakan.
    - Periksa apakah garis epipolar pada hasil rectification sudah
      sejajar.
2.  **Validasi perekaman**
    - Pastikan kamera tidak bergeser setelah kalibrasi.
    - Pastikan resolusi video sama dengan resolusi saat kalibrasi.
    - Periksa apakah kedua video memiliki jumlah frame dan durasi yang
      sesuai.
    - Perhatikan kemungkinan perbedaan waktu pengambilan frame
      antarkamera.
3.  **Validasi disparity dan depth**
    - Periksa apakah area objek menghasilkan disparity yang valid.
    - Periksa apakah titik yang dipilih berada pada permukaan objek
      yang sama di kedua citra.
    - Hindari memilih titik pada area tanpa tekstur, tepian objek,
      atau area disparity yang tidak stabil.
4.  **Validasi pengukuran**
    - Pastikan titik awal dan akhir benar-benar mewakili dua ujung
      dimensi yang ingin diukur.
    - Ulangi pengukuran pada beberapa frame.
    - Bandingkan hasil dengan ukuran aktual menggunakan objek
      berdimensi diketahui.
5.  **Penyimpanan hasil**
    - Periksa apakah setiap pengukuran berhasil ditambahkan ke
      `measurements.csv`.
    - Simpan dokumentasi frame pengukuran agar hasil dapat ditinjau
      kembali.

## 7. Batasan Implementasi Saat Ini

- Pengukuran dilakukan dengan pemilihan titik secara manual.
- Sistem bergantung pada kualitas kalibrasi stereo dan disparity map.
- Dua webcam biasa belum tentu tersinkronisasi secara hardware.
- Dimensi yang tidak terlihat pada citra tidak dapat diukur langsung
  dengan pemilihan dua titik.
- Hasil uji coba pertama belum menunjukkan akurasi yang memadai.

## 8. Status Proyek

| Komponen                           | Status                          |
| ---------------------------------- | ------------------------------- |
| Capture pasangan gambar chessboard | Implementasi awal tersedia      |
| Stereo calibration                 | Sudah diuji                     |
| Perekaman dua webcam               | Sudah diuji                     |
| Rectification                      | Implementasi tersedia           |
| Disparity dan depth estimation     | Implementasi tersedia           |
| Pengukuran manual 3D               | Sudah diuji, hasil belum akurat |
| Penyimpanan CSV otomatis           | Implementasi tersedia           |
| Validasi dan peningkatan akurasi   | Belum selesai                   |

---

README ini merupakan dokumentasi sementara. Konfigurasi, hasil
pengujian, dan status implementasi perlu diperbarui setelah proses
evaluasi dan perbaikan berikutnya.
