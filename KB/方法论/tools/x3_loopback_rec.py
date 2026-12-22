# -*- coding: utf-8 -*-
"""录系统声音（WASAPI loopback），给 x3_game_rec 的无声录屏配上声音。用来验嘴型、配音、混音。

为什么要它：x3_game_rec 截的是 GameView 的画面，不带声音；ffmpeg 的 dshow 在本机找不到可录的音频设备。
依赖：pip install pyaudiowpatch（11-17 装了）。录的是「默认输出设备」的 loopback。Unity 要把 Mute Audio 关掉
（`EditorUtility.audioMasterMute=false`，录完恢复原值）。

对时：开录时把第一块音频的墙钟时间（time.time()）写进 <wav>.json。用 sync_unity() 在同一次调用里取
Unity 的 realtimeSinceStartup 和 DateTime.UtcNow，就能把 x3_game_rec 帧文件名里的 realtimeSinceStartup 换算到墙钟。
mux() 按这个对齐把声音贴到 rec.build 出的 mp4 上。实测对时误差约为 bridge 往返的一半（<0.05s），以及 WASAPI 缓冲（约 10~20ms）。

用法（库）：
  p = loop.start(wav)            # 后台子进程开录，返回 Popen
  sync = loop.sync_unity()       # {'rt':Unity秒,'wall':墙钟秒}
  ... rec.start / 驱动 / rec.stop / rec.build(frames_dir, video.mp4) ...
  loop.stop(p, wav)
  loop.mux(frames_dir, video.mp4, wav, sync, out.mp4)
命令行：python x3_loopback_rec.py rec <wav>   （录到 <wav>.stop 文件出现为止；子进程入口）
"""
import json, os, subprocess, sys, time, wave, glob

HERE = os.path.dirname(os.path.abspath(__file__))


def _rec(wav):
    import pyaudiowpatch as pa
    p = pa.PyAudio()
    w = p.get_host_api_info_by_type(pa.paWASAPI)
    out = p.get_device_info_by_index(w['defaultOutputDevice'])
    dev = next(d for d in p.get_loopback_device_info_generator() if out['name'] in d['name'])
    ch, sr = dev['maxInputChannels'], int(dev['defaultSampleRate'])
    wf = wave.open(wav, 'wb'); wf.setnchannels(ch); wf.setsampwidth(2); wf.setframerate(sr)
    meta = {'device': dev['name'], 'sr': sr, 'ch': ch, 'first_wall': None}
    st = p.open(format=pa.paInt16, channels=ch, rate=sr, input=True, input_device_index=dev['index'], frames_per_buffer=1024)
    stopf = wav + '.stop'
    # ☠ WASAPI loopback 在系统没声音时不出数据块（read 会阻塞），所以「首块墙钟」不等于开录时刻。
    #    每块都按墙钟补静音：期望样本数 = (now - t0) * sr，不足的补 0，这样 wav 第 0 个样本 = t0。
    t0 = time.time(); meta['first_wall'] = t0; written = 0
    json.dump(meta, open(wav + '.json', 'w'))
    while not os.path.exists(stopf):
        avail = st.get_read_available()
        if avail > 0:
            data = st.read(avail, exception_on_overflow=False)
            n = len(data) // (2 * ch)
            due = int((time.time() - t0) * sr)
            gap = due - n - written
            if gap > sr // 50:  # 缺口 >20ms 才补（正常抖动不补）
                wf.writeframes(b'\0' * gap * 2 * ch); written += gap
            wf.writeframes(data); written += n
        else:
            due = int((time.time() - t0) * sr)
            if due - written > sr // 10:  # 静默 >100ms：补到当前
                gap = due - written; wf.writeframes(b'\0' * gap * 2 * ch); written += gap
            time.sleep(0.005)
    st.stop_stream(); st.close(); p.terminate(); wf.close()
    meta['samples'] = written; json.dump(meta, open(wav + '.json', 'w'))


def start(wav):
    for f in (wav, wav + '.stop', wav + '.json'):
        if os.path.exists(f):
            os.remove(f)
    pr = subprocess.Popen([sys.executable, os.path.abspath(__file__), 'rec', wav])
    for _ in range(100):
        if os.path.exists(wav + '.json'):
            return pr
        time.sleep(0.05)
    raise RuntimeError('loopback 未启动')


def stop(pr, wav):
    open(wav + '.stop', 'w').close()
    pr.wait(timeout=30)
    os.remove(wav + '.stop')
    return json.load(open(wav + '.json'))


def sync_unity():
    sys.path.insert(0, HERE)
    import x3_actv_shot as s
    t = time.time()
    r = s.call('return UnityEngine.Time.realtimeSinceStartup.ToString("R")+"|"+((System.DateTime.UtcNow-new System.DateTime(1970,1,1)).TotalSeconds).ToString("R");')[0]
    rt, wall = r.split('|')
    return {'rt': float(rt), 'wall': float(wall), 'py_wall': t}


def mux(frames_dir, video_mp4, wav, sync, out_mp4):
    """视频第 0 帧 = 第一张帧文件的 realtimeSinceStartup ⇒ 墙钟 = wall - rt + 帧rt；音频偏移 = 这个墙钟 - wav 首样本墙钟。"""
    fs = sorted(glob.glob(os.path.join(frames_dir, 'f_*.jpg')))
    f0 = int(os.path.basename(fs[0])[2:14]) / 1000.0
    v0_wall = sync['wall'] - sync['rt'] + f0
    meta = json.load(open(wav + '.json'))
    off = v0_wall - meta['first_wall']  # >0：音频要从 off 秒处开始取
    args = ['ffmpeg', '-v', 'error', '-y', '-i', video_mp4]
    args += (['-ss', '%.3f' % off, '-i', wav] if off >= 0 else ['-itsoffset', '%.3f' % (-off), '-i', wav])
    args += ['-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out_mp4]
    subprocess.run(args, check=True)
    return {'audio_offset_s': round(off, 3), 'out': out_mp4}


if __name__ == '__main__':
    if sys.argv[1] == 'rec':
        _rec(sys.argv[2])
