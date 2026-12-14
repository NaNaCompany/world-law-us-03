"""Validate actual combined entities and unchanged previous-release assertions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from collections import Counter
import hashlib,importlib.util,json,re,sys,xml.etree.ElementTree as ET
from legacy_title16_view import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-03/';REL='source-releases/us-title17-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents'];newraw=(ROOT/release['newCatalogPath']).read_bytes()
assert len(docs)==registry['totalDocuments']==registry['distinctCodeSections']==4611 and registry['distinctRetainedBodyHashes']==4582
assert sha(newraw)==release['newCatalogSha256']=='4ec694fbf24e05a7b905c130423aca28ffe92c571e7d0a9c8d33478864d07e20'
new=json.loads(newraw)['documents'];old=load(ROOT/release['previousRelease']['newCatalogPath'])['documents'];assert len(old)==4461 and len(new)==150 and docs==old+new
assert load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
protectedraw=(ROOT/release['protectedManifestPath']).read_bytes();assert sha(protectedraw)==release['protectedManifestSha256'];protected=json.loads(protectedraw)['files']
for n,r in protected.items():assert (ROOT/n).is_file() and sha((ROOT/n).read_bytes())==r['sha256'] and (ROOT/n).stat().st_size==r['bytes'],('Changed protected source',n)
for n,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title17.py').read_bytes())==release['newRendererSha256']=='cab20c343f80fc20a9967b6bf12b2ff14e1a9e43070349f7069ce972bc7dbeae'
assert sha((ROOT/'scripts/source_projection_us_title17-pins.json').read_bytes())==release['newPinsSha256']=='0c904e34d037696403b8454d8dca3d025d5a80b89e7a40cd6ea8fcb66b6e9b11'
previous=run_previous_public_assertions(ROOT,release)
manifest=load(ROOT/'site-manifest.json');actual={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*.html')};assert actual==set(manifest['pages']) and len(actual)==4625
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
class HTML(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canon=[];self.text=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='a' and 'href' in a:self.links.append(a['href'])
  if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
 def handle_data(self,t):self.text.append(t)
links=0;newdirectories={}
for n in sorted(actual):
 html=(ROOT/n).read_text(encoding='utf-8');assert sha(html)==manifest['pages'][n];q=HTML();q.feed(html);q.close();url=canonical(n);assert q.canon==[url]
 for token in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js','data-nana-publisher="gtm-noscript"','https://www.googletagmanager.com/ns.html?id=GTM-NV2WWQXB']:assert token in html,(n,token)
 assert html.index('data-nana-local-guard')<html.index('https://nanalab.kr/src_cdn/banner/astra.js')<html.index('pagead2.googlesyndication.com') and 'frame-src &apos;none&apos;' in html and 'connect-src &apos;self&apos;' in html
 assert not re.search(r'<meta[^>]+(?:name=["\']robots["\'][^>]+noindex|http-equiv=["\']refresh)',html,re.I)
 if n.startswith(REL) and n!=REL+'license/index.html':assert 'data-immutable-source-release="us-title17-pl119-154-20261215"' in html;newdirectories[n]=Counter(q.links)
 for href in q.links:
  target=urljoin(url,href)
  if target.startswith(BASE):
   rel=urlsplit(target).path[len(urlsplit(BASE).path):];f=ROOT/(rel+'index.html' if not rel or rel.endswith('/') else rel);assert f.is_file(),(n,href)
   if f.suffix=='.html':assert f.relative_to(ROOT).as_posix() in actual
   links+=1
assert len(newdirectories)==4
assert len({d['id'] for d in docs})==len({d['sourceIdentifier'] for d in docs})==len({d['sourceSnapshotIdentityKey'] for d in docs})==4611 and len({d['retainedStatutoryBodySha256'] for d in docs})==4582
assert len(sys.argv) in [1,3];private={};renderers={}
for title,count,xmlsha in [(16,4461,'e99bf7d830263e4e1e306bf926ba2174ec486da60e74954a0e4f663f3fc233cc'),(17,150,'d362dc005efb2d32b861988a090c81520e5be7e5f7fe11f916315673fd58514d')]:
 spec=importlib.util.spec_from_file_location('source'+str(title),ROOT/('scripts/source_projection_us_title'+str(title)+'.py'));p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);renderers[title]=p
 if len(sys.argv)==3:
  task=Path(sys.argv[1 if title==16 else 2]).resolve();raw=(task/('title'+str(title)+'-source.xml')).read_bytes();assert sha(raw)==xmlsha;source=ET.fromstring(raw);intake=load(task/'intake.json');review=load(task/'source-review.json');assert review['passed'] and review['privateSourcesProjected']==count and review['negativeCasesRejected']==(141 if title==16 else 71)
  if title==17:assert sha((task/'source-review.json').read_bytes())==release['newSourceReviewSha256']=='7ec939d4855e37c406e282f29d1c9662d23e593e3787eb8a351901f784666b34' and load(task/'source-authority-reuse-review.json')['passedAuthorityAndScopedReuseReview'] and load(task/'empty-source-classification.json')['passed']
  private[title]={'task':task,'nodes':{n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'},'sources':{d['sourceSnapshotIdentityKey']:d for d in intake['documents'] if d['ownCodeSectionCandidate']},'review':{d['sourceSnapshotIdentityKey']:d for d in review['documents']}}
chars=leaves=omissions=negative=newchars=newleaves=0;refs=fields=0
samples={'/us/usc/t17/s101','/us/usc/t17/s105','/us/usc/t17/s114','/us/usc/t17/s115','/us/usc/t17/s1002','/us/usc/t17/s1201','/us/usc/t17/s1506'}
for d in docs:
 title=d['codeTitle'];p=renderers[title];body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256'];html=(ROOT/d['localPath']).read_text();assert html.count(body)==1
 assert d['canonicalUrl']==BASE+d['localPath'] and d['documentLanguage']=='en' and d['machineTranslation'] is False and not re.search(r'<(?:table|img|svg|math)(?:\s|>)',body,re.I)
 q=HTML();q.feed(html);visible=''.join(q.text);assert d['sourceCredit'] in visible and d['versionLabel'] in visible and all(str(c['heading'] or c['sourceIdentifier']) in visible for c in d['sourceContext']);chars+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 if title==17:
  assert 'href="'+BASE+REL+'license/">Source and reuse</a>' in html and ('href="'+BASE+'license/">Source and reuse</a>') not in html
  assert d['sourceIdentifier']=='/us/usc/t17/s'+d['sectionNumber'] and re.fullmatch(r'us-usc-t17-s(?:[0-9]+|104A|106A|121A)-pl119-154-d362dc005efb',d['id']) and d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256']
  assert d['sourceSha256']=='d362dc005efb2d32b861988a090c81520e5be7e5f7fe11f916315673fd58514d' and d['archiveSha256']=='b64c034a022977769338a2c3d6a16150b0b7a6e225ccd507b3a054c69df5f177' and d['sourceXMLCreatedMetadata']=='2026-03-26T12:25:48'
  assert d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc17@119-154.zip' and d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t17/s'+d['sectionNumber']+'/'
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['positiveLawTitleMetadataObserved'] is True and d['currentLegalForceCertified'] is False and d['authoritativePromulgatedOriginal'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
  assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['standardReferenceDataOrPrivateWorksLicensed'] is False and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t17' and 'positive-law Title 17' in d['versionLabel'] and d['sourceTitleCodificationReview']['allCurrentProvisionsAssignedEitherYear'] is False
  assert not d['officialSourceExcerpt'] and not d['sourceExcerptMediaReasons'] and not any(o['reason'] in ['table','figure','formula'] for o in d['omissions']) and d['officialIndexAddressAlias'] is None and not d['sameWordingDifferentContext'] and not d['crossExistingSameWordingDifferentContext'] and not d['retainedInlineFactualActIdentifierReferences']
  for counts in newdirectories.values():assert counts[d['canonicalUrl']]==1
  newchars+=d['retainedStatutoryBodyNonWhitespaceCharacters'];refs+=len(d['officialSourceCitationPresentationMappings']);fields+=len(d['retainedInlineFactualRepealNotices'])
  if d['officialSourceCitationPresentationMappings']:assert d['sourceIdentifier']=='/us/usc/t17/s114' and d['officialSourceCitationPresentationMappings'][0]['sourceRefHref']=='/us/pl/115/264/tI/s103/b' and d['officialSourceCitationPresentationMappings'][0]['factualRepealPrefix'] is True
 if private:
  v=private[title];key=d['sourceSnapshotIdentityKey'];r=v['review'][key];node=v['nodes'][v['sources'][key]['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);rendered,text,structured,omit=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body);original=p.normative_body(node)
  assert rendered==body==load(v['task']/r['projectedBodyPath'])['html'] and structured==d['structuredRendering'] and omit==d['omissions'] and proof==d['projection'] and sha(original)==d['retainedStatutoryBodySha256'] and len(original)==d['retainedStatutoryBodyCharacters'] and len(''.join(original.split()))==d['retainedStatutoryBodyNonWhitespaceCharacters'] and d['sourceCredit']==r['sourceCredit'] and d['sourceContext']==r['sourceContext'] and r['sourceCreditContainerMatched'] and r['retainedOwnCodeAndFactualNoticesReuseApproved']
  leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  if title==17:newleaves+=proof['retainedLeaves']
  if d['sourceIdentifier'] in samples:
   bad,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',body,count=1);assert n==1
   corruptedPage=html.replace(body,bad,1);assert corruptedPage!=html
   try:p.verify_projection(tree,bad)
   except AssertionError:negative+=1
   else:raise AssertionError('Corrupted actual public body accepted')
  if d['sourceIdentifier']=='/us/usc/t17/s114':
   bad=body.replace('Pub. L. 115–264','Pub. L. 115-264',1);assert bad!=body
   try:p.verify_projection(tree,bad)
   except AssertionError:negative+=1
   else:raise AssertionError('Original factual reference punctuation corruption accepted')
assert chars==8646824 and newchars==671582 and refs==fields==1
if private:assert leaves==220437 and newleaves==15152 and omissions==8718 and negative==8
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')];assert len(urls)==len(set(urls))==4625 and set(urls)=={canonical(n) for n in actual}
fixed=[n.text for n in ET.parse(ROOT/REL/'sitemap.xml').findall('{*}url/{*}loc')];expected={d['canonicalUrl'] for d in new}|{BASE+REL+p for p in ['','en/','zh/','es/']};assert len(fixed)==len(set(fixed))==154 and set(fixed)==expected
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
pub=load(ROOT/'publication.json');assert pub['counts']==manifest['counts'] and pub['immutableReleaseDirectories'][:-1]==release['previousPublication']['immutableReleaseDirectories'] and pub['immutableReleaseDirectories'][-1]['sitemapURLs']==154
files=[f for f in ROOT.rglob('*') if f.is_file()];capacity={'files':len(files),'candidateBytes':sum(f.stat().st_size for f in files),'largestFileBytes':max(f.stat().st_size for f in files)};assert capacity['candidateBytes']<700000000 and capacity['largestFileBytes']<95000000
result={'passed':True,'sourceSnapshotRecords':4611,'distinctCodeIdentifiers':4611,'distinctRetainedBodyHashes':4582,'newSourceSnapshotRecords':150,'htmlPages':4625,'sitemapURLs':4625,'immutableNewReleaseSitemapURLs':154,'internalLinksChecked':links,'privateOfficialSourcesReprojected':4611 if private else 0,'retainedLeaves':leaves,'positionOmissions':omissions,'newSourceCorruptionChecks':71 if private else 0,'actualPublicBodyCorruptionChecks':negative,'previousStrictPublicAssertionsPassed':previous['passed'],'previousReleaseHTMLChecked':4470,'allPrevious4461SourceRecordsBodiesFixedDirectoriesSitemapCatalogRenderersPinsTemplatesUnchanged':True,'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'capacity':capacity,'humanLegalReview':False,'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if private:
 out=private[17]['task']/'source-check.json';raw=(json.dumps(result,indent=2)+'\n').encode()
 if out.exists():assert out.read_bytes()==raw
 else:out.write_bytes(raw)
print(json.dumps(result),flush=True)
