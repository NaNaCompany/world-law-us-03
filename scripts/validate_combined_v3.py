"""Validate the full combined corpus and recursively replay unchanged prior public assertions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from collections import Counter
import hashlib,importlib.util,json,re,sys,xml.etree.ElementTree as ET
from legacy_title17_view import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-us-03/';REL='source-releases/us-title18-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=registry['documents']
assert len(docs)==registry['totalDocuments']==registry['distinctCodeSections']==5863 and registry['distinctRetainedBodyHashes']==5832
newraw=(ROOT/release['newCatalogPath']).read_bytes();assert sha(newraw)==release['newCatalogSha256']=='dc522d42cace1e83324adf5cd86560015683fd6dfa93ee9e6482f03f7eba5c08'
new=json.loads(newraw)['documents'];snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];old=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(new)==1252 and len(old)==4611 and docs==old+new and load(ROOT/'additions-catalog.json')==load(ROOT/'document-manifest.json')==registry
protectedraw=(ROOT/release['protectedManifestPath']).read_bytes();assert sha(protectedraw)==release['protectedManifestSha256'];protected=json.loads(protectedraw)['files']
for n,d in protected.items():assert (ROOT/n).is_file() and sha((ROOT/n).read_bytes())==d['sha256'] and (ROOT/n).stat().st_size==d['bytes'],('Protected file changed',n)
for n,h in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==h
assert sha((ROOT/'scripts/source_projection_us_title18.py').read_bytes())==release['newRendererSha256']=='ad0d34b9ef49279c935a83edf20e81ab3f8958d9e2ba5662f23709ba8bb23b6a'
assert sha((ROOT/'scripts/source_projection_us_title18-pins.json').read_bytes())==release['newPinsSha256']=='af2169114bc1d384be6fe568c388401a998c7b92ac0e7c77ca338407ec56a842'
previous=run_previous_public_assertions(ROOT,release)
manifest=load(ROOT/'site-manifest.json');actual={f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*.html')};assert actual==set(manifest['pages']) and len(actual)==5882
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
class HTML(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canon=[];self.text=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t=='a' and 'href' in a:self.links.append(a['href'])
  if t=='link' and a.get('rel')=='canonical':self.canon.append(a['href'])
 def handle_data(self,t):self.text.append(t)
links=0;directories={}
for name in sorted(actual):
 html=(ROOT/name).read_text(encoding='utf-8');assert sha(html)==manifest['pages'][name];q=HTML();q.feed(html);q.close();url=canonical(name);assert q.canon==[url]
 for token in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js','data-nana-publisher="gtm-noscript"','https://www.googletagmanager.com/ns.html?id=GTM-NV2WWQXB']:assert token in html,(name,token)
 assert html.index('data-nana-local-guard')<html.index('https://nanalab.kr/src_cdn/banner/astra.js')<html.index('pagead2.googlesyndication.com') and 'frame-src &apos;none&apos;' in html and 'connect-src &apos;self&apos;' in html
 assert not re.search(r'<meta[^>]+(?:name=["\']robots["\'][^>]+noindex|http-equiv=["\']refresh)',html,re.I)
 if name.startswith(REL) and name!=REL+'license/index.html':assert 'data-immutable-source-release="us-title18-pl119-154-20261215"' in html;directories[name]=Counter(q.links)
 for href in q.links:
  target=urljoin(url,href)
  if target.startswith(BASE):
   rel=urlsplit(target).path[len(urlsplit(BASE).path):];f=ROOT/(rel+'index.html' if not rel or rel.endswith('/') else rel);assert f.is_file(),(name,href)
   if f.suffix=='.html':assert f.relative_to(ROOT).as_posix() in actual
   links+=1
assert len(directories)==4 and len({d['id'] for d in docs})==len({d['sourceIdentifier'] for d in docs})==len({d['sourceSnapshotIdentityKey'] for d in docs})==5863 and len({d['retainedStatutoryBodySha256'] for d in docs})==5832
assert len(sys.argv) in [1,4]
configs={16:{'count':4461,'source':'e99bf7d830263e4e1e306bf926ba2174ec486da60e74954a0e4f663f3fc233cc','negative':141},17:{'count':150,'source':'d362dc005efb2d32b861988a090c81520e5be7e5f7fe11f916315673fd58514d','negative':71},18:{'count':1252,'source':'1ce4a9e0431b93302168b3d6146c5862e09ce95a70e9e1b529fd26ffbc41b7c2','negative':132}}
renderers={};private={}
for title,c in configs.items():
 spec=importlib.util.spec_from_file_location('source'+str(title),ROOT/('scripts/source_projection_us_title'+str(title)+'.py'));p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);renderers[title]=p
 if len(sys.argv)==4:
  task=Path(sys.argv[{16:1,17:2,18:3}[title]]).resolve();raw=(task/('title'+str(title)+'-source.xml')).read_bytes();assert sha(raw)==c['source'];source=ET.fromstring(raw);intake=load(task/'intake.json');review=load(task/'source-review.json');assert review['passed'] and review['privateSourcesProjected']==c['count'] and review['negativeCasesRejected']==c['negative']
  if title==18:assert sha((task/'source-review.json').read_bytes())==release['newSourceReviewSha256']=='ffdaa644826c2404dc0d0d5c0c8364f08694dda07a62e6c88383cb8835e12b8c' and load(task/'source-authority-reuse-review.json')['passedAuthorityAndScopedReuseReview'] and load(task/'nonbody-classification-round1.json')['passed']
  private[title]={'task':task,'nodes':{n.attrib.get('id'):n for n in source.iter() if p.local(n.tag)=='section'},'sources':{d['sourceSnapshotIdentityKey']:d for d in intake['documents'] if d['ownCodeSectionCandidate']},'review':{d['sourceSnapshotIdentityKey']:d for d in review['documents']}}
samples={'/us/usc/t18/s1162','/us/usc/t18/s922','/us/usc/t18/s921','/us/usc/t18/s1201','/us/usc/t18/s2702','/us/usc/t18/s4042','/us/usc/t18/s4352','/us/usc/t18/s1963','/us/usc/t18/s848','/us/usc/t18/s927','/us/usc/t18/s928','/us/usc/t18/s3290','/us/usc/t18/s2319'}
chars=leaves=omissions=negative=newchars=newleaves=newomissions=partial=tables=fields=refs=appendixrefs=appendixfields=peerrecords=crossrecords=0
for d in docs:
 title=d['codeTitle'];p=renderers[title];body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256'];html=(ROOT/d['localPath']).read_text();assert html.count(body)==1 and d['canonicalUrl']==BASE+d['localPath'] and d['documentLanguage']=='en' and d['machineTranslation'] is False
 assert not re.search(r'<(?:table|img|svg|math)(?:\s|>)',body,re.I)
 q=HTML();q.feed(html);q.close();visible=''.join(q.text);assert d['sourceCredit'] in visible and d['versionLabel'] in visible and all(str(c['heading'] or c['sourceIdentifier']) in visible for c in d['sourceContext']);chars+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 if title==18:
  assert 'href="'+BASE+REL+'license/">Source and reuse</a>' in html and ('href="'+BASE+'license/">Source and reuse</a>') not in html
  assert d['title'].startswith('18 U.S.C. §') and 'Title 18' in d['ownSectionEnactmentScope'] and 'Title 17' not in d['ownSectionEnactmentScope'] and 'positive-law Title 18 code snapshot' in d['versionLabel']
  assert d['sourceIdentifier']=='/us/usc/t18/s'+d['sectionNumber'] and d['id']=='us-usc-t18-s'+d['sectionNumber']+'-pl119-154-1ce4a9e0431b' and d['sourceSnapshotIdentityKey']==d['sourceIdentifier']+'|'+d['sourceSectionXMLSha256']
  assert d['sourceSha256']==configs[18]['source'] and d['archiveSha256']=='19daac9122f466ea618a9cf7d2e9e9561acd542f35e26a1d89b7c19238e9ebe2' and d['sourceXMLCreatedMetadata']=='2026-09-21T09:10:27'
  assert d['sourceData']=='https://uscode.house.gov/download/releasepoints/us/pl/119/154/xml_usc18@119-154.zip' and d['sourcePage']=='https://uscode.house.gov/us/usc/119-154/t18/s'+d['sectionNumber']+'/'
  assert d['sourceReleaseIdentifier']==d['revisionIdentifier']=='Online@119-154' and d['releasePointDate']=='2026-12-02' and d['positiveLawTitleMetadataObserved'] is True and d['currentLegalForceCertified'] is False and d['authoritativePromulgatedOriginal'] is False and d['effectiveDate'] is None and d['originalExecutionDate'] is None
  assert d['sourceReuseReview']['retainedBodyOnlyApproved'] and not d['sourceReuseReview']['standardReferenceDataOrPrivateWorksLicensed'] and d['sourceContext'][0]['sourceIdentifier']=='/us/usc/t18' and not d['sourceTitleCodificationReview']['allCurrentProvisionsAssigned1948']
  assert d['officialIndexAddressAlias'] is None and not d['retainedInlineFactualActIdentifierReferences'] and not d['retainedEmptyRepealedSubdivisionLabels']
  for counts in directories.values():assert counts[d['canonicalUrl']]==1
  media=[o for o in d['omissions'] if o['reason'] in ['table','figure','formula']];assert bool(media)==d['officialSourceExcerpt'] and all(o['reason']=='table' for o in media);partial+=bool(media);tables+=len(media)
  if media:assert d['sourceIdentifier']=='/us/usc/t18/s1162' and len(media)==1 and 'Partial reproduction.' in visible and 'PARTIAL REPRODUCTION' in visible and d['sourceExcerptReason'] in visible and 'jurisdiction' in d['sourceExcerptReason']
  fields+=len(d['retainedInlineFactualRepealNotices']);appendixfields+=len(d['retainedInlineFactualAppendixRepealNotices'])
  for m in d['officialSourceCitationPresentationMappings']:
   if m['factualRepealPrefix']:refs+=1;assert m['factualFieldXPath'] and m['factualFieldXMLSha256']
   else:
    appendixrefs+=1;assert d['sourceIdentifier']=='/us/usc/t18/s922' and m['factualAppendixRepealNotice'] and m['comparisonKind']=='bounded-appendix-repeal-reference' and not m['parentOrOperativeTextReclassified']
    assert m['sourceRefHref']=='/us/pl/103/322/tXI/s110105/2' and m['sourceParentXMLSha256']=='6fb5d05c9312f008abe6e35c95a084c6f3eaa381c5fd756ee97bbbbce462292e' and m['operativeAncestorXMLSha256']=='e91f2ba6c6758166d049344522eed06e1140a839957fad1dc6627dfde9e94c0b' and m['precedingOperativeClauseXMLSha256']=='d57c0d5d4e3208995477f39088972598418ab53472718106a993676ce7c341b9'
  if d['retainedInlineFactualAppendixRepealNotices']:assert d['sourceIdentifier']=='/us/usc/t18/s922' and len(d['retainedInlineFactualAppendixRepealNotices'])==1 and 'Appendix notice' in visible and 'does not reclassify' in visible
  same=d.get('sameWordingDifferentContext');cross=d.get('crossExistingSameWordingDifferentContext')
  if same:
   peerrecords+=1;assert d['sourceIdentifier'] in ['/us/usc/t18/s848','/us/usc/t18/s927'] and not same['newUniqueWordingAsserted']
   for peer in same['peerIDs']:assert BASE+'world-laws/'+peer+'.html' in q.links
  if cross:
   crossrecords+=1;assert d['sourceIdentifier']=='/us/usc/t18/s928' and cross['contextClassification']=='same-wording-different-statutory-context' and not cross['newUniqueWordingAsserted'] and not cross['independentNewEnactmentAsserted']
   assert len(cross['previousSources'])==1 and cross['previousSources'][0]['sourceIdentifier']=='/us/usc/t16/s3508' and cross['previousSources'][0]['canonicalUrl'] in q.links
  newchars+=d['retainedStatutoryBodyNonWhitespaceCharacters']
 if private:
  v=private[title];key=d['sourceSnapshotIdentityKey'];r=v['review'][key];node=v['nodes'][v['sources'][key]['attributes']['id']];assert sha(ET.tostring(node,encoding='utf-8'))==d['sourceSectionXMLSha256'];tree=p.xml_tree(node);rendered,text,structured,omit=p.render(tree,d['sourcePage']);proof=p.verify_projection(tree,body);original=p.normative_body(node)
  assert rendered==body==load(v['task']/r['projectedBodyPath'])['html'] and structured==d['structuredRendering'] and omit==d['omissions'] and proof==d['projection'] and sha(original)==d['retainedStatutoryBodySha256'] and len(original)==d['retainedStatutoryBodyCharacters'] and len(''.join(original.split()))==d['retainedStatutoryBodyNonWhitespaceCharacters'] and d['sourceCredit']==r['sourceCredit'] and d['sourceContext']==r['sourceContext'] and r['sourceCreditContainerMatched'] and r['retainedOwnCodeAndFactualNoticesReuseApproved']
  leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  if title==18:newleaves+=proof['retainedLeaves'];newomissions+=proof['omittedSubtrees']
  def reject(corrupted):
   global negative
   try:p.verify_projection(tree,corrupted)
   except AssertionError:negative+=1
   else:raise AssertionError('Corrupted actual public body accepted')
  if d['sourceIdentifier'] in samples:
   bad,n=re.subn(r'(<span data-ul="\d+">)',r'\1CORRUPTED',body,count=1);assert n==1 and html.replace(body,bad,1)!=html;reject(bad)
  if d['sourceIdentifier']=='/us/usc/t18/s922':
   token='Pub. L. 103–322';replacement='Pub. L. 103-322';assert body.count(token)==2;reject(body.replace(token,replacement,1));pos=body.rfind(token);reject(body[:pos]+replacement+body[pos+len(token):])
assert chars==10904350 and newchars==2257526 and partial==tables==appendixrefs==appendixfields==crossrecords==1 and fields==refs==6 and peerrecords==2
if private:assert leaves==276455 and omissions==11321 and newleaves==56018 and newomissions==2603 and negative==15
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')];assert len(urls)==len(set(urls))==5882 and set(urls)=={canonical(n) for n in actual}
fixed=[n.text for n in ET.parse(ROOT/REL/'sitemap.xml').findall('{*}url/{*}loc')];assert len(fixed)==len(set(fixed))==1256 and set(fixed)=={d['canonicalUrl'] for d in new}|{BASE+REL+p for p in ['','en/','zh/','es/']}
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
pub=load(ROOT/'publication.json');assert pub['counts']==manifest['counts'] and pub['immutableReleaseDirectories'][:-1]==release['previousPublication']['immutableReleaseDirectories'] and pub['immutableReleaseDirectories'][-1]['sitemapURLs']==1256 and pub['counts']['emptyStatusOnlySourceBlocksNotCounted']==726 and pub['counts']['ruleReferencePlaceholdersNotCounted']==69
files=[f for f in ROOT.rglob('*') if f.is_file()];capacity={'files':len(files),'candidateBytes':sum(f.stat().st_size for f in files),'largestFileBytes':max(f.stat().st_size for f in files)};assert capacity['candidateBytes']<700000000 and capacity['largestFileBytes']<95000000
result={'passed':True,'sourceSnapshotRecords':5863,'distinctCodeIdentifiers':5863,'distinctRetainedBodyHashes':5832,'newSourceSnapshotRecords':1252,'htmlPages':5882,'sitemapURLs':5882,'immutableNewReleaseSitemapURLs':1256,'internalLinksChecked':links,'privateOfficialSourcesReprojected':5863 if private else 0,'retainedLeaves':leaves,'positionOmissions':omissions,'newSourceCorruptionChecks':132 if private else 0,'actualPublicBodyCorruptionChecks':negative,'previousStrictPublicAssertionsPassed':previous['passed'],'previousReleaseHTMLChecked':4625,'allPrevious4611SourceRecordsBodiesFixedDirectoriesSitemapCatalogRenderersPinsTemplatesUnchanged':True,'newPartialNormativeTableOmissionDocuments':1,'newRuleReferencePlaceholdersNotBodyPages':69,'newStatusBlocksNotBodyPages':78,'newNoteContainedSectionsNotBodyPages':32,'newDedicatedReuseLinksChecked':1252,'allFourPublisherTagsAndNoscript':True,'localPreviewGuardBeforeNetworkScripts':True,'centralBookBannerInEveryHTML':True,'capacity':capacity,'humanLegalReview':False,'nationalCompletenessCertified':False,'currentLegalForceCertified':False}
if private:
 out=private[18]['task']/'source-check.json';raw=(json.dumps(result,indent=2)+'\n').encode()
 if out.exists():assert out.read_bytes()==raw
 else:out.write_bytes(raw)
print(json.dumps(result),flush=True)
