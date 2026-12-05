"""Verify bilingual coverage, frozen values, artifact hashes and recorded final QA; no microphone."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
RELEASE=ROOT/'materials/C/11_research_release'


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    language=json.loads((RELEASE/'language_coverage.json').read_text(encoding='utf-8'))
    for pair in language['document_pairs']:
        for key in ('english','chinese'):
            p=ROOT/pair[key]
            assert p.exists() and digest(p)==pair[key+'_sha256'],str(p)
    md=[p for b in (ROOT/'C_modem',ROOT/'materials/C') for p in b.rglob('*.md')]
    assert len(md)==2*len(language['document_pairs'])
    source=json.loads((RELEASE/'data/research_data.json').read_text(encoding='utf-8'))
    assert source['known_condition_recordings']==24 and source['unknown_distance_recordings']==1
    assert [(g['k'],g['n']) for g in source['distance_groups']]==[(6,6),(4,6),(0,6)]
    assert [(g['k'],g['n']) for g in source['volume_groups']]==[(3,3),(4,6),(3,3)]
    for name,expected in source['derived_data_sha256'].items():assert digest(RELEASE/'data'/name)==expected,name
    audit=json.loads((RELEASE/'qa/audit_summary.json').read_text(encoding='utf-8'))
    assert len(audit['checks'])==72 and not audit['failures']
    for item in audit['checks']:
        assert item['returncode']==0
        pdf=RELEASE/'figures'/Path(item['pdf'].replace('\\','/'))
        assert digest(pdf)==item['pdf_sha256'],str(pdf)
    fonts={}
    for lang in ('en','zh-CN'):
        for mode,floor in (('paper',9.5),('presentation',14.25)):
            q=RELEASE/'qa'/lang/mode
            texts=list(q.glob('*.text-audit.json'));collisions=list(q.glob('*.collision.json'));alignment=list(q.glob('*.alignment.json'))
            assert len(texts)==len(collisions)==len(alignment)==9
            minimum=min(json.loads(p.read_text(encoding='utf-8'))['minimum_found_pt'] for p in texts)
            assert minimum>=floor-1e-6,(lang,mode,minimum)
            fonts[f'{lang}/{mode}']=minimum
            for p in collisions:
                r=json.loads(p.read_text(encoding='utf-8'));assert r['summary']['fail']==r['summary']['warn']==0
            for p in alignment:
                r=json.loads(p.read_text(encoding='utf-8'));assert r['verdict']=='PASS',str(p)
            for stem in (RELEASE/'figures'/lang/mode).glob('*.pdf'):
                for ext in ('.svg','.png'):
                    assert stem.with_suffix(ext).is_file()
                if mode=='paper':assert stem.with_suffix('.tiff').is_file()
    doc=json.loads((RELEASE/'qa/document_render_audit.json').read_text(encoding='utf-8'))
    for r in doc:
        assert not r['layout_flags']
        assert r['minimum_text_font_pt']>=5
        assert digest(RELEASE/'reports'/r['file'])==r['pdf_sha256']
    immutable=json.loads((RELEASE/'qa/core_code_sha256.json').read_text(encoding='utf-8'))
    for name,expected in immutable.items():
        canonical=(ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        assert hashlib.sha256(canonical).hexdigest()==expected,name
    result={'document_pairs':len(language['document_pairs']),'figure_groups':9,'figure_pdf_variants':36,
            'figure_checks':72,'alignment_reports':36,'minimum_font_pt':fonts,
            'report_pages':{r['file']:r['pages'] for r in doc},'frozen_condition_recordings':24,
            'code_and_data_integrity':'PASS','microphone_opened':False}
    print(json.dumps(result,indent=2))
    (RELEASE/'qa/release_validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
