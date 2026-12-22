import sqlite3, os, json, base64, ctypes
from ctypes import wintypes

def dpapi_decrypt(encrypted_data):
    class DATA_BLOB(ctypes.Structure):
        _fields_ = [('cbData', wintypes.DWORD), ('pbData', ctypes.POINTER(ctypes.c_byte))]
    data_in = DATA_BLOB(len(encrypted_data), ctypes.cast(ctypes.create_string_buffer(encrypted_data), ctypes.POINTER(ctypes.c_byte)))
    data_out = DATA_BLOB()
    ok = ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(data_in), None, None, None, None, 0, ctypes.byref(data_out)
    )
    if not ok:
        return None
    result = bytes(data_out.pbData[:data_out.cbData])
    ctypes.windll.kernel32.LocalFree(data_out.pbData)
    return result

db_path = r'C:\Users\linkang\.xhs-profile\Default\Network\Cookies'
con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
cur = con.cursor()
# Check if value is plaintext (non-encrypted have empty encrypted_value)
cur.execute("SELECT host_key, name, value, LENGTH(encrypted_value) FROM cookies WHERE host_key LIKE '%xiaohongshu%' LIMIT 10")
rows = cur.fetchall()
for r in rows:
    print(f'host={r[0]}, name={r[1]}, value={str(r[2])[:40]}, enc_len={r[3]}')
con.close()
