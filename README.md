# Ketik Cepat

## Menjalankan aplikasi

1. Pasang Python 3.9 atau yang lebih baru.
2. Dari folder proyek, jalankan `python3 -m pip install -r requirements.txt`.
3. Jalankan `python3 app.py`, lalu buka <http://127.0.0.1:5000>.

Tantangan harian menggunakan tanggal UTC. Secara lokal, skor disimpan di SQLite
dalam `instance/ketik-cepat.sqlite3`. Jika `DATABASE_URL` tersedia, aplikasi
menggunakan PostgreSQL. Leaderboard berlaku untuk semua pemain yang menggunakan
server dan database yang sama; nama panggilan bukan sistem akun atau verifikasi
identitas. Skor dikirim dari browser dan belum memiliki anti-cheat.

## Deploy ke Render

`render.yaml` menyiapkan web service dan PostgreSQL di region Singapore. Push
folder proyek ke repository Git, pilih **New > Blueprint** di Render, lalu
hubungkan repository tersebut. Render akan membaca Blueprint, memasang
dependensi, dan memberikan URL publik setelah deploy selesai.

Konfigurasi ini menggunakan paket gratis untuk uji coba. Web service gratis
akan tidur setelah tidak aktif, dan database PostgreSQL gratis akan berakhir
setelah 30 hari. Untuk penggunaan berkelanjutan, pilih paket berbayar sebelum
men-deploy; data SQLite lokal juga tidak otomatis dipindahkan ke PostgreSQL.

Untuk menjalankan tes backend, gunakan `python3 -m unittest`.
