"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-03/'
RELEASE='source-releases/us-title17-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
assert len(docs)==150 and registry['totalDocuments']==4611 and registry['distinctRetainedBodyHashes']==4582 and registry['documents']==load(ROOT/release['previousRelease']['newCatalogPath'])['documents']+docs
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='4ec694fbf24e05a7b905c130423aca28ffe92c571e7d0a9c8d33478864d07e20'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title17.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title17-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);oldmanifest=json.loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==17 and d['repository']=='world-law-us-03' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 17 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">'+escape(d['ownSectionEnactmentScope'])+'</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> '+escape(d['sourceExcerptReason'])+' <a href="'+escape(d['sourcePage'])+'">Official source</a> · <a href="'+escape(d['sourceData'])+'">Official source XML</a>.</p>'
 if d['retainedInlineFactualRepealNotices']:context+='<details class="source-facts"><summary>Source annotations</summary><p>Original repeal labels are retained as factual source annotations. Operative clauses, siblings and tails remain preserved; an entire mixed container is not classified as a repeal notice.</p></details>'
 if d.get('retainedInlineFactualActIdentifierReferences'):context+='<details class="source-facts"><summary>Source identifier presentation</summary><p>The bracketed Act identifier retains its original XML dash. This identifier is not a repeal notice. A separately recorded official HTML presentation comparison does not change the original paragraph, source characters or operative text.</p></details>'
 previous=d.get('crossExistingSameWordingDifferentContext')
 if previous:
  label='The same legislative text is classified in more than one code title; this is not a separate enactment.' if previous['contextClassification']=='same-enactment-different-code-classification' else 'The same wording appears in other statutory contexts.'
  context+='<p class="scope">'+label+' '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in previous['previousSources'])+'. Original identities, citations and context are retained; no extra unique wording is claimed.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)

languages={'ko':('','미국 법령'),'en':('en/','United States legislation'),'zh':('zh/','美国法律'),'es':('es/','Legislación de Estados Unidos')}
scopes={'ko':'Title 17 영어 원문 조문·판본 150건. 실정법 편이며 1947년 편찬·1976년 전면개정과 개별 후속 개정 인용을 구별합니다. 본문 없는 폐지·번호변경 표시 3건과 주석 내 조문 2개는 본문 수에서 제외합니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 이 배치에는 본문의 그림·표·수식이 없습니다. 전수 수록이나 현재 효력을 보증하지 않습니다.','en':'150 original English positive-law Title 17 code snapshots. The 1947 codification, 1976 entire revision and later legislative credits are distinct. Three empty repeal/renumbered blocks and two note-contained sections are not body pages. Notes and media are omitted at marked source positions; no normative media occurs in this release. No completeness or current-force certification.','zh':'第17编英语原文150份，为实定法。区分1947年编纂、1976年全面修订及后续立法引文。3个空废除或改号区块与注释内2条不计为正文页。注释和媒体在标示位置省略；本批无正文图表或公式。不保证完整收录或当前效力。','es':'150 textos originales en inglés del Título 17 de derecho positivo. Se distinguen codificación de 1947, revisión integral de 1976 y citas legislativas posteriores. Tres bloques vacíos y dos secciones dentro de notas no cuentan como texto. Notas y medios se omiten en posiciones marcadas; este lote no contiene medios normativos. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldRelease=release['previousRelease']['sourceReleasePath']
for lang,(path,label) in languages.items():
 archiveURL=BASE+RELEASE+path
 general='<h1>'+escape(label)+'</h1><p class="scope">4,611 original English code snapshots · Titles 16 and 17 · Online@119-154. Title 16: non-positive-law compilation. Title 17: positive law. Interface language does not translate statutory bodies. Notes and media omitted at marked positions; no completeness or current-force certification.</p><ol>'
 for rel,title,count in [(oldRelease,'Title 16 · Conservation',4461),(RELEASE,'Title 17 · Copyrights',150)]:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+title+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2, 12–15</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 17 source and reuse</a> · <a href="'+BASE+'license/">Title 16 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 17 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title17-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate the original English statutory body. XML created 2026-03-26T12:25:48; release current-through label 2026-12-02. Neither is an independently certified commencement date.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities, credits and editions are retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,archiveURL,lang,archive)
licenseBody='<article><h1>Title 17 source and reuse</h1><p>Official positive-law Title 17 federal legislative wording from OLRC Online@119-154. The 1947 title codification and 1976 entire revision are distinct from later provision enactments and amendments, source creation, release, retrieval and individual commencement.</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for this government legislative-text scope. Government hosting alone does not license private works. This copyright-law text does not reproduce or license mentioned creative works, recordings, software, technical standards, specifications or proceeding records.</p><p>Original XML characters, structural hierarchy, proviso and factual citations are preserved. One exact factual repeal-reference comparison and separate sourceCredit comparisons do not change rendered source punctuation, operative siblings or tails. Editorial or separately classifiable notes, figures, tables, formulas and external material are omitted at marked source positions. This release has no normative media. Three empty repeal/renumbered blocks and two note-contained sections are excluded from body-page counts. No missing wording is reconstructed.</p><p>No national completeness, current-force, government endorsement, human legal or translation review, indexing or advertising-delivery certification. Original English is distinct from separately labeled LLM translations.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 17 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 17',BASE+RELEASE+'license/','en',licenseBody)
assert len(pages)==4625
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n').encode()
urls=[canonical(name) for name in pages];assert len(urls)==len(set(urls))==4625;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+path for path,_ in languages.values()];assert len(set(fixed))==154;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':4611,'sourceSnapshotRecords':4611,'sourceTitlePackages':2,'localNormativeBodyDocuments':4606,'sourceExcerptDocuments':5,'tableExcerptDocuments':5,'figureExcerptDocuments':0,'localLawDocuments':4611,'localHtmlPages':4625,'sitemapUrls':4625,'immutableReleaseSitemapURLs':4619,'noteContainedSectionsNotCounted':305,'emptyStatusOnlySourceBlocksNotCounted':648}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry['sourceFamilies'],'immutableReleaseDirectories':release['previousPublication']['immutableReleaseDirectories']+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':150,'sitemapURLs':154}]}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-03','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original entity changed: '+n
print(json.dumps({'builtHTML':4625,'originalEnglishSourceSnapshots':4611,'newSnapshots':150,'generalSitemapURLs':4625,'newImmutableReleaseSitemapURLs':154,'protectedOldFilesUnchanged':len(protected),'machineTranslatedBodies':0}),flush=True)
