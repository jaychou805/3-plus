"""Read the TikTok 25% price column from the user's XLSX without editing it."""
import argparse
import json
from decimal import Decimal, ROUND_HALF_UP
from zipfile import ZipFile
from xml.etree import ElementTree as E

NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def lookup(path, sku):
    found=[]
    with ZipFile(path) as z:
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            strings=[''.join(x.itertext()) for x in E.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS)]
        wb=E.fromstring(z.read('xl/workbook.xml'))
        rels={x.attrib['Id']:x.attrib['Target'] for x in E.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        for sh in wb.find('m:sheets',NS):
            rid=sh.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
            target=rels[rid]
            target=target.lstrip('/') if target.startswith('/') else 'xl/'+target
            data={}
            for row in E.fromstring(z.read(target)).findall('m:sheetData/m:row',NS):
                cells={}
                for c in row:
                    v=c.find('m:v',NS); value=v.text if v is not None else ''
                    if c.attrib.get('t')=='s': value=strings[int(value)] if value else ''
                    if c.attrib.get('t')=='inlineStr': value=''.join(c.find('m:is',NS).itertext())
                    f=c.find('m:f',NS)
                    col=''.join(x for x in c.attrib['r'] if x.isalpha())
                    cells[col]={'cell':c.attrib['r'],'value':value,'formula':f.text if f is not None else None}
                data[int(row.attrib['r'])]=cells
            top=data.get(1,{}); second=data.get(2,{})
            price_cols=[col for col,c in top.items() if c['value'] in ('0.25','25%') and second.get(col,{}).get('value','').strip().lower()=='tiktok']
            key_cols=[col for col,c in top.items() if c['value'].strip() in ('组SKU','SKU','主SKU','子SKU')]
            for rowno,cells in data.items():
                if not any(cells.get(col,{}).get('value','').strip()==sku for col in key_cols): continue
                for col in price_cols:
                    cell=cells.get(col,{})
                    if not cell.get('value'): raise ValueError('Matched price cell has no saved result')
                    price=Decimal(cell['value']).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
                    found.append({'sku':sku,'sheet':sh.attrib['name'],'cell':cell['cell'],'usd':str(price),'raw_value':cell['value'],'formula':cell['formula'],'source':path})
    if len(found)!=1: raise ValueError(f'Expected one exact SKU and TikTok 25% price, found {len(found)}')
    return found[0]

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('sku')
    p.add_argument('--path', required=True, help='Absolute path to your ai定价.xlsx')
    args=p.parse_args()
    print(json.dumps(lookup(args.path,args.sku.strip()),ensure_ascii=False))

