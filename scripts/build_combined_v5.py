"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-03/'
RELEASE='source-releases/us-title19-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
previousSnapshot=load(ROOT/release['previousMutableSnapshotPath']);oldparts=previousSnapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in oldparts for d in load(ROOT/n)['documents']]
assert len(docs)==873 and len(olddocs)==5962 and registry['totalDocuments']==6835 and registry['distinctCodeSections']==6736 and registry['distinctRetainedBodyHashes']==6801 and registry['documents']==olddocs+docs
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='e0af11873c85c2ad21f1dc051c73a96347590efae29097cd0a707a7b1eb95df2'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title19.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title19-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files']
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);oldmanifest=json.loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==19 and d['repository']=='world-law-us-03' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 19 source release</a>'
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
 if d.get('officialIndexAddressAlias'):context+='<p class="scope">The official source URL uses an ASCII hyphen; this page preserves the original en dash in the source identifier and section number. This is an address alias only.</p>'
 previous=d.get('crossExistingSameWordingDifferentContext')
 if previous:
  label='The same legislative text is classified in more than one code title; this is not a separate enactment.' if previous['contextClassification']=='same-enactment-different-code-classification' else 'The same wording appears in other statutory contexts.'
  context+='<p class="scope">'+label+' '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in previous['previousSources'])+'. Original identities, citations and context are retained; no extra unique wording is claimed.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)



languages={'ko':('','미국 법령'),'en':('en/','United States legal texts'),'zh':('zh/','美国法律资料'),'es':('es/','Textos jurídicos de Estados Unidos')}
scopes={
'ko':'Title 19 영어 원문 조문·판본 873건. Non-positive-law 편집본이며 편 전체의 제정일이나 각 조문의 시행일을 추정하지 않습니다. 표 14개를 생략한 5페이지는 부분 재현입니다. 본문 없는 상태 237블록·외부 HTS 참조 1블록·주석 내 조문 497개는 본문 수에서 제외합니다. 외부 관세표·민간 기준·WCO 자료는 복제하지 않습니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 전수 수록이나 현재 효력을 보증하지 않습니다.',
'en':'873 original English Title 19 code snapshots from a non-positive-law compilation. No title-wide enactment or individual commencement date is inferred. Fourteen omitted tables make five pages partial reproductions. The 237 empty status blocks, one external HTS reference and 497 note-contained sections are not own body pages. No underlying HTS data, private standards or WCO instruments are copied. Notes and media are omitted at marked positions. No completeness or current-force certification.',
'zh':'第19编英语原文873份，属于非实定法汇编。不推定全编制定日或各条生效日。14张表格被省略，5页标为部分再现。237个空状态区块、1个外部HTS参照及注释内497条不计正文。不复制HTS数据、私人标准或WCO资料。注释和媒体在标示位置省略。不保证完整收录或当前效力。',
'es':'873 textos originales en inglés del Título19, compilación no promulgada como título completo. No se infiere fecha de promulgación de todo el título ni vigencia individual. Catorce tablas omitidas hacen parciales cinco páginas. Los237bloques de estado sin texto,una referencia externa al HTS y497secciones en notas no cuentan como texto propio. No se copian datos HTS,normas privadas ni instrumentos de la OMA. Notas y medios se omiten en posiciones marcadas. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English'+(' · Partial reproduction' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==4
packages=[(d['base'].removeprefix(BASE),title,d['sourceSnapshots']) for d,title in zip(oldDirectories,['Title 16 · Conservation','Title 17 · Copyrights','Title 18 · Crimes and Criminal Procedure','Title 18 Appendix · Acts and criminal procedure rules'])]+[(RELEASE,'Title 19 · Customs Duties',873)]
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">6,835 original English legal-text snapshots:6,736 code sections,26 compiled-Act sections and73 court rules. Titles16,17,18,19 and Title18Appendix · Online@119-154. Positive/non-positive-law compilation and individual Act/rule authority are distinguished. Interface language does not translate original legal bodies. Notes and media are omitted at marked positions. No completeness or current-force certification.</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+title+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">Other U.S. Code titles</a> · <a href="https://nanalab.kr/world-law-us-02/">Titles 2,12–15</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title 19 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 19 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title19-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Interface language does not translate original English legal bodies. XML created2026-11-27T09:22:56; release current-through label2026-12-02. Neither is an independently certified commencement date.14literal R.S. source credits have no invented date.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol><footer>Source:<a href="https://uscode.house.gov/download.html">OLRC official downloads</a>. Original identities,credits and editions are retained.</footer></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 19 source and reuse</h1><p>873original English official code snapshots from OLRC Online@119-154. This non-positive-law compilation is not asserted an enacted whole title. Each own source credit and context remains distinct; no1930date is assigned to the entire title.14literal R.S. citations have no invented dates. XML creation,release,retrieval and individual commencement are distinct.</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> and<a href="https://www.govinfo.gov/about/policies">government publication policies</a> were checked for this federal legislative wording. Government hosting alone does not license private standards,covered-author or contractor works,transferred copyright or external material. Mentioned HTS data,WCO Explanatory Notes,Classification Opinions,instruments,testing methods,photographs,samples and private creative works are not reproduced or licensed.</p><p>Original words,qualified tags,numbers,numbered item/subitem hierarchy and factual credits are preserved. Six exact official-index URL aliases retain en-dash original identifiers and section numbers. Sixteen source-bound short factual repeal-reference comparisons preserve original characters and operative hierarchy.14normative tables in5records are omitted at source positions and those pages are explicitly partial. Notes and media are omitted and marked.237empty status blocks,oneexternal HTS reference1202and497note-contained sections are not own body pages. HTS is not reconstructed or inferred repealed; its actual data require separate source,edition and rights review.</p><p>Three same-prose groups andonecross-old severability group preserve distinct credits and statutory contexts.869wordings are new to the prior US directory; no independent whole-Act count follows from873source snapshots. Eligible enacted notes remain separate intake candidates. No missing wording is reconstructed. Original English differs from separately labeled LLM machine translations. No national completeness,current legal force,government endorsement,human legal/translation review,indexing or advertising delivery is certified.</p><p><a href="'+BASE+RELEASE+'">Fixed Title 19 directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title19',BASE+RELEASE+'license/','en',licenseBody)
assert len(pages)==6864
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==6864;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+path for path,_ in languages.values()];assert len(set(fixed))==877;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':6736,'distinctSourceIdentifiers':6835,'sourceSnapshotRecords':6835,'sourceTitlePackages':5,'codeTitlePackages':4,'appendixPackages':1,'compiledActSections':26,'federalCourtRules':73,'localNormativeBodyDocuments':6824,'sourceExcerptDocuments':11,'tableExcerptDocuments':11,'figureExcerptDocuments':0,'localLawDocuments':6835,'localHtmlPages':6864,'sitemapUrls':6864,'immutableReleaseSitemapURLs':6855,'noteContainedSectionsNotCounted':835,'emptyStatusOnlySourceBlocksNotCounted':968,'ruleReferencePlaceholdersNotCounted':69,'externalScheduleReferencesNotCounted':1}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry['sourceFamilies'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':873,'codeSectionSnapshots':873,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':877}]}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-03','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
print(json.dumps({'builtHTML':6864,'sourceSnapshots':6835,'codeSectionSnapshots':6736,'compiledActSections':26,'courtRules':73,'newSourceSnapshots':873,'newFixedSitemapURLs':877,'protectedFilesUnchanged':len(protected),'machineTranslatedBodies':0}),flush=True)
