"""Audit struktur katalog NutriKos; tidak mengubah file atau menghitung gizi."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

PATH = Path(__file__).resolve().parent / 'data' / 'katalog_bahan.json'
KATEGORI = {'Makanan pokok', 'Lauk hewani', 'Lauk nabati', 'Sayuran',
            'Buah-buahan', 'Susu', 'Minuman', 'Bumbu dan pelengkap'}
WAJIB = {'id', 'nama', 'kategori', 'alias', 'satuan', 'sumber', 'kode_sumber',
         'url_sumber', 'status_sumber', 'versi_skema', 'kondisi_pengolahan',
         'status_verifikasi', 'status_satuan'}


def audit(path):
    with path.open(encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError('Katalog harus berupa daftar JSON.')
    errors = []
    ids, names, categories, sources, states = (Counter() for _ in range(5))
    for n, row in enumerate(data, 1):
        if not isinstance(row, dict):
            errors.append(f'Entri {n} bukan objek JSON.')
            continue
        ident = row.get('id')
        label = f'Entri {n} ({ident})'
        missing = WAJIB - row.keys()
        if missing:
            errors.append(f'{label}: atribut kurang: {sorted(missing)}')
        if not isinstance(ident, str) or not re.fullmatch(r'BHN-\d{3}', ident):
            errors.append(f'{label}: format ID tidak valid.')
        else:
            ids[ident] += 1
        name = row.get('nama')
        if not isinstance(name, str) or not name.strip():
            errors.append(f'{label}: nama kosong/tidak valid.')
        else:
            names[' '.join(name.casefold().split())] += 1
        cat = row.get('kategori')
        if not isinstance(cat, str) or cat not in KATEGORI:
            errors.append(f'{label}: kategori tidak dikenal.')
        else:
            categories[cat] += 1
        for key in ('alias', 'satuan'):
            values = row.get(key)
            if (not isinstance(values, list) or (key == 'satuan' and not values)
                    or any(not isinstance(v, str) or not v.strip() for v in values)):
                errors.append(f'{label}: {key} tidak valid.')
        if row.get('versi_skema') != 2:
            errors.append(f'{label}: versi skema bukan 2.')
        source = [row.get(k) for k in ('sumber', 'kode_sumber', 'url_sumber')]
        present = [isinstance(v, str) and bool(v.strip()) for v in source]
        if any(present) and not all(present):
            errors.append(f'{label}: metadata referensi tidak lengkap.')
        if all(present):
            if not source[2].startswith(('https://', 'http://')):
                errors.append(f'{label}: URL sumber tidak valid.')
            sources['Ada metadata referensi'] += 1
        else:
            sources['Belum ada referensi spesifik'] += 1
        states[str(row.get('status_verifikasi'))] += 1
    for label, counts in [('ID', ids), ('Nama', names)]:
        for value, count in counts.items():
            if count > 1:
                errors.append(f'{label} duplikat: {value} ({count} kali)')
    if len(data) != 250:
        errors.append(f'Jumlah entri {len(data)}, target 250.')
    print(f'Total entri: {len(data)} | ID unik: {len(ids)} | Nama unik: {len(names)}')
    for title, counts in [('Kategori', categories), ('Referensi', sources), ('Status verifikasi', states)]:
        print(f'\n{title}:')
        for key, count in sorted(counts.items()):
            print(f'  {key}: {count}')
    print(f'\nJumlah masalah struktur: {len(errors)}')
    for error in errors:
        print('  -', error)
    print('GAGAL' if errors else 'LULUS: pemeriksaan struktur katalog.')
    print('Catatan: audit ini tidak membuktikan validitas ilmiah referensi atau isi URL.')
    return not errors


if __name__ == '__main__':
    try:
        sys.exit(0 if audit(Path(sys.argv[1]) if len(sys.argv) > 1 else PATH) else 1)
    except (OSError, ValueError) as exc:
        print(f'GAGAL: {exc}')
        sys.exit(1)
