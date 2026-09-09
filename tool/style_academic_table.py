"""Apply booktabs-style borders to the native table on slide seven."""
from pathlib import Path
import sys,zipfile,xml.etree.ElementTree as ET
target=Path(sys.argv[1]).resolve()
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
for prefix,uri in ns.items(): ET.register_namespace(prefix,uri)
a='{'+ns['a']+'}'
with zipfile.ZipFile(target) as z:
    contents={info.filename:(info,z.read(info.filename)) for info in z.infolist()}
name='ppt/slides/slide7.xml'
slide=ET.fromstring(contents[name][1])
rows=slide.findall('.//a:tbl/a:tr',ns)
assert len(rows)==4
for row_index,row in enumerate(rows):
    for cell in row.findall('a:tc',ns):
        props=cell.find('a:tcPr',ns)
        assert props is not None
        for side in ('lnL','lnR','lnT','lnB'):
            old=props.find(a+side)
            if old is not None: props.remove(old)
            border=ET.Element(a+side,{'w':'12700'})
            # Open sides, top rule, header rule, and final bottom rule.
            visible=(side=='lnT' and row_index==0) or (side=='lnB' and row_index in (0,3))
            if visible:
                fill=ET.SubElement(border,a+'solidFill')
                ET.SubElement(fill,a+'srgbClr',{'val':'A8B1BA'})
                ET.SubElement(border,a+'prstDash',{'val':'solid'})
            else: ET.SubElement(border,a+'noFill')
            props.insert(0,border)
contents[name]=(contents[name][0],ET.tostring(slide,encoding='utf-8',xml_declaration=True))
temporary=target.with_suffix('.styled.pptx')
with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for info,data in contents.values():z.writestr(info,data)
temporary.replace(target)
