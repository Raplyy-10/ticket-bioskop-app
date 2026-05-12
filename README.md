# Ticketra - Aplikasi Pemesanan Tiket Bioskop Premium

Aplikasi pemesanan tiket bioskop modern dengan arsitektur *cloud-native*, dibangun menggunakan **Flask** dan layanan **AWS** (disimulasikan secara lokal menggunakan **LocalStack**). Proyek ini telah melalui revisi total untuk memberikan pengalaman pengguna yang lebih elegan dengan tema **Slate Noir**.

## Fitur Utama
- **Sistem Autentikasi**: Registrasi dan login pengguna dengan keamanan password yang terenkripsi.
- **Panel Admin**: Manajemen film (CRUD), jadwal tayang, dan upload poster otomatis ke AWS S3.
- **Pemesanan Interaktif**: Pemilihan kursi secara visual dengan kalkulasi harga real-time.
- **E-Ticket Digital**: Generate tiket digital lengkap dengan kode QR unik untuk setiap pemesanan.
- **Infrastruktur Cloud**: Implementasi AWS S3 (penyimpanan gambar), DynamoDB (database NoSQL), dan SQS (antrean notifikasi).
- **Desain Slate Noir**: Antarmuka premium dengan nuansa gelap dan aksen biru elegan yang responsif.

## Teknologi
- **Backend**: Python 3.13, Flask
- **Database**: AWS DynamoDB (LocalStack)
- **Storage**: AWS S3 (LocalStack)
- **Messaging**: AWS SQS (LocalStack)
- **Containerization**: Docker & Docker Compose
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript

## Prasyarat
Sebelum memulai, pastikan Anda telah menginstal:
- [Docker Desktop](https://www.docker.com/products/docker-desktop)
- Python 3.13 (Opsional, jika ingin menjalankan tanpa Docker)

## Cara Menjalankan

### Menggunakan Docker (Sangat Direkomendasikan)

1. **Jalankan Kontainer**:
   ```bash
   docker-compose up --build -d
   ```

2. **Tunggu Layanan Siap**: Berikan waktu sekitar 20 detik agar LocalStack menginisialisasi layanan AWS.

3. **Inisialisasi Data AWS**:
   Jalankan skrip berikut untuk membuat tabel DynamoDB, bucket S3, dan antrean SQS di dalam kontainer:
   ```bash
   docker exec -it ticketra-web python init_aws.py
   ```

4. **Akses Aplikasi**:
   Buka browser dan kunjungi: `http://localhost:5000`

---

### Menjalankan Secara Lokal (Manual)

1. **Jalankan LocalStack Saja**:
   ```bash
   docker-compose up -d localstack
   ```

2. **Instal Dependensi**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Inisialisasi AWS**:
   ```bash
   python init_aws.py
   ```

4. **Jalankan Aplikasi Flask**:
   ```bash
   python run.py
   ```

## Akun Admin Default
Gunakan akun ini untuk mengakses dashboard admin:
- **Email**: `admin@ticketra.com`
- **Password**: `admin123`

## Penyimpanan Data & Migrasi
Agar data yang Anda inputkan secara manual (Film, Poster, Member, Riwayat Transaksi) tidak hilang saat berpindah device atau menghapus kontainer, aplikasi ini menggunakan sistem **Bind Mount**.

### Kebijakan Penyimpanan:
- **Lokasi Data**: Semua data database (DynamoDB) dan file (S3) disimpan di folder `./volume/localstack_data` di dalam folder proyek ini.
- **Poster Film**: File fisik poster yang Anda upload melalui admin panel juga tersimpan secara otomatis di dalam sistem S3 yang ada di folder volume tersebut.

### Cara Pindah Device Tanpa Kehilangan Data:
1.  **Matikan Kontainer**: Jalankan `docker-compose stop` di device lama.
2.  **Copy Seluruh Folder**: Copy seluruh folder `ticket-bioskop-app` (termasuk folder `volume`) ke device baru.
3.  **Jalankan di Device Baru**: Jalankan `docker-compose up -d` di device baru.
4.  **Data Otomatis Tersedia**: Anda tidak perlu menjalankan `init_aws.py` lagi jika folder `volume` sudah ada, karena data lama Anda akan langsung terbaca.

> [!IMPORTANT]
> Jangan menghapus folder `volume` jika Anda ingin mempertahankan data transaksi dan input manual Anda. Jika folder ini dihapus, aplikasi akan kembali ke kondisi awal (hanya data seed dari `init_aws.py`).

## Struktur Proyek
- `/app`: Logika inti aplikasi (routes, config, aws integration).
- `/static`: File aset seperti CSS, gambar, dan JavaScript.
- `/templates`: File HTML (Jinja2 templates).
- `init_aws.py`: Skrip untuk setup awal infrastruktur AWS lokal.
- `docker-compose.yml`: Konfigurasi orkestrasi kontainer.

## Panduan Git & GitHub

### 1. Cara Upload Proyek ke GitHub (Pertama Kali)
Jika Anda ingin mengunggah proyek ini ke repositori baru di GitHub:

```bash
# Inisialisasi git di folder proyek
git init

# Tambahkan semua file
git add .

# Commit pertama
git commit -m "Initial commit - Menambahkan Project Bioskop"

# Hubungkan ke repositori GitHub Anda
git remote add origin https://github.com/Raplyy-10/ticket-bioskop-app.git

# Upload ke GitHub
git push -u origin main
```

### 2. Cara Clone Proyek dari GitHub
Untuk mengambil proyek ini di komputer lain:

```bash
git clone https://github.com/Raplyy-10/ticket-bioskop-app.git
cd ticket-bioskop-app
```

### 3. Cara Update Perubahan ke GitHub
Setiap kali Anda melakukan perubahan kode:

```bash
git add .
git commit -m "Penjelasan singkat perubahan"
git push
```

> [!NOTE]
> File di dalam folder `volume/` (database) secara otomatis diabaikan oleh Git (via `.gitignore`) untuk menjaga ukuran repositori tetap ringan. Untuk memindahkan database, gunakan cara manual (Copy-Paste folder `volume`) seperti yang dijelaskan di bagian **Penyimpanan Data & Migrasi**.

---
