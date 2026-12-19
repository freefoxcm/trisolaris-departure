from pathlib import Path
import hashlib,struct,zipfile,json,re
D=Path(__file__).resolve().parents[1]
tpl=(D.parent/'source'/'index.tpl').read_text(encoding='utf8')
tpl=tpl.replace('战略舰审片室','后甲板同机位对照')
html=tpl[:tpl.index('<div class="links">')]+"""<div class="links"><a href="Vigil-24-Pass13.blend">拍摄工程</a><a href="Reference.png">原始参考图</a><a href="Review.md">盲审记录</a></div></header>
<nav><div class="tabs" id="shots"><button>01　整舰</button><button>02　舰尾</button><button>03　舰艏</button></div><div class="tabs" id="modes"><button>第 11 轮</button><button>拖动对比</button><button>第 13 轮</button></div></nav>
<div class="layout"><section>
<figure id="stage" style="--clip:66%"><img id="after" src="r13/Wide.png" alt="第十三轮"><img id="before" src="r11/Wide.png" alt="第十一轮"><span class="tag" id="ta">第 11 轮</span><span class="tag" id="tb">第 13 轮</span><div id="bar"></div><input aria-label="拖动比较相同机位" id="slider" type="range" min="0" max="100" value="66"></figure>
<div class="line"><a id="left" href="r11/Wide.png" target="_blank">第 11 轮原图 ↗</a><small>1920 × 1080　/　F101</small><a id="right" href="r13/Wide.png" target="_blank">本版原图 ↗</a></div></section>
<aside><small id="num"></small><h2 id="title"></h2><p id="detail"></p><hr><strong>独立盲审　<span id="verdict"></span></strong><p id="notes"></p></aside></div>
<details><summary>第 12 轮中间稿 · 整舰与舰尾未通过</summary><p>接缝减少后，连续弧面显得过圆，前后细节密度变化突兀。第 13 轮重新引入大折面和局部机械细节。</p><div class="links"><a href="r12/Wide.png">整舰</a><a href="r12/Stern.png">舰尾</a><a href="r12/Bow.png">舰艏</a></div></details><details><summary>工程与画面检查</summary><p>两版均为第 101 帧，三个相机的位置、朝向和焦距一致。静帧关闭动态模糊。本轮使用 Cycles / AgX，每张最多 64 采样。三组尾流材质的动画值已逐帧检查，没有重渲视频。</p><p>工程打开时停在双舰画面。回到第 101 帧后，选择 24 A、24 B 或 24 C，再按 Ctrl + 小键盘 0 可查看静态机位。新外壳在集合 I「连续后肩与中脊」内，集合 H 包含三组体积尾流。</p></details>
<footer>VIGIL　24　 /　 BLENDER 5.2.3 LTS　 /　 CYCLES + AgX　 /　 11 → 13</footer></main>
<script>
const data=%DATA%,el=id=>document.getElementById(id),buttons=id=>[...el(id).querySelectorAll('button')]
let shot=0,mode=1
function show(){
const [file,name,cam,change,result,note]=data[shot]
for(const [group,n] of [['shots',shot],['modes',mode]])buttons(group).forEach((e,i)=>e.setAttribute('aria-pressed',i===n))
el('before').src=el('left').href='r11/'+file+'.png'
el('after').src=el('right').href='r13/'+file+'.png'
el('stage').style.setProperty('--clip',(mode===1?el('slider').value:mode===0?100:0)+'%')
el('bar').hidden=el('slider').hidden=mode!==1
el('ta').hidden=mode===2;el('tb').hidden=mode===0
el('title').textContent=name;el('num').textContent=cam;el('detail').textContent=change
el('verdict').textContent=result;el('verdict').className=result==='通过'?'stat':'no';el('notes').textContent=note
}
buttons('shots').forEach((e,i)=>e.onclick=()=>{shot=i;show()})
buttons('modes').forEach((e,i)=>e.onclick=()=>{mode=i;show()})
el('slider').oninput=()=>el('stage').style.setProperty('--clip',el('slider').value+'%')
show()
</script></body></html>"""
data=json.loads((D/'src'/'reviews.json').read_text(encoding='utf8'))
(D/'Review.html').write_text(html.replace('%DATA%',json.dumps(data,ensure_ascii=False)),encoding='utf8')
md="""# 望舒 24　/　第十三轮后肩改型

[第十一轮与本轮同机位对照](Review.html)　[独立双舰工程](Vigil-24-Pass13.blend)　[原始参考图](Reference.png)　[工程检查](check.json)

本次针对后半舰体做了两轮，每轮只输出三张 1920 × 1080 静帧。沿用第十一轮同一名独立审片者，事前只提供三帧、参考图和判定要求。复审保留此前审片上下文。以下为审片意见摘要。对照页的第十一轮图沿用原始文件，没有重新渲染。

## 第十二轮　·　未通过

[整舰](r12/Wide.png)　[舰尾](r12/Stern.png)　[舰艏](r12/Bow.png)

收掉后肩的方格色差与对齐接缝，改用连续弧面与纵向细金线。独立盲审认为整舰与舰尾未通过，舰艏通过。后肩高光太圆，机舱壳的格栅和贯穿黄线显得过于简单，舰腰与前甲板之间的细节密度变化过于突然。

## 第十三轮　·　复审通过

保留完整底壳，收紧外沿转角。将散热槽、检修口和管道集中在几处折面与翼根，黄线改成与前甲板呼应的局部双条。三个机位均通过，复审到此停止。当前景别下，残留的重复细节主要集中在舰尾两侧格栅和管线支架。\n"""
for file,name,cam,change,result,note in data:
 md+=f'\n## {name}　·　{result}\n\n[第十一轮](r11/{file}.png)　[第十三轮](r13/{file}.png)　{cam}\n\n{change}\n\n盲审意见　{note}\n'
md+="""
## 使用与验证

工程为 Blender 5.2.3 LTS，Cycles / OptiX，AgX 中高对比度。本轮采用 64 采样上限，三帧均在第 101 帧关闭动态模糊后输出。工程保存时保留原动态模糊并停在双舰同框的第 190 帧。复查静帧时先切到第 101 帧，选择 24 A、24 B 或 24 C 相机后按 Ctrl + 小键盘 0。三个静态相机都未加入剪辑。

I 集合中的「艉肩整体外壳」和「一体式中脊座」为重建的主体。原先的方格装甲改为沿船身延伸的连续折面，新的散热井、内凹通廊、尾翼连接处与短黄标可分组编辑。局部接缝与检修盖保留。F 集合包含舰艏与肩翼，G 包含推进舱，H 包含三股尾流。禁用 H 的渲染可单独隐藏喷流，E 内的局部反射照明仍然保留。三股尾流为程序化影视体积效果，未进行流体求解。

重新载入后未发现外链，基础网格 275,916 面，未检出开放边、非流形边和顶点、绕序冲突或退化面。检查不涵盖全部修改器求值后的拓扑或任意零件间的相交。不计尾流与雾，实体外接尺寸约为长 599.14 米、宽 232.39 米、高 166.17 米。

逐帧核对了 228 帧的摄影机矩阵、焦距和焦点距离，校验值与原片工程一致。第 101 帧的三台静态相机也与第十一轮逐台核对了矩阵、焦距和对焦距离，校验值一致。三股尾流的程序材质都有 228 个不同的位移值。本次没有渲染视频，未验收连续播放效果。第十一轮工程、原有成片和完整舰队副本均保持原样。
"""
(D/'Review.md').write_text(md,encoding='utf8')
files=['Vigil-24-Pass13.blend','Review.html','Review.md','Reference.png','check.json']+[f'r{r}/{row[0]}.png' for r in (11,13,12) for row in data]
for f in files[5:]:
 with (D/f).open('rb') as fp:assert struct.unpack('>II',fp.read(24)[16:24])==(1920,1080)
assert all(f in files for f in re.findall(r'\]\(([^)]+)\)',md))
def digest(path):
 with path.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
for f in files[5:8]:assert digest(D/f)==digest(D.parent/'Pass11'/f)
(D/'SHA256.txt').write_text(''.join(digest(D/f)+'  '+f+'\n' for f in files))
target=D/'Vigil-24-Pass13.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_STORED) as out:
 for f in files+['SHA256.txt']:out.write(D/f,'Vigil-24-Pass13/'+f)
with zipfile.ZipFile(target) as z:assert z.testzip() is None
print(target.stat().st_size)
