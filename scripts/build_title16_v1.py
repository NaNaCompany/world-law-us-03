"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-03/'
RELEASE='source-releases/us-title16-pl119-154-20261214/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents']
assert len(docs)==registry['totalDocuments']==4461 and registry['distinctRetainedBodyHashes']==4432
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='15d3d1d5e8ed9544ff213efc145406ccdb4eac3600fc3ceaa206598051cc82bf'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title16.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title16-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
pages={}
for j,d in enumerate(docs):
 assert d['codeTitle']==16 and d['repository']=='world-law-us-03' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 16 source release</a>'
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
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)
languages={'ko':('', '미국 법령'), 'en':('en/','United States legislation'), 'zh':('zh/','美国法律'), 'es':('es/','Legislación de Estados Unidos')}
scopes={'ko':'Title 16 영어 원문 조문·판본 4,461건. 편 전체가 하나의 법률로 제정된 것은 아닌 비실정법 편찬본입니다. 표를 생략한 5페이지는 부분 재현입니다. 본문 없는 상태 645블록과 주석 내 조문 303개는 본문 수에서 제외했습니다. 주석·그림·표·수식의 생략 위치를 표시합니다. 전수 수록이나 현재 효력을 보증하지 않습니다.', 'en':'4,461 original English Title 16 code snapshots, a non-positive-law compilation rather than a title enacted as one Act. Five partial pages omit tables. Empty status blocks (645) and note-contained sections (303) are not body pages. Notes and media are omitted at marked positions. No completeness or current-force certification.', 'zh':'第16编英语原文4,461份，为非实定法编纂，并非整编作为一部法律制定。5份页面因省略表格为部分再现。645个空状态区块及注释内303条不计为正文页。标明注释和媒体的省略位置。不保证完整收录或当前效力。', 'es':'4.461 textos originales en inglés del Título 16, una compilación no promulgada íntegramente como una sola ley. Cinco páginas parciales omiten tablas. Los 645 bloques vacíos y las 303 secciones dentro de notas no cuentan como texto. Se marcan las omisiones de notas y medios. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English'+(' · Partial reproduction' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
for lang,(path,label) in languages.items():
 archiveURL=BASE+RELEASE+path
 general='<h1>'+escape(label)+'</h1><p class="scope">'+scopes[lang]+'</p><ol><li><div class="document"><a class="document-link" href="'+archiveURL+'">U.S. Code · Title 16 · Conservation</a><p class="edition">4,461 original English snapshots · Online@119-154 · 2026-12-14 source release</p></div></li></ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2, 12–15</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+'license/">Source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 archiveTitle=label+' · Title 16 · Online@119-154 · 2026-12-14'
 archive='<section data-immutable-source-release="us-title16-pl119-154-20261214"><h1>'+escape(archiveTitle)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. The interface language does not translate the English statutory body. XML created 2026-12-07T09:57:42; release current-through label 2026-12-02. Neither is an independently certified commencement date.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original source identities, credits and editions are retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(archiveTitle,archiveURL,lang,archive)
licenseBody='<article><h1>Source and reuse</h1><p>These pages reproduce official federal legislative wording from the OLRC Online@119-154 Title 16 compilation. The title is a non-positive-law compilation; it is not represented as one enacted Act or as an independently certified statement of current legal force.</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and the <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were reviewed for this legislative-text scope. Government hosting alone does not license private or previously copyrighted works. Underlying Memorial works, maps, artifacts, contracts, trademarks and other private intellectual property are not reproduced or licensed here.</p><p>Original XML characters, structural labels and factual citations are retained. Editorial or separately classifiable notes, figures, tables, formulas and external material are omitted at marked positions. Five partial pages omit thirteen tables. No missing wording or media is reconstructed. Four R.S. citations are preserved without invented dates or links. Source creation, release, retrieval and individual commencement are distinct.</p><p>The bracketed Act identifier in section 1169a retains its original dash; a narrowly bound comparison with the official HTML does not change the paragraph or classify it as a repeal notice. Identical wording in separate code identities is cross-linked. The Title 16 section 478a and Title 7 section 1012a classification is not counted as two independent enactments.</p><p>No national completeness, current-force, government endorsement, human legal or translation review, indexing or advertising-delivery certification is provided. Original English bodies are distinct from separately labeled LLM machine translations.</p><p><a href="'+BASE+'">Source directory</a> · <a href="'+BASE+RELEASE+'">Fixed Title 16 release</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages['license/index.html']=page('Source and reuse · U.S. Code Title 16',BASE+'license/','en',licenseBody)
assert len(pages)==4470
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
urls=[canonical(name) for name in pages];assert len(set(urls))==4470
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n').encode()
put(ROOT/'sitemap.xml',sitemap(urls))
fixedURLs=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+path for path,_ in languages.values()];assert len(set(fixedURLs))==4465
put(ROOT/RELEASE/'sitemap.xml',sitemap(fixedURLs))
put(ROOT/'robots.txt',('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n').encode())
counts={'distinctCodeSections':4461,'sourceSnapshotRecords':4461,'sourceTitlePackages':1,'localNormativeBodyDocuments':4456,'sourceExcerptDocuments':5,'tableExcerptDocuments':5,'figureExcerptDocuments':0,'localLawDocuments':4461,'localHtmlPages':4470,'sitemapUrls':4470,'immutableReleaseSitemapURLs':4465,'noteContainedSectionsNotCounted':303,'emptyStatusOnlySourceBlocksNotCounted':645}
publication={'schemaVersion':1,'repository':'world-law-us-03','publicBase':BASE,'counts':counts,'asOf':release['asOf'],'languages':list(languages),'languagePaths':{k:v[0] for k,v in languages.items()},'sourceFamily':registry['sourceFamily'],'officialRelease':'Online@119-154','immutableReleaseDirectories':[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':4461,'sitemapURLs':4465}],'textOnly':True,'pdfsProvided':False,'imagesProvided':False,'machineTranslation':False,'allFourPublisherIntegrationsInEveryHTML':True,'GTMNoscriptInEveryHTML':True,'localPreviewGuardBeforeIntegrations':True,'sharedBookBanner':'https://nanalab.kr/src_cdn/banner/astra.js','nationalCompletenessCertified':False,'currentLegalForceCertified':False}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-03','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
print(json.dumps({'builtHTML':4470,'originalEnglishSourceSnapshots':4461,'generalSitemapURLs':4470,'immutableReleaseSitemapURLs':4465,'machineTranslatedBodies':0}),flush=True)
