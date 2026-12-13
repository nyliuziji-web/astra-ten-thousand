"""Keep subtitles selectable but off on a clean MP4.

Our MP4 muxer enables the first subtitle even with -disposition:s:0 0.
Walk moov/trak/mdia/hdlr and clear ONLY track_enabled in the two timed
text track headers. Work on the temporary print. Do not change durations,
track IDs, chunk offsets or samples. Verify by reading the subtitle streams.
"""
from pathlib import Path
import json,subprocess as sp
from lines import srt

def boxes(f,begin,end):
    here=begin
    while here+8<=end:
        f.seek(here)
        size=int.from_bytes(f.read(4),'big')
        name=f.read(4)
        if size==1:size=int.from_bytes(f.read(8),'big')
        if size==0:size=end-here
        if not f.tell()<=here+size<=end:
            raise ValueError('Invalid box %r at %d'%(name,here))
        yield name,(f.tell(),here+size)
        here+=size
    if here!=end:raise ValueError('Incomplete box list')
def one(f,span,title):
    pairs=[bounds for tag,bounds in boxes(f,*span) if tag==title]
    if len(pairs)!=1:raise ValueError('expected one '+title.decode())
    return pairs[0]
def field(f,span,offset,n):
    assert span[0]+offset+n<=span[1]
    f.seek(span[0]+offset)
    return f.read(n)

def opt_in(print_path):
    path=Path(print_path)
    with path.open('r+b') as f:
        moov=one(f,(0,path.stat().st_size),b'moov')
        tracks=[span for name,span in boxes(f,*moov) if name==b'trak']
        text=[];other=[]
        for track in tracks:
            hdlr=one(f,one(f,track,b'mdia'),b'hdlr')
            kind=field(f,hdlr,8,4)
            if kind in (b'sbtl',b'text',b'subt'):
                head=one(f,track,b'tkhd')
                flags=field(f,head,0,4)
                assert flags[0] in (0,1)
                text.append((head[0]+3,flags[3]))
            else:
                other.append(kind)
        if len(text)!=2 or other!=[b'vide',b'soun']:
            raise ValueError('Unexpected track layout')
        for pos,byte in text:
            if byte&1:
                f.seek(pos)
                f.write(bytes([byte&254]))
    return verify(path)
def verify(name):
    args=['ffprobe','-v','error','-select_streams','s','-show_streams','-of','json',str(name)]
    streams=json.loads(sp.check_output(args))['streams']
    assert len(streams)==2
    reports=[]
    for i,(st,tag,lang) in enumerate(zip(streams,['zho','eng'],['zh','en'])):
        assert st['tags']['language']==tag and st['codec_name']=='mov_text'
        assert not (st['disposition']['default'] or st['disposition']['forced'])
        text=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(name),
                              '-map','0:s:%d'%i,'-f','srt','-']).decode('utf8').replace('\r','')
        if text.strip()!=srt(lang).strip():
            raise ValueError('subtitle round trip failed for '+lang)
        reports.append(dict(language=tag,cues=len(text.strip().split('\n\n')),opt_in=True,exact=True))
    return reports
