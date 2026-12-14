"""Validate every generated route and optionally reproject all official source trees."""
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urljoin,urlsplit
import hashlib,importlib.util,json,re,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-03/';RELEASE='source-releases/us-title16-pl119-154-20261214/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents']
assert registry['repository']=='world-law-us-03' and len(docs)==registry['totalDocuments']==registry['distinctCodeSections']==4461 and registry['distinctRetainedBodyHashes']==4432
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='15d3d1d5e8ed9544ff213efc145406ccdb4eac3600fc3ceaa206598051cc82bf'
assert load(ROOT/release['newCatalogPath'])==load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
assert sha((ROOT/'scripts/source_projection_us_title16.py').read_bytes())==release['newRendererSha256']=='71ec1296e672a66cdde7756cebf3ee31cff5a579b393a560ad668fe9d738a70d'
assert sha((ROOT/'scripts/source_projection_us_title16-pins.json').read_bytes())==release['newPinsSha256']=='191c032422b1fa048cbefa4c6d254845864d2320e155c6a5c70e4e54e7744645'
for n,h in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==h
assert release['initialRepositoryCommit']=='995afd604453b7054f62be347373b95de4b30894' and sha((ROOT/'README.md').read_bytes()[:73])==release['initialReadmePrefixSHA256']
assert (ROOT/'.nojekyll').read_bytes()==b''
manifest=load(ROOT/'site-manifest.json');actual={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*.html')};assert actual==set(manifest['pages']) and len(actual)==4470
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
class HTML(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canon=[];self.text=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='a' and 'href' in a:self.links.append(a['href'])
  if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
 def handle_data(self,t):self.text.append(t)
links=0;directoryLinks={}
for name in sorted(actual):
 html=(ROOT/name).read_text(encoding='utf-8');assert sha(html)==manifest['pages'][name];q=HTML();q.feed(html);q.close();url=canonical(name);assert q.canon==[url]
 for token in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js','data-nana-publisher="gtm-noscript"','https://www.googletagmanager.com/ns.html?id=GTM-NV2WWQXB']:assert token in html,(name,token)
 assert html.index('data-nana-local-guard')<html.index('https://nanalab.kr/src_cdn/banner/astra.js')<html.index('pagead2.googlesyndication.com') and 'frame-src &apos;none&apos;' in html and 'connect-src &apos;self&apos;' in html
 assert not re.search(r'<meta[^>]+(?:name=["\']robots["\'][^>]+noindex|http-equiv=["\']refresh)',html,re.I)
 if name.startswith(RELEASE):
  assert 'data-immutable-source-release="us-title16-pl119-154-20261214"' in html;directoryLinks[name]=Counter(q.links)
 for href in q.links:
  target=urljoin(url,href)
  if target.startswith(BASE):
   relative=urlsplit(target).path[len(urlsplit(BASE).path):];local=ROOT/(relative+'index.html' if not relative or relative.endswith('/') else relative);assert local.is_file(),(name,href)
   if local.suffix=='.html':assert local.relative_to(ROOT).as_posix() in actual
   links+=1
assert len(directoryLinks)==4
assert len({d['id'] for d in docs})==len({d['sourceIdentifier'] for d in docs})==len({d['sourceSnapshotIdentityKey'] for d in docs})==4461
assert len({d['retainedStatutoryBodySha256'] for d in docs})==4432
assert len(sys.argv) in [1,2]
private=None
spec=importlib.util.spec_from_file_location('source16',ROOT/'scripts/source_projection_us_title16.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);assert p.VERSION=='uslm-section-text-v15-title16'
if len(sys.argv)==2:
 task=Path(sys.argv[1]).resolve();raw=(task/'title16-source.xml').read_bytes();assert sha(raw)=='e99bf7d830263e4e1e306bf926ba2174ec486da60e74954a0e4f663f3fc233cc';source=ET.fromstring(raw);intake=load(task/'intake.json');review=load(task/'source-review.json');assert review['passed'] and review['privateSourcesProjected']==4461 and review['negativeCasesRejected']==141 and sha((task/'source-review.json').read_bytes())==release['newSourceReviewSha256']=='49c9e4602fd516984ab35d1ef2f72603ef6a3f82e7fc8bca3c2f81ca824d06b4'
 assert load(task/'source-authority-reuse-review.json')['passedAuthorityAndScopedReuseReview'] and load(task/'empty-source-classification-final.json')['passed']
 private={'task':task,'nodes':{n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'},'sources':{d['sourceSnapshotIdentityKey']:d for d in intake['documents'] if d['ownCodeSectionCandidate']},'review':{d['sourceSnapshotIdentityKey']:d for d in review['documents']},'official':{d['sourceSnapshotIdentityKey']:d for d in load(task/'official-body-container-check.json')['records']}}
samples={'/us/usc/t16/s410hh','/us/usc/t16/s1274','/us/usc/t16/s459h–9','/us/usc/t16/s410ii–1','/us/usc/t16/s460u–3','/us/usc/t16/s544g','/us/usc/t16/s3631','/us/usc/t16/s6214','/us/usc/t16/s1169a','/us/usc/t16/s1165','/us/usc/t16/s590h','/us/usc/t16/s478a','/us/usc/t16/s21','/us/usc/t16/s825h'}
chars=leaves=omissions=partial=tables=aliases=negative=inlineReferences=repealReferences=repealFields=crossOld=0
for d in docs:
 assert d['repository']=='world-law-us-03' and d['country']=='US' and d['codeTitle']==16 and d['kind']=='statutory-code-section' and d['documentLanguage']=='en' and d['machineTranslation'] is False
 assert d['sourceIdentifier']=='/us/usc/t16/s'+d['sectionNumber'] and re.fullmatch(r'us-usc-t16-s[0-9][a-z0-9]*(?:-[a-z0-9]+)*-pl119-154-e99bf7d83026',d['id'])
 assert d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256'];route=d['id'][len('us-usc-t16-'):].split('-pl119')[0]
 assert d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t16/'+route+'/' and d['sourceSha256']=='e99bf7d830263e4e1e306bf926ba2174ec486da60e74954a0e4f663f3fc233cc' and d['archiveSha256']=='edc18a1b643b3c3f823c4bf853dbe67911314817a716188b304b18441635ca33'
 assert d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc16@119-154.zip' and d['sourceXMLCreatedMetadata']=='2026-12-07T09:57:42' and d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02'
 assert d['positiveLawTitleMetadataObserved'] is False and d['currentLegalForceCertified'] is False and d['authoritativePromulgatedOriginal'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
 assert d['sourceCredit'] and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t16' and d['sourceReuseReview']['retainedBodyOnlyApproved'] and d['sourceReuseReview']['standardReferenceDataOrPrivateWorksLicensed'] is False
 assert d['structuredRendering']['renderer']==p.VERSION and d['localPath']=='world-laws/'+d['id']+'.html' and d['canonicalUrl']==BASE+d['localPath'] and 'non-positive-law Title 16' in d['versionLabel']
 for counts in directoryLinks.values():assert counts[d['canonicalUrl']]==1
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256'];html=(ROOT/d['localPath']).read_text(encoding='utf-8');assert html.count(body)==1 and not re.search(r'<(?:table|img|svg|math)(?:\s|>)',body,re.I)
 q=HTML();q.feed(html);q.close();visible=''.join(q.text);assert d['sourceCredit'] in visible and d['versionLabel'] in visible and all(str(r['heading'] or r['sourceIdentifier']) in visible for r in d['sourceContext'])
 media=[o for o in d['omissions'] if o['reason'] in ['table','figure','formula']];assert bool(media)==d['officialSourceExcerpt'] and d['sourceExcerptMediaReasons']==sorted({o['reason'] for o in media})
 assert all(o['reason']=='table' for o in media);partial+=bool(media);tables+=len(media);aliases+=bool(d['officialIndexAddressAlias']);chars+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 if media:assert 'Partial reproduction.' in visible and 'PARTIAL REPRODUCTION' in visible and d['sourceExcerptReason'] in visible
 for peer in (d.get('sameWordingDifferentContext') or {}).get('peerIDs',[]):assert BASE+'world-laws/'+peer+'.html' in q.links
 cross=d.get('crossExistingSameWordingDifferentContext')
 if cross:
  crossOld+=1;assert cross['newUniqueWordingAsserted'] is False and cross['independentNewEnactmentAsserted'] is False
  for old in cross['previousSources']:assert old['canonicalUrl'] in q.links
  if d['sourceIdentifier']=='/us/usc/t16/s478a':assert cross['contextClassification']=='same-enactment-different-code-classification' and 'not a separate enactment' in visible
 repealFields+=len(d['retainedInlineFactualRepealNotices'])
 for mapping in d['officialSourceCitationPresentationMappings']:
  if mapping['factualRepealPrefix']:repealReferences+=1
  else:assert d['sourceIdentifier']=='/us/usc/t16/s1169a' and mapping['comparisonKind']=='bracketed-act-identifier-reference';inlineReferences+=1
 if d['retainedInlineFactualActIdentifierReferences']:assert d['sourceIdentifier']=='/us/usc/t16/s1169a' and len(d['retainedInlineFactualActIdentifierReferences'])==1 and 'not a repeal notice' in visible
 if private:
  key=d['sourceSnapshotIdentityKey'];r=private['review'][key];node=private['nodes'][private['sources'][key]['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);rendered,text,structured,omit=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body);original=p.normative_body(node)
  assert rendered==body==load(private['task']/r['projectedBodyPath'])['html'] and structured==d['structuredRendering'] and omit==d['omissions'] and proof==d['projection']
  assert sha(original)==d['retainedStatutoryBodySha256'] and len(original)==d['retainedStatutoryBodyCharacters'] and len(''.join(original.split()))==d['retainedStatutoryBodyNonWhitespaceCharacters']
  assert d['sourceCredit']==r['sourceCredit'] and d['sourceContext']==r['sourceContext'] and r['sourceCreditContainerMatched'] and r['retainedOwnCodeAndFactualNoticesReuseApproved']
  assert d['officialSourceCitationPresentationMappings']==private['official'][key]['sourceCitationPresentationMappings'];leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  def reject(bad):
   global negative
   try:p.verify_projection(tree,bad)
   except AssertionError:negative+=1
   else:raise AssertionError('Corrupted actual published body accepted')
  if d['sourceIdentifier'] in samples:
   bad,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',body,count=1);assert n==1;reject(bad)
  if d['sourceIdentifier']=='/us/usc/t16/s1169a':
   bad=body.replace('>Pub. L. 89–702<','>Pub. L. 89-702<',1);assert bad!=body;reject(bad)
assert chars==7975242 and partial==5 and tables==13 and aliases==1361 and crossOld==17 and repealFields==15 and repealReferences==15 and inlineReferences==1
if private:assert leaves==205285 and omissions==8451 and negative==15
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')];assert len(urls)==len(set(urls))==4470 and set(urls)=={canonical(n) for n in actual}
fixed=[n.text for n in ET.parse(ROOT/RELEASE/'sitemap.xml').findall('{*}url/{*}loc')];assert len(fixed)==len(set(fixed))==4465 and set(fixed)=={d['canonicalUrl'] for d in docs}|{BASE+RELEASE+path for path in ['','en/','zh/','es/']}
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
assert load(ROOT/'publication.json')==load(ROOT/'publisher-status.json')==load(ROOT/'collection-scope.json') and load(ROOT/'publication.json')['counts']==manifest['counts']
result={'passed':True,'sourceSnapshotRecords':4461,'distinctCodeIdentifiers':4461,'distinctRetainedBodyHashes':4432,'htmlPages':4470,'sitemapURLs':4470,'immutableReleaseDirectoryHTML':4,'immutableReleaseSitemapURLs':4465,'internalLinksChecked':links,'privateOfficialSourcesReprojected':4461 if private else 0,'retainedLeaves':leaves,'positionOmissions':omissions,'sourceCorruptionChecks':141 if private else 0,'actualPublicBodyCorruptionChecks':negative,'inlineBracketedIdentifierOriginalDashCorruptionRejected':bool(private),'partialTableOmissionDocuments':5,'omittedNormativeTableSubtrees':13,'officialIndexAliasesPreserved':1361,'sameEnactmentDifferentCodeClassificationPreserved':True,'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'existingUS14134SourcesModified':False,'initialRepositoryReadmePrefixPreserved':True,'humanLegalReview':False,'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if private:
 out=private['task']/'source-check.json';raw=(json.dumps(result,indent=2)+'\n').encode()
 if out.exists():assert out.read_bytes()==raw
 else:out.write_bytes(raw)
print(json.dumps(result),flush=True)
