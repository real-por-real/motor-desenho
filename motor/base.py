#!/usr/bin/env python3
"""Vídeo-base do desenho (sem as camadas de cada rede): som (audio.py + mix.py: trilha a -6 dB da voz), -14 LUFS e H.264 de cada narração.
QA que reprova: duração = narração (+0,3 s), -14 LUFS (+-1), sem quadros pretos nem congelados, música a -6 dB da voz.
Uso: python3 motor/base.py <pasta-do-job>"""
import json, math, os, re, subprocess, sys
J = sys.argv[1]; os.makedirs(f'{J}/out', exist_ok=True)
run = lambda *a: subprocess.run(a, cwd=J, check=True, capture_output=True, text=True)
err = lambda *a: subprocess.run(a, cwd=J, capture_output=True, text=True).stderr
base = json.load(open(f'{J}/base.json')); tempo = json.load(open(f'{J}/work/tempo.json'))
problemas, qa = [], {'versoes': {}}
print(run('python3', 'audio.py').stdout.strip())
for voz in ('youtube', 'meta'):
    v = base['versoes'][voz]
    out = run('python3', 'mix.py', v['voz'], 'music.wav', 'sfx.wav').stdout
    m = re.search(r'music ([+-][\d.]+) dB vs voice \| sfx ([+-][\d.]+) dB', out)
    if not m or abs(float(m.group(1)) + 6) > 0.3: problemas.append(f'{voz}: música fora de -6 dB da voz')
    run('ffmpeg', '-v', 'error', '-y', '-i', 'mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '48000', '-ac', '2', f'mix-{voz}.wav')
    n = math.ceil((v['fimFala'] + 0.3) * 30); dur = n / 30; arq = f'out/base-{voz}.mp4'
    run('ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', 'frames/f%04d.jpg', '-i', f'mix-{voz}.wav', '-map', '0:v:0', '-map', '1:a:0', '-frames:v', str(n), '-t', f'{dur:.3f}',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', arq)
    d = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', arq).stdout)
    det = err('ffmpeg', '-i', arq, '-vf', 'freezedetect=n=0.0005:d=0.4,blackdetect=d=0.05', '-an', '-f', 'null', '-')
    lu = re.findall(r'I:\s+(-?[\d.]+) LUFS', err('ffmpeg', '-i', arq, '-af', 'ebur128', '-f', 'null', '-'))
    lufs = float(lu[-1]) if lu else None
    pr = []
    if abs(d - (v['fimFala'] + 0.3)) > 0.15: pr.append(f'duração {d:.2f} s, a fala termina em {v["fimFala"]:.2f} s')
    if 'freeze_start' in det: pr.append('trecho congelado')
    if 'black_start' in det: pr.append('trecho preto')
    if lufs is None or abs(lufs + 14) > 1: pr.append(f'volume {lufs} LUFS (alvo -14)')
    qa['versoes'][voz] = {'duracao': round(d, 3), 'lufs': lufs, 'problemas': pr}
    problemas += [f'{voz}: {p}' for p in pr]; print(f'{voz}: {d:.2f} s, {lufs} LUFS', '— QA ok' if not pr else f'— {pr}')
fr = max(0, min(int(base.get('capaQuadro', 60)), tempo['total'] - 1))
run('cp', f'frames/f{fr:04d}.jpg', 'out/capa.jpg')
qa['problemas'] = problemas; qa['aprovado'] = not problemas
json.dump(qa, open(f'{J}/out/qa-base.json', 'w'), ensure_ascii=False, indent=1)
if problemas: print('QA REPROVADO:', *problemas, sep='\n- '); sys.exit(1)
print('QA do vídeo-base aprovado.')
