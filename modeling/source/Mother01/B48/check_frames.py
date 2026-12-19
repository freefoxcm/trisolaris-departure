from pathlib import Path
import json,struct,zlib,hashlib
d=Path(__file__).parent
frames=d/'frames'
digests=[]
for i in range(1,193):
    name=frames/f'{i:04d}.png'
    data=name.read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    assert struct.unpack('>II',data[16:24])==(1280,720)
    pos=8
    while pos<len(data):
        n=struct.unpack('>I',data[pos:pos+4])[0]
        assert zlib.crc32(data[pos+4:pos+n+8])==struct.unpack('>I',data[pos+n+8:pos+n+12])[0],i
        pos+=12+n
    assert pos==len(data) and data[-8:-4]==b'IEND',i
    digests.append(hashlib.sha256(data).hexdigest())
assert len(set(digests))==192
(d/'frames.sha256').write_text(''.join(f'{digest}  frames/{i+1:04d}.png\n' for i,digest in enumerate(digests)),encoding='utf8')
print('192 unique frames, PNG checks passed')
