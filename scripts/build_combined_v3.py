"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-03/'
RELEASE='source-releases/us-title18-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
previousSnapshot=load(ROOT/release['previousMutableSnapshotPath']);oldparts=previousSnapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in oldparts for d in load(ROOT/n)['documents']]
assert len(docs)==1252 and len(olddocs)==4611 and registry['totalDocuments']==5863 and registry['distinctRetainedBodyHashes']==5832 and registry['documents']==olddocs+docs
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='dc522d42cace1e83324adf5cd86560015683fd6dfa93ee9e6482f03f7eba5c08'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title18.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title18-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);oldmanifest=json.loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==18 and d['repository']=='world-law-us-03' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 18 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">'+escape(d['ownSectionEnactmentScope'])+'</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> '+escape(d['sourceExcerptReason'])+' <a href="'+escape(d['sourcePage'])+'">Official source</a> · <a href="'+escape(d['sourceData'])+'">Official source XML</a>.</p>'
 if d['retainedInlineFactualRepealNotices']:context+='<details class="source-facts"><summary>Source annotations</summary><p>Original repeal labels are retained as factual source annotations. Operative clauses, siblings and tails remain preserved; an entire mixed container is not classified as a repeal notice.</p></details>'
 if d.get('retainedInlineFactualActIdentifierReferences'):context+='<details class="source-facts"><summary>Source identifier presentation</summary><p>The bracketed Act identifier retains its original XML dash. This identifier is not a repeal notice. A separately recorded official HTML presentation comparison does not change the original paragraph, source characters or operative text.</p></details>'
 if d.get('retainedInlineFactualAppendixRepealNotices'):context+='<details class="source-facts"><summary>Appendix notice</summary><p>The original bold Appendix A repeal notice and its dash are retained. Its separately bounded citation comparison does not reclassify the surrounding operative civil-liability definition or change source hierarchy, siblings or tails.</p></details>'
 previous=d.get('crossExistingSameWordingDifferentContext')
 if previous:
  label='The same legislative text is classified in more than one code title; this is not a separate enactment.' if previous['contextClassification']=='same-enactment-different-code-classification' else 'The same wording appears in other statutory contexts.'
  context+='<p class="scope">'+label+' '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in previous['previousSources'])+'. Original identities, citations and context are retained; no extra unique wording is claimed.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)


languages={'ko':('','미국 법령'),'en':('en/','United States legislation'),'zh':('zh/','美国法律'),'es':('es/','Legislación de Estados Unidos')}
scopes={
'ko':'Title 18 영어 원문 조문·판본 1,252건. 1948년 편의 제정과 후속 개정 인용을 구별합니다. §1162 관할 표를 생략한 1페이지는 부분 재현입니다. 폐지·번호변경 78블록, 규칙 참조 69블록과 주석 내 조문 32개는 본문 수에서 제외합니다. 규칙 참조를 폐지로 추정하거나 현재 규칙과 번호만으로 연결하지 않습니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 전수 수록이나 현재 효력을 보증하지 않습니다.',
'en':'1,252 original English positive-law Title 18 code snapshots. The 1948 codification and later credits are distinct. One partial page omits the jurisdiction table in section 1162. The 78 repeal/renumbered blocks, 69 rule-reference placeholders and 32 note-contained sections are not body pages. References are not inferred repealed or mapped to current rules by number alone. Notes and media are omitted at marked positions. No completeness or current-force certification.',
'zh':'第18编英语原文1,252份。区分1948年编纂和后续引文。第1162条省略管辖表，标为部分再现。78个废除或改号区块、69个规则参照和注释内32条不计正文。参照不被推定废除，也不只按编号映射到现行规则。注释和媒体在标示位置省略。不保证完整收录或当前效力。',
'es':'1.252 textos originales en inglés del Título 18. Se distinguen codificación de 1948 y citas posteriores. Una página parcial omite la tabla de jurisdicción de la sección 1162. Los 78 bloques de derogación o renumeración, 69 referencias a reglas y 32 secciones en notas no cuentan como texto. Las referencias no se presumen derogadas ni se vinculan a reglas actuales solo por número. Notas y medios se omiten en posiciones marcadas. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English'+(' · Partial reproduction' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories']
packages=[(oldDirectories[0]['base'].removeprefix(BASE),'Title 16 · Conservation',4461),(oldDirectories[1]['base'].removeprefix(BASE),'Title 17 · Copyrights',150),(RELEASE,'Title 18 · Crimes and Criminal Procedure',1252)]
for lang,(path,label) in languages.items():
 archiveURL=BASE+RELEASE+path
 general='<h1>'+escape(label)+'</h1><p class="scope">5,863 original English code snapshots · Titles 16, 17 and 18 · Online@119-154. Title 16: non-positive-law compilation. Titles 17 and 18: positive law. Interface language does not translate statutory bodies. Notes and media are omitted at marked positions. No completeness or current-force certification.</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+title+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2, 12–15</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 18 source and reuse</a> · <a href="'+BASE+packages[1][0]+'license/">Title 17 source and reuse</a> · <a href="'+BASE+'license/">Title 16 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 18 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title18-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate the original English statutory body. XML created 2026-09-21T09:10:27; release current-through label 2026-12-02. Neither is an independently certified commencement date.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source: <a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities, credits and editions are retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,archiveURL,lang,archive)
licenseBody='<article><h1>Title 18 source and reuse</h1><p>Official positive-law Title 18 federal legislative wording from OLRC Online@119-154. The 1948 codification, later enactment and amendment credits, XML creation, release, retrieval and individual commencement remain distinct.</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and <a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for this government legislative-text scope. Government hosting alone does not license covered-author, contractor, transferred-copyright or private works. Mentioned works, recordings, software, specifications, labels, certificates, documentation, packaging and records are not copied or licensed.</p><p>Original XML words, hierarchy, nested levels, provisos and factual citations are retained. Six short factual repeal-content references and one separately bounded bold Appendix A notice have comparison-only mappings. Original punctuation, the enclosing civil-liability definition and operative hierarchy are unchanged. One normative jurisdiction table in section 1162 is omitted at its source position; that page is explicitly a partial reproduction. Consult the official source and XML for omitted jurisdiction boundaries.</p><p>Seventy-eight repeal/renumbered blocks, 69 rule-reference placeholders and 32 note-contained sections are not body pages. References are not inferred repealed or mapped to current rules by number alone. Actual official rules and eligible enacted notes remain in scope for separate source, edition, body and reuse checks. No missing wording is reconstructed.</p><p>Identical wording in distinct statutory contexts is cross-linked with original credits. No extra unique wording, national completeness, current legal force, government endorsement, human legal or translation review, indexing or advertising delivery is certified. Original English is distinct from separately labeled LLM translations.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 18 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 18',BASE+RELEASE+'license/','en',licenseBody)
assert len(pages)==5882
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n').encode()
urls=[canonical(name) for name in pages];assert len(urls)==len(set(urls))==5882;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+path for path,_ in languages.values()];assert len(set(fixed))==1256;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':5863,'sourceSnapshotRecords':5863,'sourceTitlePackages':3,'localNormativeBodyDocuments':5857,'sourceExcerptDocuments':6,'tableExcerptDocuments':6,'figureExcerptDocuments':0,'localLawDocuments':5863,'localHtmlPages':5882,'sitemapUrls':5882,'immutableReleaseSitemapURLs':5875,'noteContainedSectionsNotCounted':337,'emptyStatusOnlySourceBlocksNotCounted':726,'ruleReferencePlaceholdersNotCounted':69}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry['sourceFamilies'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':1252,'sitemapURLs':1256}]}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-03','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original entity changed: '+n
print(json.dumps({'builtHTML':5882,'originalEnglishSourceSnapshots':5863,'newSnapshots':1252,'generalSitemapURLs':5882,'newImmutableReleaseSitemapURLs':1256,'protectedOldFilesUnchanged':len(protected),'machineTranslatedBodies':0}),flush=True)
