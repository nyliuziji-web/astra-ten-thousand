"""Conform the developed takes to one timeline. The 4K picture is never re-encoded.

python src/master.py --mix printA --test R      # a screening with sound
python src/master.py --mix printA --release    # 4K with text, clean and HD
"""
from pathlib import Path
import json,os,subprocess as sp,argparse,hashlib,wave
from cut import cut,frames,FPS
from locations import ROOT,CACHE,VAULT
from lines import verse,srt
from score.theatre import DRY,RATE,LENGTH
from mixdown import measure
TITLE="我，及我的一万种可能"
TITLE_EN="Ten Thousand Ways to Be Me"
DIR=ROOT/'film'
SUB=DIR/'字幕'
MUSIC=ROOT/'music'
QA=ROOT/'qa'
MASTER=DIR/(TITLE+'_4K.mp4')
CLEAN=DIR/(TITLE+'_4K净版.mp4')
HD=DIR/(TITLE+'_HD.mp4')
MIX=MUSIC/(TITLE+'_立体声.wav')
names=dict(orchestra='01 乐队',machinery='02 机构与翅',air='03 空气与雨',word='04 声带、花与钟')
SRC=Path(__file__).parent
def cmd(*args):
    return [str(x) for x in args]
def output(*args):
    return sp.check_output(cmd(*args)).decode('utf8')
def ff(*args):
    sp.check_call(cmd('ffmpeg','-nostdin','-y','-hide_banner','-v','error','-xerror',*args))
def probe(file):
    return json.loads(output('ffprobe','-v','error','-show_streams','-show_format','-show_data_hash','sha256','-of','json',file))
def digest(file):
    with open(file,'rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def has_words(k):return any(s<cut[k][1] and e>cut[k][0] for s,e,_,_ in verse)
def inspected_video(st,num,small=False,camera=False):
    assert st['codec_name']==('h264' if small else 'hevc'),st
    assert st['codec_tag_string']==('avc1' if small else 'hvc1')
    assert (st['width'],st['height'])==((1920,800) if small else (3840,1600))
    assert st['time_base']=='1/24000' and st['start_pts']==0
    assert int(st['nb_frames'])==num and int(st['duration_ts'])==num*1000
    assert st['r_frame_rate']==st['avg_frame_rate']=='24/1'
    assert st['pix_fmt']==('yuv420p' if small else 'yuv420p10le')
    assert st['color_space']=='bt709'
    for key in ['color_primaries','color_transfer']:
        if camera:assert st.get(key,'bt709')=='bt709'
        else:assert st[key]=='bt709'
    assert st['color_range']=='tv'
def assemble(name,dest,shots,subtitles=False,clean=False,default='rush',alternative='quiet'):
    assert not (subtitles and len(shots)!=len(cut))
    for i,k in enumerate(shots):
        if i:assert cut[shots[i-1]][1]==cut[k][0]
    start,end=cut[shots[0]][0],cut[shots[-1]][1]
    plan=CACHE/'conform'
    dest.parent.mkdir(exist_ok=True,parents=True)
    plan.mkdir(exist_ok=True,parents=True)
    listpath=plan/(dest.stem+'.ffconcat')
    rows=['ffconcat version 1.0']
    header=None
    for k in shots:
        pick=alternative if clean and has_words(k) else default
        src=(CACHE/pick/(k+'.mp4')).resolve()
        st=probe(src)['streams'][0]
        inspected_video(st,frames(k),camera=True)
        if header and header!=st['extradata_hash']:raise ValueError('Incompatible codec headers at '+k)
        header=st['extradata_hash']
        safe=src.as_posix().replace("'","'\\''")
        rows+=["file '"+safe+"'",'duration %.6f'%(frames(k)/FPS)]
    # Windows ffconcat reads UTF-8 without a BOM.
    listpath.write_text('\n'.join(rows)+'\n',encoding='utf8')
    mix=DRY/name/'mix.wav'
    with wave.open(str(mix),'rb') as w:
        assert w.getnchannels()==2 and w.getframerate()==RATE
        assert w.getnframes()==RATE*LENGTH and w.getsampwidth()==3
    tmp=dest.with_suffix('.wip.mp4')
    args=['-safe','0','-f','concat','-i',listpath,'-ss',str(start),'-t',str(end-start),'-i',mix]
    if subtitles:
        SUB.mkdir(exist_ok=True,parents=True)
        for lang in ['zh','en']:
            path=SUB/(TITLE+'.'+lang+'.srt')
            path.write_text(srt(lang),encoding='utf8')
            args+=['-f','srt','-i',path]
    args+=['-map','0:v:0','-map','1:a:0','-map_metadata','-1','-c:v','copy','-tag:v','hvc1',
           # NVENC gives the matrix and video range but can omit primaries and
           # transfer labels. Fix both VUI and container while copying payloads.
           '-bsf:v','hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
           '-color_primaries:v','bt709','-color_trc:v','bt709','-colorspace:v','bt709','-color_range:v','tv',
           '-c:a','aac','-b:a','384k','-ar','48000','-ac','2',
           '-metadata','title='+TITLE,'-metadata','artist=Astra','-metadata:s:a:0','language=zho',
           '-metadata:s:a:0','handler_name=Stereo']
    if subtitles:
        args+=['-map','2:s:0','-map','3:s:0','-c:s','mov_text']
        for i,(lang,label) in enumerate([('zho','简体中文'),('eng','English')]):
            args+=['-metadata:s:s:'+str(i),'language='+lang,'-metadata:s:s:'+str(i),'handler_name='+label,
                   '-disposition:s:'+str(i),'0']
    ff(*args,'-video_track_timescale','24000','-movflags','+faststart+write_colr',tmp)
    inspected_video(probe(tmp)['streams'][0],(end-start)*24)
    if subtitles:
        from text_tracks import opt_in
        print('TEXT TRACKS',opt_in(tmp),flush=True)
    os.replace(tmp,dest)
    print('ASSEMBLED',dest.name,('%.1f MiB'%(dest.stat().st_size/2**20)),flush=True)
def downconvert(src=MASTER,dest=HD):
    tmp=dest.with_suffix('.wip.mp4')
    vf='scale=1920:800:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p'
    ff('-threads','6','-i',src,'-map','0:v:0','-map','0:a:0','-vf',vf,
       '-filter_threads','3','-c:v','libx264','-threads:v','10','-preset','slow','-crf','14','-g','48',
       '-pix_fmt','yuv420p','-profile:v','high','-level:v','4.1','-maxrate','44M','-bufsize','60M',
       '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
       '-c:a','copy','-video_track_timescale','24000','-movflags','+faststart+write_colr',tmp)
    n=int(probe(src)['streams'][0]['nb_frames'])
    inspected_video(probe(tmp)['streams'][0],n,True)
    os.replace(tmp,dest)
    print('TRANSCODED',dest.name,round(dest.stat().st_size/2**20,1),'MiB',flush=True)
def packet(file,kind):
    c=output('ffprobe','-v','error','-select_streams',kind,'-show_packets','-show_entries','packet=pts,dts,duration,flags','-of','json',file)
    return json.loads(c)['packets']
def inspect(file,secs=LENGTH,small=False,subtitles=False,full=True):
    probe0=probe(file)
    video,audio,*others=probe0['streams']
    inspected_video(video,secs*24,small)
    assert abs(float(probe0['format']['duration'])-secs)<.003
    assert audio['codec_name']=='aac' and audio['channels']==2 and audio['sample_rate']=='48000'
    assert audio['time_base']=='1/48000' and audio['start_pts']==0
    assert abs(int(audio['duration_ts'])-secs*48000)<=1
    assert len(others)==(2 if subtitles else 0)
    if subtitles:
        assert all(o['codec_name']=='mov_text' and o['disposition']['default']==0 for o in others)
        assert [o['tags']['language'] for o in others]==['zho','eng']
    # No dropped pictures, duplicate presentation times or holes at splices.
    vs=packet(file,'v:0')
    assert sorted(k['pts'] for k in vs)==list(range(0,secs*24000,1000))
    assert all(x['dts']+1000==y['dts'] for x,y in zip(vs,vs[1:]))
    packets=packet(file,'a:0')
    assert all(x['pts']+x['duration']==y['pts'] for x,y in zip(packets,packets[1:]))
    if full:ff('-threads','8','-i',file,'-map','0:v:0','-map','0:a:0','-f','null','-')
    sound=measure(file)
    result=dict(file=file.name,bytes=file.stat().st_size,duration=secs,frames=len(vs),
         resolution=[video['width'],video['height']],fps=video['avg_frame_rate'],colour=video['color_space'],
         video=video['codec_name'],pixel=video['pix_fmt'],bitrate=int(video['bit_rate']),
         audio=audio['codec_name'],sampleRate=48000,channels=audio['channels'],durationSamples=int(audio['duration_ts']),
         texts=[o['tags']['language'] for o in others],decode=full,sha256=digest(file),meter=sound)
    if subtitles:
        from text_tracks import verify
        result['subtitleCheck']=verify(file)
    print('CHECKED',result,flush=True)
    if secs==LENGTH:
        assert sound['input_tp']<-.95 and abs(sound['input_i']+15.5)<.35
    return result
def export_sound(name):
    import shutil
    src=DRY/name
    ST=MUSIC/'分轨'
    ST.mkdir(exist_ok=True,parents=True)
    targets=[(src/'mix.wav',MIX)]
    for k,v in names.items():
        if (src/(k+'.wav')).is_file():targets.append((src/(k+'.wav'),ST/(v+'.wav')))
    for file,dest in targets:
        tmp=dest.with_suffix('.wip.wav')
        shutil.copyfile(file,tmp)
        assert digest(file)==digest(tmp)
        os.replace(tmp,dest)
    print('PRINTED',len(targets),'PCM files',flush=True)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--mix',default='printA')
    ap.add_argument('--rush',default='rush');ap.add_argument('--quiet',default='quiet')
    ap.add_argument('--test',help='All shots with this prefix, e.g. R')
    ap.add_argument('--release',action='store_true')
    ap.add_argument('--sound',action='store_true')
    ap.add_argument('--inspect',action='store_true')
    ap.add_argument('--hd',action='store_true')
    a=ap.parse_args()
    options=dict(default=a.rush,alternative=a.quiet)
    if a.test:
        keys=[k for k in cut if k.startswith(a.test)]
        file=CACHE/'conform'/('screen_'+a.test+'.mp4')
        assemble(a.mix,file,keys,**options)
        n=sum(frames(k) for k in keys)
        inspect(file,n//24)
    if a.release:
        assemble(a.mix,MASTER,list(cut),**options)
        assemble(a.mix,CLEAN,list(cut),True,True,**options)
    if a.hd or a.release:downconvert()
    if a.sound or a.release:export_sound(a.mix)
    if a.inspect or a.release:
        QA.mkdir(parents=True,exist_ok=True)
        ledger=[inspect(MASTER),inspect(CLEAN,subtitles=True),inspect(HD,small=True)]
        (QA/'masters.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
