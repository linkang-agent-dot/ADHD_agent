"""Verify Google's exact archive metadata before extracting the portable D: NDK."""
import hashlib,json,zipfile
from pathlib import Path
from datetime import datetime
ROOT=Path(r'D:\gamelab_cache\tools')
DOWNLOAD=ROOT/'android-ndk-r23b-windows.zip.partial'
DEST=Path(r'D:\tools')
EXPECTED_SIZE=788638042
EXPECTED_SHA1='6e3fb50022c611a2b13d02f5de5c21cc7206a298'
def main():
    assert DOWNLOAD.stat().st_size==EXPECTED_SIZE, 'Download is incomplete'
    with DOWNLOAD.open('rb') as f:actual=hashlib.file_digest(f,'sha1').hexdigest()
    assert actual==EXPECTED_SHA1, 'Official SHA1 mismatch'
    with zipfile.ZipFile(DOWNLOAD) as z:
        assert all((DEST/n.filename).resolve().is_relative_to((DEST/'android-ndk-r23b').resolve()) for n in z.infolist()), 'Archive escaped its expected root'
        total=sum(n.file_size for n in z.infolist())
        import shutil
        assert shutil.disk_usage(DEST).free>total+4*1024**3, 'Keep at least 4GiB after extraction'
        z.extractall(DEST)
    ndk=DEST/'android-ndk-r23b';properties=(ndk/'source.properties').read_text(encoding='utf-8')
    assert '23.1.7779620' in properties
    assert (ndk/'toolchains/llvm/prebuilt/windows-x86_64/bin/clang++.exe').is_file()
    result={'at':datetime.now().astimezone().isoformat(),'official_metadata':'https://dl.google.com/android/repository/repository2-3.xml','official_url':'https://dl.google.com/android/repository/android-ndk-r23b-windows.zip','archive':str(DOWNLOAD),'bytes':EXPECTED_SIZE,'sha1':actual,'ndk':str(ndk),'extracted_bytes':total,'source_properties':properties,'c_installation_modified':False}
    (ROOT/'android-ndk-r23b-verified.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
