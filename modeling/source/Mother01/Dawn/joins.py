from pathlib import Path
base=Path(__file__).parent.parent
src=(base/'arc_test.py').read_text(encoding='utf8').replace('Path(__file__).parent','base').replace('list(core.all_objects)',"list(core.all_objects)+list(b.data.collections['02  /  腹甲与维修通道'].all_objects)")
exec(src)
