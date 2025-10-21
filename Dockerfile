# 1. Mulai dari image dasar Python
FROM python:3.9-slim

# 2. Atur folder kerja di dalam container
WORKDIR /app

# 3. Salin file 'requirements.txt' ke dalam container
COPY requirements.txt .

# 4. Install semua kebutuhan Python
RUN pip install -r requirements.txt

# 5. Salin SEMUA file dari folder kita ke /app di container
# Ini akan menyalin app.py, static/, dan templates/
COPY . .

# 6. Perintah untuk menjalankan aplikasi saat container dimulai
CMD ["python", "app.py"]