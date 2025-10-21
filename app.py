import os
import json
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Tentukan lokasi file untuk menyimpan data
DATA_FILE = 'data/transactions.json'

def load_transactions():
    """Memuat transaksi dari file JSON."""
    if not os.path.exists(DATA_FILE):
        return {'transactions': [], 'balance': 0.0}
    
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            # Pastikan struktur data ada
            if 'transactions' not in data:
                data['transactions'] = []
            if 'balance' not in data:
                # Jika saldo tidak ada, hitung ulang dari transaksi
                data['balance'] = sum(tx.get('amount', 0) for tx in data['transactions'])
            return data
    except (json.JSONDecodeError, IOError):
        # Jika file rusak atau kosong, reset
        return {'transactions': [], 'balance': 0.0}

def save_transactions(data):
    """Menyimpan transaksi ke file JSON."""
    # Pastikan direktori 'data' ada
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# Halaman Utama (Sekarang menangani GET dan POST)
@app.route('/', methods=['GET', 'POST'])
def index():
    # Selalu muat data transaksi
    data = load_transactions()

    if request.method == 'POST':
        # --- Ini adalah logika saat form 'Simpan Transaksi' di-klik ---
        try:
            description = request.form['description']
            amount_str = request.form['amount']
            tipe_transaksi = request.form['tipe_transaksi'] # "pemasukan" atau "pengeluaran"
            
            amount = float(amount_str)
            
            # Logika PENTING: Jadikan negatif jika 'pengeluaran'
            if tipe_transaksi == 'pengeluaran':
                amount = -abs(amount) # abs() untuk memastikan jadi negatif
            else:
                amount = abs(amount) # abs() untuk memastikan jadi positif

            # Update data di memori
            data['transactions'].append({
                'description': description,
                'amount': amount
            })
            data['balance'] = data['balance'] + amount
            
            # Simpan data baru ke file JSON
            save_transactions(data)
            
        except (ValueError, KeyError):
            # Jika ada error (misal amount bukan angka), abaikan & reload
            pass
        
        # Selalu redirect kembali ke halaman utama setelah POST
        return redirect(url_for('index'))

    # --- Ini adalah logika saat halaman di-load (method GET) ---
    
    # Hitung total untuk 3 kartu di atas
    total_pemasukan = sum(tx['amount'] for tx in data['transactions'] if tx['amount'] > 0)
    total_pengeluaran = sum(tx['amount'] for tx in data['transactions'] if tx['amount'] < 0)
    
    return render_template('index.html', 
                           balance=data['balance'],
                           total_pemasukan=total_pemasukan,
                           total_pengeluaran=abs(total_pengeluaran), # Kirim sebagai angka positif
                           history=data['transactions']) # Kirim semua riwayat transaksi

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)