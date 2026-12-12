"""Ekspor akun asesor SIAP. Jalankan python3 Ekspor_Akun_Asesor.py --help."""
import argparse
import csv
import os
import re
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

HEADERS = ["Provinsi sekolah", "Kabupaten/kota sekolah", "NPSN", "Nama satuan pendidikan",
           "Jenjang", "Metode", "Peran penugasan", "NIA", "Nama asesor", "Provinsi asesor",
           "Nama pengguna", "Identitas akun penugasan", "Status direktori", "Status akun",
           "Status sandi penugasan", "Pemeriksaan login NIA"]

QUERY = """
WITH slots AS (
    SELECT school, 'asesor' AS role, first AS nia FROM visit_teams
    UNION ALL
    SELECT school, 'asesor2', second FROM visit_teams
), keys_to_export AS (
    SELECT school, role FROM accounts WHERE role IN ('asesor','asesor2')
    UNION
    SELECT s.school,s.role FROM slots s JOIN accreditation_targets t ON t.school=s.school
    WHERE t.method='Uji Coba' AND coalesce(trim(s.nia),'')<>''
), directory AS (
    SELECT lower(nia) AS key_nia, count(*) AS matches, min(name) AS name,
           min(province) AS province, min(status) AS status
    FROM assessor_directory GROUP BY lower(nia)
)
SELECT t.province,t.district,k.school,coalesce(nullif(trim(t.name),''),sch.name),
       t.level,t.method,k.role,s.nia,coalesce(d.name,a.name),d.province,a.identifier,
       d.status,a.role,
       CASE WHEN coalesce(m.salt,'')<>'' AND coalesce(m.hash,'')<>'' THEN 1 ELSE 0 END,
       coalesce(d.matches,0)
FROM keys_to_export k
LEFT JOIN slots s ON s.school=k.school AND s.role=k.role
LEFT JOIN directory d ON d.key_nia=lower(s.nia) AND d.matches=1
LEFT JOIN accreditation_targets t ON t.school=k.school
LEFT JOIN accounts a ON a.school=k.school AND a.role=k.role
LEFT JOIN accounts sch ON sch.school=k.school AND sch.role='sekolah'
LEFT JOIN management_access m ON m.username=k.school AND m.role=k.role
ORDER BY t.province,k.school,k.role
"""

def format_row(row):
    province,district,school,title,level,method,role,nia,name,origin,ident,status,account,stored,matches = row
    key = (nia or '').casefold()
    ready = bool(key and matches == 1 and (status or '').strip().casefold() in ('aktif','terverifikasi')
                 and method == 'Uji Coba' and stored and account
                 and ident in (key, 'uji-' + school.casefold() + '-' + key))
    return [province,district,school,title,level,method,'Asesor 1' if role=='asesor' else 'Asesor 2',
            nia,name,origin,nia if ready else ident,ident,status,'Terdaftar' if account else 'Belum ada',
            'Tersimpan' if stored else 'Belum ditemukan','Memenuhi syarat' if ready else 'Periksa penugasan']

def service_schema():
    pid = subprocess.check_output(['systemctl','show','instrumen-sd-mi','-p','MainPID','--value'],text=True).strip()
    if pid.isdigit() and pid != '0':
        entries = Path('/proc',pid,'environ').read_bytes().split(b'\0')
        for entry in entries:
            if entry.startswith(b'SIAP_PG_SCHEMA='):
                return entry.split(b'=',1)[1].decode()
    raise ValueError('Skema layanan tidak ditemukan. Berikan --schema NAMA_SKEMA.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schema', help='Skema aktif SIAP. Otomatis dari layanan bila dijalankan sebagai root.')
    parser.add_argument('--database',default='siap_bsanp')
    parser.add_argument('--output',type=Path,help='Berkas baru .csv atau .xlsx. Excel memerlukan openpyxl.')
    args=parser.parse_args()
    schema=args.schema or os.environ.get('SIAP_PG_SCHEMA') or service_schema()
    if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',schema):raise ValueError('Nama skema tidak valid.')
    output=args.output or Path('Akun_Asesor_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.csv')
    if output.suffix.lower() not in ('.csv','.xlsx'):raise ValueError('Pilih .csv atau .xlsx.')
    if output.exists():raise FileExistsError(output)
    # Jalankan psql sebagai postgres melalui peer authentication pada VPS standar SIAP.
    cmd=['psql','-X','-q','-w','-v','ON_ERROR_STOP=1','-d',args.database]
    if os.geteuid()==0:cmd=['runuser','-u','postgres','--']+cmd
    sql=f'BEGIN READ ONLY; SET LOCAL search_path TO "{schema}"; COPY ({QUERY}) TO STDOUT WITH CSV; COMMIT;'
    with tempfile.TemporaryFile(mode='w+',encoding='utf-8',newline='') as data:
        subprocess.run(cmd,input=sql.encode(),stdout=data,check=True,env={**os.environ,'PGCLIENTENCODING':'UTF8'})
        data.seek(0)
        rows=[]
        for r in csv.reader(data):
            r[-2:]=map(int,r[-2:])
            rows.append(format_row(r))
    with tempfile.NamedTemporaryFile(dir=output.parent,delete=False) as tmp: temp=Path(tmp.name)
    try:
        if output.suffix.lower()=='.xlsx':
            from openpyxl import Workbook
            from openpyxl.styles import Font
            wb=Workbook(); ws=wb.active; ws.title='Akun asesor'; ws.append(HEADERS)
            for r in rows:
                ws.append(r)
                for c in ws[ws.max_row]:c.data_type='s'
            for c in ws[1]:c.font=Font(bold=True)
            ws.freeze_panes='D2'; ws.auto_filter.ref=ws.dimensions
            wb.save(temp)
        else:
            with temp.open('w',encoding='utf-8-sig',newline='') as f:
                w=csv.writer(f); w.writerow(HEADERS)
                for r in rows:
                    w.writerow(["'"+v if isinstance(v,str) and (v.lstrip().startswith(('=','+','-','@')) or v.startswith(('\t','\r','\n'))) else v for v in r])
        os.link(temp,output)
    finally:temp.unlink(missing_ok=True)
    print(f'{len(rows)} baris tersimpan di {output.resolve()}')
if __name__=='__main__':main()
