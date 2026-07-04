data_file = "agenda_itk.txt"
events = []

def generate_id():
    if not events:
        return "ACR001"
    terakhir_id = events[-1]["id"]
    nomor = int(terakhir_id[3:]) + 1
    return "ACR" + str(nomor).zfill(3)

def load_data():
    try:
        with open(data_file, "r") as f:
            for line in f:
                bagian = line.strip().split("|")
                if len(bagian) == 7:
                    event = {
                        "id": bagian[0],
                        "nama": bagian[1],
                        "tanggal": bagian[2],
                        "mulai": bagian[3],
                        "selesai": bagian[4],
                        "lokasi": bagian[5],
                        "pj": bagian[6]
                    }
                    events.append(event)
    except FileNotFoundError:
        pass

def save_data():
    with open(data_file, "w") as f:
        for e in events:
            line = e['id'] + "|" + e['nama'] + "|" + e['tanggal'] + "|" + e['mulai'] + "|" + e['selesai'] + "|" + e['lokasi'] + "|" + e['pj']
            f.write(line + "\n")

def sort_events(data):
    n = len(data)
    for i in range(n - 1):
        for j in range(n - i - 1):

            a = data[j]
            b = data[j + 1]

            if a['tanggal'] > b['tanggal']:
                data[j], data[j + 1] = data[j + 1], data[j]
            
            elif a['tanggal'] == b['tanggal'] and a['mulai'] > b['mulai']:
                data[j], data[j + 1] = data[j + 1], data[j]

    return data


def cek_bentrok(tanggal, mulai, selesai, skip_index=None):
    for i, e in enumerate(events):
        if skip_index is not None and i == skip_index:
            continue

        if e['tanggal'] == tanggal:
            if not (selesai <= e['mulai'] or mulai >= e['selesai']):
                return e
    return None

def tambah_event():
    print("=== Tambah Agenda Acara ===")

    nama = input("Nama Acara: ").strip().title()
    tanggal = input("Tanggal (DD-MM-YYYY): ").strip()
    mulai = input("Jam Mulai (HH:MM): ").strip()
    selesai = input("Jam Selesai (HH:MM): ").strip()
    lokasi = input("Lokasi/Ruangan: ").strip().title()
    pj = input("Penanggung Jawab: ").strip().title()

    bentrok = cek_bentrok(tanggal, mulai, selesai)
    if bentrok:
        print("!!! Jadwal Bentrok Dengan Acara !!!")
        print("-", bentrok['nama'], "(", bentrok['mulai'], "-", bentrok['selesai'], ") di", bentrok['lokasi'])
        return

    event_id = generate_id()

    event = {
        "id": event_id,
        "nama": nama,
        "tanggal": tanggal,
        "mulai": mulai,
        "selesai": selesai,
        "lokasi": lokasi,
        "pj": pj
    }

    events.append(event)
    save_data()
    print("Acara berhasil ditambahkan! ID:", event_id)

def lihat_event():
    if not events:
        print("Belum ada acara.")
        return

    print("=== Daftar Agenda Acara ITK ===")
    sorted_events = sort_events(events)

    for i, e in enumerate(sorted_events):
        print(str(i+1) + ".", "[" + e['id'] + "]", e['nama'])
        print("   Tanggal :", e['tanggal'])
        print("   Waktu   :", e['mulai'], "-", e['selesai'])
        print("   Lokasi  :", e['lokasi'])
        print("   PJ      :", e['pj'])
        print("")


def hapus_event():
    lihat_event()
    event_id = input("Masukkan ID acara yang dihapus: ").strip().upper()

    for e in events:
        if e["id"] == event_id:
            events.remove(e)
            save_data()
            print("Acara berhasil dihapus!")
            return

    print("ID acara tidak ditemukan!")

def edit_event():
    lihat_event()
    event_id = input("Masukkan ID acara yang diedit: ").strip().upper()

    for idx, acara in enumerate(events):
        if acara["id"] == event_id:
            print("Kosongkan jika tidak ingin mengubah.")

            nama = input("Nama Acara [" + acara['nama'] + "]: ")
            tanggal = input("Tanggal [" + acara['tanggal'] + "]: ")
            mulai = input("Jam Mulai [" + acara['mulai'] + "]: ")
            selesai = input("Jam Selesai [" + acara['selesai'] + "]: ")
            lokasi = input("Lokasi [" + acara['lokasi'] + "]: ")
            pj = input("Penanggung Jawab [" + acara['pj'] + "]: ")

            nama = nama or acara['nama']
            tanggal = tanggal or acara['tanggal']
            mulai = mulai or acara['mulai']
            selesai = selesai or acara['selesai']
            lokasi = lokasi or acara['lokasi']
            pj = pj or acara['pj']

            bentrok = cek_bentrok(tanggal, mulai, selesai, skip_index=idx)
            if bentrok:
                print("!!! Jadwal Bentrok Dengan Acara !!!")
                print("-", bentrok['nama'], "(", bentrok['mulai'], "-", bentrok['selesai'], ") di", bentrok['lokasi'])
                return

            acara.update({
                "nama": nama,
                "tanggal": tanggal,
                "mulai": mulai,
                "selesai": selesai,
                "lokasi": lokasi,
                "pj": pj
            })

            save_data()
            print("Acara berhasil diedit!")
            return

    print("ID acara tidak ditemukan!")

def cari_event():
    kata = input("Masukkan kata kunci nama atau ID acara: ").strip().lower()
    hasil = []

    for e in events:
        if kata in e['nama'].lower() or kata in e['id'].lower():
            hasil.append(e)

    if not hasil:
        print("Tidak ada acara yang cocok.")
        return

    print("=== Hasil Pencarian ===")
    for e in hasil:
        print("-", "[" + e['id'] + "]", e['nama'], "|", e['tanggal'], "|", e['mulai'] + "-" + e['selesai'], "|", e['lokasi'])


def filter_event():
    print("Filter berdasarkan:")
    print("1. Tanggal")
    print("2. Lokasi")

    pilih = input("Pilih: ")

    if pilih == "1":
        tgl = input("Masukkan tanggal (DD-MM-YYYY): ")
        hasil = [e for e in events if e['tanggal'] == tgl]

    elif pilih == "2":
        loc = input("Masukkan lokasi: ").lower()
        hasil = [e for e in events if loc in e['lokasi'].lower()]

    else:
        print("Pilihan tidak valid!")
        return

    if not hasil:
        print("Tidak ada acara ditemukan.")
        return

    print("=== Hasil Filter ===")
    for e in hasil:
        print("-", "[" + e['id'] + "]", e['nama'], "|", e['tanggal'], "|", e['mulai'] + "-" + e['selesai'], "|", e['lokasi'])

def reminder_acara():
    if not events:
        print("Belum ada acara.")
        return

    sorted_events = sort_events(events)
    terdekat = sorted_events[0]

    print("=== Reminder Acara Terdekat ===")
    print("ID      :", terdekat['id'])
    print("Nama    :", terdekat['nama'])
    print("Tanggal :", terdekat['tanggal'])
    print("Waktu   :", terdekat['mulai'], "-", terdekat['selesai'])
    print("Lokasi  :", terdekat['lokasi'])
    print("PJ      :", terdekat['pj'])

def menu():
    while True:
        print("================================================")
        print(" EVENT PLANNER – INSTITUT TEKNOLOGI KALIMANTAN")
        print(" Pengelola Agenda & Kegiatan Mahasiswa ITK")
        print("================================================")
        print("1. Tambah Acara")
        print("2. Lihat Acara")
        print("3. Edit Acara")
        print("4. Hapus Acara")
        print("5. Cari Acara")
        print("6. Filter Acara")
        print("7. Reminder Acara Terdekat")
        print("8. Keluar")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            tambah_event()
        elif pilihan == "2":
            lihat_event()
        elif pilihan == "3":
            edit_event()
        elif pilihan == "4":
            hapus_event()
        elif pilihan == "5":
            cari_event()
        elif pilihan == "6":
            filter_event()
        elif pilihan == "7":
            reminder_acara()
        elif pilihan == "8":
            print("Terima kasih telah menggunakan Event Planner ITK!")
            break
        else:
            print("Pilihan tidak valid!")

load_data()
menu()
